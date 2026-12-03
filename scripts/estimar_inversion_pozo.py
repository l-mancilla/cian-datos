"""Estima la inversión por pozo repartiendo lo pagado de cada proyecto entre sus pozos según su producción.

Es una ESTIMACIÓN: ninguna fuente pública reporta inversión por pozo. La regla:
1. Inversión: lo pagado por proyecto en la Cuenta Pública del año ANIO_INV (tablas/inversion_cp.csv).
2. Pozos de cada proyecto (tablas/proyecto_campo.csv):
   - proyecto de una asignación (método asignacion_en_nombre): los pozos que reportan bajo esa asignación;
   - proyecto integral (método campo_en_texto): los pozos de los campos que nombra su descripción.
3. Reparto proporcional a la producción equivalente acumulada de cada pozo en la serie
   (tablas/produccion_pozo_mensual.csv.gz): petróleo + condensado + gas × BPCE_POR_MMPC.
4. Lo que no se puede repartir (proyecto sin liga o con campos sin producción) queda como no asignado, con su motivo.

Uso: python scripts/estimar_inversion_pozo.py
Salidas: tablas/inversion_pozo_estimada.csv (pozo × proyecto), tablas/inversion_pozo_total.csv (por pozo),
         tablas/inversion_no_asignada.csv (por proyecto) y tablas/INVERSION_POZO.md.
La suma de lo repartido más lo no asignado se comprueba contra el total pagado del año.
"""
import csv, gzip, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

ANIO_INV = "2025"
BPCE_POR_MMPC = 1e6 / 5800   # 5,800 pies cúbicos de gas por barril equivalente
T = Path("tablas")

def clave_txt(s): return re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper())
def clave_asig(s):
    m = re.match(r"\s*(A[ER]?)-(\d{4})", s or "")
    return f"{m.group(1)}-{m.group(2)}" if m else None
def f(x):
    try: return float(x) if x else 0.0
    except ValueError: return 0.0

