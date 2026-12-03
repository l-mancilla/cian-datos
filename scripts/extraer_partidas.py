"""Extrae partidas (conceptos de catálogos y anexos de precios) del texto de los contratos.

Uso: python scripts/extraer_partidas.py
Entrada: textos/*.jsonl.gz (texto con columnas separadas por espacios, de la capa de texto o del OCR)
Salida: tablas/partidas.csv.gz
Regla: una línea es partida si tiene (1) clave de partida al inicio, (2) una descripción y
(3) una columna de unidad reconocida; los números que siguen a la unidad se leen como
cantidad, precio unitario e importe, según cuántos haya. Las líneas siguientes sin clave
ni números se agregan a la descripción. Cada partida guarda su página.
"""
import csv, glob, gzip, json, re
from pathlib import Path

UNIDADES = {"PZA","PZAS","PIEZA","PIEZAS","SERVICIO","SERVICIOS","SERV","LOTE","JGO","JUEGO","M","ML","M2","M3","KG","TON",
            "LT","LTS","LITRO","LITROS","GAL","GALON","DIA","DÍA","DIAS","DÍAS","HR","HRS","HORA","HORAS","MES","MESES","KM",
            "POZO","EQUIPO","UNIDAD","UNIDADES","CAJA","TAMBOR","CUBETA","ROLLO","TRAMO","VIAJE","EVENTO","REPORTE","ESTUDIO",
            "TRABAJO","OPERACION","OPERACIÓN","PRUEBA","JORNADA","TURNO","PAQUETE","KIT","SET","PAR","BARRIL","MILLAR",
            "TONELADA","METRO","LB","SACO","BOLSA","DIA-EQUIPO","EQUIPO-DIA","OBRA","INFORME","ACTIVIDAD","ESTIMACION"}
RE_CLAVE = re.compile(r"^(?:\d{1,4}(?:\.\d{1,3}){0,4}\.?|[A-Z]{1,4}[-.]?\d{1,4}(?:[.-]\d{1,4}){0,3}|[IVX]{1,4}\.\d{1,3}(?:\.\d{1,3})*)$")
RE_NUM = re.compile(r"^\$?\s*-?[\d]{1,3}(?:,\d{3})*(?:\.\d+)?$|^\$?\s*-?\d+(?:\.\d+)?$")

def num(c): return float(re.sub(r"[^\d.\-]", "", c)) if RE_NUM.match(c.strip()) else None
def celdas(linea): return [c.strip() for c in re.split(r"\s{2,}|\s\|\s", linea.strip()) if c.strip() and c.strip() != "$"]

filas = []
for f in sorted(glob.glob("textos/*.jsonl.gz")):
    contrato = Path(f).name.split(".")[0]
    for p in (json.loads(l) for l in gzip.open(f, "rt")):
        actual = None
        for linea in p["texto"].splitlines():
            c = celdas(linea)
            if not c: continue
            iu = next((i for i, x in enumerate(c) if x.upper().rstrip(".") in UNIDADES), None)
            if len(c) >= 3 and RE_CLAVE.match(c[0]) and iu is not None and iu >= 2:
                desc = " ".join(c[1:iu])
                if not re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]{3}", desc) or re.match(r"(Elabor|Revis|Autoriz|Firma)", desc): actual = None; continue
                crudos = [x for x in c[iu + 1:] if num(x) is not None]
                nums = [num(x) for x in crudos]
                cant = pu = imp = None
                if len(nums) == 1:   # un solo número: con centavos es precio unitario; entero, cantidad
                    if re.search(r"\.\d{2}$", crudos[0].strip()): pu = nums[0]
                    else: cant = nums[0]
                elif len(nums) == 2: cant, pu = nums
                elif len(nums) >= 3: cant, pu, imp = nums[:3]
                actual = {"contrato": contrato, "pagina": p["pagina"], "metodo": p["metodo"], "clave": c[0].rstrip("."),
                          "concepto": desc, "unidad": c[iu].upper().rstrip("."), "cantidad": cant,
                          "precio_unitario": pu, "importe": imp}
                filas.append(actual)
            elif actual and len(c) <= 2 and not any(num(x) is not None for x in c) and len(actual["concepto"]) < 400:
                actual["concepto"] += " " + " ".join(c)      # descripción en varias líneas
            else:
                actual = None

Path("tablas").mkdir(exist_ok=True)
campos = ["contrato", "pagina", "metodo", "clave", "concepto", "unidad", "cantidad", "precio_unitario", "importe"]
with gzip.open("tablas/partidas.csv.gz", "wt", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, campos); w.writeheader(); w.writerows(filas)
from collections import Counter
print("partidas:", len(filas)); print(Counter(r["contrato"] for r in filas).most_common())
print("con precio unitario:", sum(1 for r in filas if r["precio_unitario"] is not None))
