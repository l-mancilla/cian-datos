"""Baja cada PDF, extrae el texto por página (capa de texto o OCR en español) y borra el PDF.

Uso: python scripts/extraer_texto.py LOTE.csv INDICE_TRABAJO TOTAL_TRABAJOS
Salida: salida/textos/<numeroContrato>.jsonl.gz (una línea por página) y salida/bitacora/<n>.csv

Si el contrato ya está en textos/ sin páginas "pendiente", se omite. Si tiene páginas
pendientes (por el tope de OCR o de tiempo), se completa: solo se les pasa OCR a esas páginas
y se conservan las demás tal cual.
"""
import csv, gzip, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 CIAN-datos"}
MIN_CHARS = 80  # menos texto que esto en una página => se le pasa OCR
MAX_PAGINAS_OCR = int(os.environ.get("MAX_PAGINAS_OCR", "300"))  # tope de páginas con OCR por contrato
MAX_MIN_CONTRATO = int(os.environ.get("MAX_MIN_CONTRATO", "40"))  # tope de minutos por contrato
OCR_ENV = {**os.environ, "OMP_THREAD_LIMIT": "1"}  # cada tesseract usa 1 núcleo; el paralelismo lo da el pool

def url_segura(u):
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit(p._replace(path=urllib.parse.quote(urllib.parse.unquote(p.path))))

def bajar(url, destino):
    ultimo = "?"
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url_segura(url), headers=UA), timeout=300) as r, open(destino, "wb") as f:
                while (b := r.read(1 << 20)): f.write(b)
            return
        except urllib.error.HTTPError as e:
            ultimo = f"HTTP {e.code}"
            if e.code in (403, 404, 410): break  # no tiene caso reintentar
        except Exception as e:
            ultimo = f"{type(e).__name__}: {e}"
        print("  reintento", i + 1, ultimo, flush=True); time.sleep(10 * (i + 1))
    raise RuntimeError(f"descarga fallida ({ultimo})")

def paginas(pdf):
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, errors="replace").stdout
    n = next((l.split()[-1] for l in out.splitlines() if l.startswith("Pages:")), None)
    if n is None: raise RuntimeError("no es un PDF legible (pdfinfo no da páginas)")
    return int(n)

def texto_capa(pdf, p):
    return subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), pdf, "-"],
                          capture_output=True, text=True, errors="replace").stdout

def ocr(pdf, p, tmp):
    base = os.path.join(tmp, f"p{p}")
    subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "200", "-gray", "-png", "-singlefile", pdf, base], check=True)
    t = subprocess.run(["tesseract", base + ".png", "-", "-l", "spa", "--psm", "3"], capture_output=True, text=True, errors="replace", env=OCR_ENV, timeout=300).stdout
    os.remove(base + ".png")
    return t

def leer_previo(ruta):
    """Páginas ya extraídas de un contrato ({pagina: registro}), o None si no existe."""
    if not ruta.exists(): return None
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        return {r["pagina"]: r for r in map(json.loads, f)}

def pdf_de_zip(ruta, tmp):
    """Algunos contratos se publican en ZIP: une sus PDF, en orden alfabético, en uno solo.
    Los nombres internos no se usan como rutas (se escriben como z0.pdf, z1.pdf…)."""
    with zipfile.ZipFile(ruta) as z:
        miembros = sorted(m for m in z.namelist() if m.lower().endswith(".pdf") and not m.startswith("__MACOSX"))
        if not miembros: raise RuntimeError("ZIP sin PDF")
        partes = []
        for i, m in enumerate(miembros):
            destino = os.path.join(tmp, f"z{i}.pdf")
            with z.open(m) as src, open(destino, "wb") as dst:
                while (b := src.read(1 << 20)): dst.write(b)
            partes.append(destino)
    os.remove(ruta)
    if len(partes) == 1: return partes[0]
    unido = os.path.join(tmp, "unido.pdf")
    subprocess.run(["pdfunite", *partes, unido], check=True, capture_output=True)
    for x in partes: os.remove(x)
    return unido

