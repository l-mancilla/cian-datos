"""Junta los archivos mensuales de producción por pozo de SENER en una sola serie.

Uso: python scripts/serie_produccion_pozo.py
Entrada: catalogos/sener/produccion_pozo/*.csv, uno por mes (o enero-febrero juntos), bajados a mano de
  https://www.datos.gob.mx/dataset/produccion_hidrocarburos_2026 (desde scripts el servidor responde 403).
Salida: tablas/produccion_pozo_mensual.csv.gz (una fila por pozo y mes) y tablas/PRODUCCION.md (cobertura).
Revisa que cada mes aparezca en un solo archivo. Un pozo puede reportar bajo dos títulos en el mismo mes
(p. ej. TUPILCO-105 en A-0356 y en ADM-E-005). Si un pozo trae dos renglones con el mismo mes y título, se suman
y el caso queda anotado en PRODUCCION.md (p. ej. NAGUIN-1 en mayo de 2026, al cambiar de A-0046 a ADM-E-0011).
"""
import csv, gzip, sys
from collections import Counter, defaultdict
from pathlib import Path

ENT = Path("catalogos/sener/produccion_pozo"); OUT = Path("tablas")
COLS = ["fecha", "nombre_pozo", "nombre_campo", "tipo_contractual", "denominacion", "produccion_petroleo_bls",
        "produccion_condensado_bls", "produccion_agua_bls", "gas_asociado_mmpc", "gas_no_asociado_mmpc"]
NUM = COLS[5:]

def leer(ruta):
    b = ruta.read_bytes()
    try: t = b.decode("utf-8-sig")
    except UnicodeDecodeError: t = b.decode("latin-1")
    filas = list(csv.DictReader(t.splitlines()))
    filas = [{k.strip(): (v or "").strip() for k, v in f.items() if k} for f in filas]
    faltan = [c for c in COLS if filas and c not in filas[0]]
    if faltan: sys.exit(f"{ruta.name}: faltan columnas {faltan}; trae {list(filas[0])}")
    return filas

def num(s):
    try: return float(s.replace(",", "")) if s else 0.0
    except ValueError: return 0.0

def main():
    archivos = sorted(ENT.glob("*.csv"))
    if not archivos: sys.exit(f"No hay archivos en {ENT}")
    serie, origen, errores, avisos = {}, {}, [], []
    for a in archivos:
        filas = leer(a)
        meses = Counter(f["fecha"][:7] for f in filas)
        for mes in meses:
            if mes in origen: errores.append(f"el mes {mes} está en {origen[mes]} y en {a.name}")
            origen[mes] = a.name
        for f in filas:
            f["tipo_contractual"] = f["tipo_contractual"].replace("Asignacion", "Asignación")
            f["nombre_pozo"] = f["nombre_pozo"].upper()   # SENER escribe "Ogarrio-1411" unos meses y "OGARRIO-1411" otros
            k = (f["fecha"][:7], f["nombre_pozo"], f["denominacion"])
            if k in serie:
                previo = serie[k]
                if all(num(previo[c]) == num(f[c]) for c in NUM):
                    avisos.append(f"`{a.name}`: {k[1]} en {k[0]} ({k[2]}) viene dos veces idéntico; se cuenta una vez")
                else:
                    avisos.append(f"`{a.name}`: {k[1]} en {k[0]} ({k[2]}) trae dos renglones con cifras distintas; se suman")
                    for c in NUM: previo[c] = repr(num(previo[c]) + num(f[c]))
                continue
            serie[k] = {c: f[c] for c in COLS} | {"fecha": f["fecha"][:7]}
        print(f"{a.name}: {len(filas):,} filas · meses {dict(meses)}")
    if errores: sys.exit("Errores:\n- " + "\n- ".join(errores[:20]))

    OUT.mkdir(exist_ok=True)
    filas = sorted(serie.values(), key=lambda f: (f["nombre_pozo"], f["fecha"], f["denominacion"]))
    with gzip.open(OUT / "produccion_pozo_mensual.csv.gz", "wt", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLS); w.writeheader(); w.writerows(filas)

    por_mes = defaultdict(lambda: {"pozos": 0, **{c: 0.0 for c in NUM}})
    meses_pozo = Counter(p for p, _ in {(f["nombre_pozo"], f["fecha"]) for f in filas})
    for f in filas:
        m = por_mes[f["fecha"]]
        for c in NUM: m[c] += num(f[c])
    for mes in por_mes: por_mes[mes]["pozos"] = sum(1 for (p, fe) in {(f["nombre_pozo"], f["fecha"]) for f in filas} if fe == mes)
    meses = sorted(por_mes)
    todos = sorted({m for m in meses})
    lineas = [
        "# Producción mensual por pozo (SENER)", "",
        f"Generado con `scripts/serie_produccion_pozo.py` a partir de {len(archivos)} archivo(s) de `catalogos/sener/produccion_pozo/`.", "",
        f"- **Meses:** {meses[0]} a {meses[-1]} ({len(meses)} meses)",
        f"- **Pozos distintos:** {len(meses_pozo):,} · con dato en todos los meses: {sum(1 for n in meses_pozo.values() if n == len(todos)):,}",
        f"- **Filas:** {len(filas):,} en `tablas/produccion_pozo_mensual.csv.gz` (pozo, mes y título; un pozo puede reportar bajo dos títulos en el mismo mes)", "",
        "| Mes | Pozos | Petróleo (bls) | Condensado (bls) | Agua (bls) | Gas asociado (MMpc) | Gas no asociado (MMpc) | Archivo |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for mes in meses:
        m = por_mes[mes]
        lineas.append(f"| {mes} | {m['pozos']:,} | " + " | ".join(f"{m[c]:,.0f}" for c in NUM) + f" | `{origen[mes]}` |")
    if avisos: lineas += ["", "## Avisos", ""] + [f"- {x}" for x in avisos]
    (OUT / "PRODUCCION.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    for x in avisos: print("aviso:", x)
    print("\n".join(lineas[4:7]))

if __name__ == "__main__":
    main()