def main():
    # producción equivalente acumulada por (pozo, campo, título)
    prod, meses = defaultdict(float), set()
    with gzip.open(T / "produccion_pozo_mensual.csv.gz", "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            meses.add(r["fecha"])
            bpce = f(r["produccion_petroleo_bls"]) + f(r["produccion_condensado_bls"]) + \
                   (f(r["gas_asociado_mmpc"]) + f(r["gas_no_asociado_mmpc"])) * BPCE_POR_MMPC
            prod[(r["nombre_pozo"], r["nombre_campo"], r["denominacion"])] += bpce
    por_campo, por_asig = defaultdict(list), defaultdict(list)
    for (pozo, campo, den), v in prod.items():
        if v <= 0: continue
        por_campo[clave_txt(campo)].append((pozo, campo, den, v))
        if (k := clave_asig(den)): por_asig[k].append((pozo, campo, den, v))

    cp = [r for r in csv.DictReader(open(T / "inversion_cp.csv", encoding="utf-8")) if r["anio"] == ANIO_INV]
    ligas = defaultdict(list)
    for l in csv.DictReader(open(T / "proyecto_campo.csv", encoding="utf-8")): ligas[l["clave"]].append(l)
    motivo_cat = {p["clave"]: p["motivo_sin_liga"] for p in csv.DictReader(open(T / "inversion_proyectos.csv", encoding="utf-8"))}

    detalle, no_asig = [], []
    for p in cp:
        pagado = int(p["pagado"])
        if pagado == 0: continue
        pozos = {}
        for l in ligas.get(p["clave"], []):
            if l["metodo"] == "asignacion_en_nombre":
                k = clave_asig(l["asignacion"])
                cand = [x for x in por_asig.get(k, []) if not l["campo"] or clave_txt(x[1]) == clave_txt(l["campo"])]
            else:
                cand = por_campo.get(clave_txt(l["campo"]), [])
            for x in cand: pozos[(x[0], x[2])] = (x, l["metodo"])
        total = sum(x[3] for x, _ in pozos.values())
        if not pozos or total <= 0:
            motivo = motivo_cat.get(p["clave"]) or ("campos ligados sin producción en la serie" if ligas.get(p["clave"]) else "sin liga con campos")
            no_asig.append({"clave": p["clave"], "proyecto": p["nombre"], "pagado": pagado, "motivo": motivo}); continue
        for (pozo, den), (x, metodo) in pozos.items():
            part = x[3] / total
            detalle.append({"nombre_pozo": pozo, "nombre_campo": x[1], "denominacion": den, "clave_proyecto": p["clave"],
                            "proyecto": p["nombre"], "pagado_proyecto": pagado, "metodo_liga": metodo,
                            "produccion_bpce": round(x[3], 1), "participacion": round(part, 8),
                            "inversion_estimada": round(pagado * part, 2)})

    repartido = sum(d["inversion_estimada"] for d in detalle)
    sin = sum(n["pagado"] for n in no_asig)
    total_pag = sum(int(p["pagado"]) for p in cp)
    if abs(repartido + sin - total_pag) > 1000:   # redondeo de centavos por fila
        sys.exit(f"No cuadra: repartido {repartido:,.0f} + no asignado {sin:,.0f} ≠ pagado {total_pag:,.0f}")

    cols = list(detalle[0])
    with open(T / "inversion_pozo_estimada.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(sorted(detalle, key=lambda d: (d["nombre_pozo"], d["clave_proyecto"])))
    tot = defaultdict(lambda: {"inversion_estimada": 0.0, "proyectos": set(), "campo": "", "produccion_bpce": 0.0, "titulos": set()})
    for d in detalle:
        t = tot[d["nombre_pozo"]]; t["inversion_estimada"] += d["inversion_estimada"]; t["proyectos"].add(d["proyecto"])
        t["campo"] = d["nombre_campo"]; t["titulos"].add(d["denominacion"])
    for (pozo, campo, den), v in prod.items():
        if pozo in tot and den in tot[pozo]["titulos"]: tot[pozo]["produccion_bpce"] += v
    filas_tot = sorted(({"nombre_pozo": k, "nombre_campo": v["campo"], "titulos": " | ".join(sorted(v["titulos"])),
                         "produccion_bpce": round(v["produccion_bpce"], 1), "inversion_estimada": round(v["inversion_estimada"], 2),
                         "pesos_por_bpce": round(v["inversion_estimada"] / v["produccion_bpce"], 2) if v["produccion_bpce"] else "",
                         "proyectos": " | ".join(sorted(v["proyectos"]))} for k, v in tot.items()), key=lambda r: -r["inversion_estimada"])
    with open(T / "inversion_pozo_total.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(filas_tot[0])); w.writeheader(); w.writerows(filas_tot)
    with open(T / "inversion_no_asignada.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(no_asig[0])); w.writeheader(); w.writerows(sorted(no_asig, key=lambda n: -n["pagado"]))

    mm = lambda x: f"{x / 1e9:,.1f}"
    motivos = defaultdict(lambda: [0, 0])
    for n in no_asig: motivos[n["motivo"]][0] += 1; motivos[n["motivo"]][1] += n["pagado"]
    meses = sorted(meses)
    md = [
        f"# Inversión estimada por pozo ({ANIO_INV})", "",
        "> **Es una estimación.** Ninguna fuente pública reporta inversión por pozo. Se reparte lo pagado de cada proyecto "
        "entre sus pozos en proporción a su producción. Sirve para ordenar y comparar, no como cifra contable.", "",
        "## Regla", "",
        f"- **Inversión:** pagado por proyecto en la Cuenta Pública {ANIO_INV} (`inversion_cp.csv`).",
        f"- **Producción:** acumulada de {meses[0]} a {meses[-1]} (`produccion_pozo_mensual.csv.gz`), en barriles de petróleo crudo equivalente: "
        f"petróleo + condensado + gas × {BPCE_POR_MMPC:,.1f} bpce por MMpc (5,800 pies cúbicos por barril).",
        f"- **Desfase:** la inversión es de {ANIO_INV} y la producción de {meses[0][:4]}; no hay inversión por proyecto publicada para {meses[0][:4]} ni producción por pozo anterior a {meses[0][:4]}.",
        "- **Pozos de cada proyecto:** los que reportan bajo la asignación del nombre del proyecto, o los de los campos que nombra su descripción (`proyecto_campo.csv`).",
        "- Un pozo que pertenece a varios proyectos (p. ej. un integral y su «Fase II») recibe una parte de cada uno.", "",
        "## Resultado", "",
        f"| Concepto | Miles de millones de pesos | % |", "|---|---:|---:|",
        f"| Pagado {ANIO_INV} (Cuenta Pública) | {mm(total_pag)} | 100% |",
        f"| Repartido a pozos | {mm(repartido)} | {repartido / total_pag:.0%} |",
        f"| No asignado a pozos | {mm(sin)} | {sin / total_pag:.0%} |", "",
        f"- **Pozos con inversión estimada:** {len(filas_tot):,} · proyectos repartidos: {len({d['clave_proyecto'] for d in detalle})}", "",
        "### Lo no asignado, por motivo", "", "| Motivo | Proyectos | Pagado (mmdp) |", "|---|---:|---:|",
    ] + [f"| {k} | {v[0]} | {mm(v[1])} |" for k, v in sorted(motivos.items(), key=lambda kv: -kv[1][1])] + [
        "", "### Pozos con mayor inversión estimada", "",
        "| Pozo | Campo | Inversión estimada (mdp) | Producción (miles de bpce) | Pesos por bpce | Proyectos |", "|---|---|---:|---:|---:|---|",
    ] + [f"| {r['nombre_pozo']} | {r['nombre_campo']} | {r['inversion_estimada'] / 1e6:,.1f} | {r['produccion_bpce'] / 1e3:,.1f} | "
         f"{r['pesos_por_bpce']:,.0f} | {r['proyectos'][:60]} |" for r in filas_tot[:15]] + [
        "", "## Límites", "",
        "- Reparte por producción: los pozos nuevos o en reparación, que concentran la inversión real, reciben poco; los grandes productores, mucho.",
        "- La inversión de exploración, equipos y áreas contractuales no se reparte a pozos productores.",
        "- Los pozos que no producen en la serie no reciben inversión.",
        "", "## Tablas", "",
        "- `inversion_pozo_estimada.csv`: pozo × proyecto, con la participación y el monto.",
        "- `inversion_pozo_total.csv`: total por pozo, producción y pesos por barril equivalente.",
        "- `inversion_no_asignada.csv`: proyectos con pagado que no se repartieron, y por qué.",
    ]
    (T / "INVERSION_POZO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Pagado {mm(total_pag)} · repartido {mm(repartido)} ({repartido / total_pag:.0%}) a {len(filas_tot):,} pozos · no asignado {mm(sin)}")
    for k, v in sorted(motivos.items(), key=lambda kv: -kv[1][1]): print(f"  {k}: {v[0]} proyectos, {mm(v[1])}")

if __name__ == "__main__":
    main()
