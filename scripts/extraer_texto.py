"""Baja cada PDF, extrae el texto por página (capa de texto o OCR en español) y borra el PDF.

Uso: python scripts/extraer_texto.py LOTE.csv INDICE_TRABAJO TOTAL_TRABAJOS
Salida: salida/textos/<numeroContrato>.jsonl.gz (una línea por página) y salida/bitacora/<n>.csv
"""
import csv, gzip, json, os, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 CIAN-datos"}
MIN_CHARS = 80  # menos texto que esto en una página => se le pasa OCR

def url_segura(u):
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit(p._replace(path=urllib.parse.quote(urllib.parse.unquote(p.path))))

def bajar(url, destino):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url_segura(url), headers=UA), timeout=300) as r, open(destino, "wb") as f:
                while (b := r.read(1 << 20)): f.write(b)
            return
        except Exception as e:
            print("  reintento", i + 1, e); time.sleep(10 * (i + 1))
    raise RuntimeError("descarga fallida")

def paginas(pdf):
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    return int(next(l.split()[-1] for l in out.splitlines() if l.startswith("Pages:")))

def texto_capa(pdf, p):
    return subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), pdf, "-"],
                          capture_output=True, text=True).stdout

def ocr(pdf, p, tmp):
    base = os.path.join(tmp, f"p{p}")
    subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "200", "-gray", "-png", "-singlefile", pdf, base], check=True)
    t = subprocess.run(["tesseract", base + ".png", "-", "-l", "spa", "--psm", "3"], capture_output=True, text=True).stdout
    os.remove(base + ".png")
    return t

def procesar(fila, outdir):
    num = fila["numeroContrato"]; t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "c.pdf")
        bajar(fila["hipervContrato"], pdf)
        mb = os.path.getsize(pdf) / 2**20
        n = paginas(pdf)
        def una(p):
            t = texto_capa(pdf, p)
            if len(t.strip()) >= MIN_CHARS: return {"pagina": p, "metodo": "capa", "texto": t}
            return {"pagina": p, "metodo": "ocr", "texto": ocr(pdf, p, tmp)}
        with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
            res = list(ex.map(una, range(1, n + 1)))
    with gzip.open(outdir / "textos" / f"{num}.jsonl.gz", "wt", encoding="utf-8") as f:
        for r in res: f.write(json.dumps({"contrato": num, **r}, ensure_ascii=False) + "\n")
    n_ocr = sum(r["metodo"] == "ocr" for r in res)
    return [fila["id"], num, f"{mb:.1f}", n, n_ocr, f"{time.time() - t0:.0f}", "ok"]

def main():
    lote, k, total = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    filas = [f for i, f in enumerate(csv.DictReader(open(lote, encoding="utf-8"))) if i % total == k]
    outdir = Path("salida"); (outdir / "textos").mkdir(parents=True, exist_ok=True); (outdir / "bitacora").mkdir(exist_ok=True)
    with open(outdir / "bitacora" / f"{k}.csv", "w", newline="", encoding="utf-8") as fb:
        w = csv.writer(fb)
        for f in filas:
            print("Contrato", f["numeroContrato"], flush=True)
            try: w.writerow(procesar(f, outdir))
            except Exception as e: w.writerow([f["id"], f["numeroContrato"], "", "", "", "", f"error: {e}"])
            fb.flush()

if __name__ == "__main__":
    main()
