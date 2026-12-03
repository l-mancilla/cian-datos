"""Pasa los textos de los contratos (textos/*.jsonl.gz) al lago de datos en Parquet.

Las páginas pesan cientos de MB: no van en git (GitHub no acepta archivos de más de 100 MB y el repo crecería
al doble). Se escriben en lago_grande/textos/ (ignorado por git) y se publican como archivos del release
`lago-textos` de GitHub, que se leen por rangos HTTP igual que cualquier Parquet remoto. En git queda solo
el índice: lago/textos/contratos.parquet (una fila por contrato, con la parte que lo contiene) y
lago/textos/_manifiesto.json (partes, rango de contratos, filas, sha256 y URL).

Partes: contratos completos (un contrato nunca se parte), en orden de número de contrato, hasta ~MB_PARTE de
texto cada una; así la app abre solo la parte que contiene al contrato, como el histórico por pozo de Verum.

Uso: python scripts/construir_lago_textos.py [--publicar]
  --publicar: sube las partes al release lago-textos con gh (reemplaza las anteriores).
"""
import hashlib, json, subprocess, sys
from datetime import date
from pathlib import Path
import duckdb

MB_PARTE = 120            # texto sin comprimir por parte; comprimido queda en unos 30-40 MB
TAG = "lago-textos"
REPO = "l-mancilla/cian-datos"
INDICE = Path("lago/textos"); GRANDE = Path("lago_grande/textos")

def main():
    INDICE.mkdir(parents=True, exist_ok=True); GRANDE.mkdir(parents=True, exist_ok=True)
    for viejo in GRANDE.glob("paginas-*.parquet"): viejo.unlink()
    con = duckdb.connect(); con.execute("set preserve_insertion_order = false")
    con.execute("""
        create table p as
        select contrato::VARCHAR contrato, pagina::INTEGER pagina, metodo::VARCHAR metodo,
               nullif(texto, '')::VARCHAR texto, length(coalesce(texto, ''))::INTEGER caracteres
        from read_json('textos/*.jsonl.gz', format = 'newline_delimited',
                       columns = {contrato: 'VARCHAR', pagina: 'INTEGER', metodo: 'VARCHAR', texto: 'VARCHAR'})""")
    repetidas = con.execute("select count(*) from (select contrato, pagina from p group by all having count(*) > 1)").fetchone()[0]
    if repetidas: sys.exit(f"{repetidas} páginas repetidas")

    # asignar contratos a partes por tamaño acumulado
    por_contrato = con.execute("select contrato, sum(caracteres) from p group by 1 order by 1").fetchall()
    parte, acum, asign = 0, 0, []
    for c, n in por_contrato:
        if acum and acum + n > MB_PARTE * 1e6: parte += 1; acum = 0
        asign.append((c, parte)); acum += n
    con.execute("create table asig (contrato VARCHAR, parte INTEGER)")
    con.executemany("insert into asig values (?, ?)", asign)

    man = {"esquema_version": 1, "generado": date.today().isoformat(), "release": f"https://github.com/{REPO}/releases/tag/{TAG}",
           "columnas": {"contrato": "VARCHAR", "pagina": "INTEGER", "metodo": "VARCHAR (capa | ocr | pendiente)",
                        "texto": "VARCHAR (nulo si la página no tiene texto)", "caracteres": "INTEGER"}, "partes": []}
    for k in range(parte + 1):
        ruta = GRANDE / f"paginas-{k:03d}.parquet"
        con.execute(f"""copy (select p.* from p join asig using (contrato) where parte = {k} order by contrato, pagina)
                        to '{ruta}' (format parquet, compression zstd, compression_level 9, row_group_size 20000)""")
        f, l, n = con.execute(f"select min(contrato), max(contrato), count(*) from '{ruta}'").fetchone()
        man["partes"].append({"archivo": ruta.name, "contrato_min": f, "contrato_max": l, "filas": n, "bytes": ruta.stat().st_size,
                              "sha256": hashlib.sha256(ruta.read_bytes()).hexdigest(),
                              "url": f"https://github.com/{REPO}/releases/download/{TAG}/{ruta.name}"})
        print(f"{ruta.name}: {n:,} páginas · {ruta.stat().st_size / 1e6:,.1f} MB · {f} a {l}")

    con.execute(f"""copy (
        select contrato, a.parte, printf('paginas-%03d.parquet', a.parte) archivo, count(*) paginas,
               count(*) filter (metodo = 'capa') paginas_capa, count(*) filter (metodo = 'ocr') paginas_ocr,
               count(*) filter (metodo = 'pendiente') paginas_pendientes, sum(caracteres) caracteres
        from p join asig a using (contrato) group by contrato, a.parte order by contrato)
        to '{INDICE / 'contratos.parquet'}' (format parquet, compression zstd)""")
    t = con.execute("select count(*), sum(paginas), sum(paginas_ocr), sum(paginas_pendientes) from 'lago/textos/contratos.parquet'").fetchone()
    man["totales"] = {"contratos": t[0], "paginas": int(t[1]), "paginas_ocr": int(t[2]), "paginas_pendientes": int(t[3])}
    (INDICE / "_manifiesto.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"índice: {t[0]:,} contratos · {int(t[1]):,} páginas · {int(t[3]):,} pendientes de OCR")

    if "--publicar" in sys.argv:
        if subprocess.run(["gh", "release", "view", TAG, "-R", REPO], capture_output=True).returncode:
            subprocess.run(["gh", "release", "create", TAG, "-R", REPO, "--title", "Lago de datos: textos de contratos",
                            "--notes", "Páginas de los contratos en Parquet. Se reemplazan al reconstruir; el índice y las "
                                       "huellas sha256 están en lago/textos/ del repo."], check=True)
        partes = sorted(str(x) for x in GRANDE.glob("paginas-*.parquet"))
        subprocess.run(["gh", "release", "upload", TAG, "-R", REPO, "--clobber", *partes], check=True)
        # quitar partes viejas que ya no existen
        actuales = {Path(x).name for x in partes}
        subidas = subprocess.run(["gh", "release", "view", TAG, "-R", REPO, "--json", "assets", "-q", ".assets[].name"],
                                 capture_output=True, text=True, check=True).stdout.split()
        for a in subidas:
            if a.startswith("paginas-") and a not in actuales:
                subprocess.run(["gh", "release", "delete-asset", TAG, a, "-R", REPO, "-y"], check=True)
        print(f"publicadas {len(partes)} partes en el release {TAG}")

if __name__ == "__main__":
    main()
