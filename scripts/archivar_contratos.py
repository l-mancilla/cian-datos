"""Archiva en Google Drive los PDF originales de un lote de contratos, sin procesarlos.

Uso: python scripts/archivar_contratos.py lotes/<lote>.csv <k> <total>
  Procesa los contratos cuyo índice i cumple i % total == k (igual que extraer_texto.py).
Requiere rclone con un remoto configurado (variable REMOTO, por omisión gdrive:CIAN-fuentes/contratos).
Cada archivo queda como <numeroContrato>.pdf (o .zip, si así se publicó). Se salta lo que ya está en Drive o lo que
bitacora/archivo_<lote>.csv marca como ok: con el permiso drive.file un cliente OAuth nuevo no ve lo que subió el
anterior, y sin la bitácora se volvería a subir todo al cambiar de cliente.
Bitácora: salida/archivo/<k>.csv con número, bytes, sha256 y estado (el sha256 permite comprobar después
que la copia corresponde al documento que Pemex publicó en esa fecha).
"""
import csv, hashlib, os, subprocess, sys, tempfile, time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from extraer_texto import bajar

REMOTO = os.environ.get("REMOTO", "gdrive:CIAN-fuentes/contratos")

def rclone(*args):
    return subprocess.run(["rclone", *args], capture_output=True, text=True)

def main():
    lote, k, total = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    filas = [f for i, f in enumerate(csv.DictReader(open(lote, encoding="utf-8"))) if i % total == k]
    r = rclone("lsf", REMOTO, "--files-only")
    ya = set(r.stdout.split()) if r.returncode == 0 else set()   # la carpeta aún no existe: nada archivado
    bit_repo = Path("bitacora") / f"archivo_{Path(lote).stem}.csv"
    ok_repo = set()
    if bit_repo.exists():
        ok_repo = {r["numeroContrato"] for r in csv.DictReader(open(bit_repo, encoding="utf-8")) if r["estado"] == "ok"}
    out = Path("salida/archivo"); out.mkdir(parents=True, exist_ok=True)
    bit = open(out / f"{k}.csv", "w", newline="", encoding="utf-8"); w = csv.writer(bit)
    hechos = errores = saltados = 0
    for f in filas:
        ext = ".zip" if f["hipervContrato"].lower().endswith(".zip") else ".pdf"
        nombre = f"{f['numeroContrato']}{ext}"
        if nombre in ya or f["numeroContrato"] in ok_repo: saltados += 1; continue
        t0 = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / nombre
            try:
                bajar(f["hipervContrato"], pdf)
                h = hashlib.sha256()
                with open(pdf, "rb") as fh:
                    while (b := fh.read(1 << 20)): h.update(b)
                r = rclone("copyto", str(pdf), f"{REMOTO}/{nombre}", "--retries", "5")
                if r.returncode: raise RuntimeError("rclone: " + r.stderr.strip().splitlines()[-1][:200])
                w.writerow([f["id"], f["numeroContrato"], pdf.stat().st_size, h.hexdigest(), date.today().isoformat(), "ok"])
                hechos += 1
                print(f"ok {nombre} {pdf.stat().st_size / 1e6:,.1f} MB en {time.time() - t0:.0f} s", flush=True)
            except Exception as e:
                w.writerow([f["id"], f["numeroContrato"], "", "", date.today().isoformat(), f"error: {e}"[:300]])
                errores += 1
                print(f"ERROR {nombre}: {e}", flush=True)
        bit.flush()
    print(f"parte {k}: {hechos} archivados, {saltados} ya estaban, {errores} con error")

if __name__ == "__main__":
    main()