def procesar(fila, outdir, previo=None):
    num = fila["numeroContrato"]; t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "c.pdf")
        bajar(fila["hipervContrato"], pdf)
        mb = os.path.getsize(pdf) / 2**20
        if zipfile.is_zipfile(pdf): pdf = pdf_de_zip(pdf, tmp)
        n = paginas(pdf)
        if previo:
            if len(previo) != n: raise RuntimeError(f"el PDF cambió: {n} páginas, antes {len(previo)}")
            # completar: se conserva lo ya extraído y solo se reintentan las páginas pendientes
            res = {p: r["texto"] for p, r in previo.items()}
            ya_ocr = {p for p, r in previo.items() if r["metodo"] == "ocr"}
            sin_texto = sorted(p for p, r in previo.items() if r["metodo"] != "capa")
            a_ocr = [p for p in sin_texto if p not in ya_ocr][:MAX_PAGINAS_OCR]
        else:
            # 1) capa de texto en todas las páginas (rápido)
            res = {p: texto_capa(pdf, p) for p in range(1, n + 1)}
            ya_ocr = set()
            sin_texto = [p for p, t in res.items() if len(t.strip()) < MIN_CHARS]
            a_ocr = sin_texto[:MAX_PAGINAS_OCR]
        limite = t0 + MAX_MIN_CONTRATO * 60
        def una(p):
            if time.time() > limite: return p, None  # se acabó el tiempo del contrato
            try: return p, ocr(pdf, p, tmp)
            except Exception: return p, None
        # 2) OCR en paralelo solo de las páginas sin texto
        hechas = {p: res[p] for p in ya_ocr}
        with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
            for p, t in ex.map(una, a_ocr):
                if t is not None: hechas[p] = t
        res = [{"pagina": p, "metodo": "ocr" if p in hechas else ("capa" if p not in sin_texto else "pendiente"),
                "texto": hechas.get(p, res[p])} for p in range(1, n + 1)]
    # se escribe a un temporal y se renombra: si el trabajo se corta a la mitad no queda un .gz roto
    destino = outdir / "textos" / f"{num}.jsonl.gz"
    tmp_gz = destino.with_suffix(".tmp")
    with gzip.open(tmp_gz, "wt", encoding="utf-8") as f:
        for r in res: f.write(json.dumps({"contrato": num, **r}, ensure_ascii=False) + "\n")
    os.replace(tmp_gz, destino)
    n_ocr = sum(r["metodo"] == "ocr" for r in res)
    n_pend = sum(r["metodo"] == "pendiente" for r in res)
    estado = "ok" if n_pend == 0 else f"parcial: {n_pend} páginas sin OCR"
    return [fila["id"], num, f"{mb:.1f}", n, n_ocr, f"{time.time() - t0:.0f}", estado]

def main():
    lote, k, total = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    filas = [f for i, f in enumerate(csv.DictReader(open(lote, encoding="utf-8"))) if i % total == k]
    outdir = Path("salida"); (outdir / "textos").mkdir(parents=True, exist_ok=True); (outdir / "bitacora").mkdir(exist_ok=True)
    with open(outdir / "bitacora" / f"{k}.csv", "w", newline="", encoding="utf-8") as fb:
        w = csv.writer(fb)
        for f in filas:
            previo = leer_previo(Path("textos") / f"{f['numeroContrato']}.jsonl.gz")
            pendientes = sum(r["metodo"] == "pendiente" for r in previo.values()) if previo else 0
            if previo and not pendientes:
                print("Ya procesado, se omite:", f["numeroContrato"], flush=True); continue
            print("Contrato", f["numeroContrato"], f"(completar {pendientes} páginas pendientes)" if previo else "", flush=True)
            try: w.writerow(procesar(f, outdir, previo))
            except Exception as e: w.writerow([f["id"], f["numeroContrato"], "", "", "", "", f"error: {e}"])
            fb.flush()

if __name__ == "__main__":
    main()
