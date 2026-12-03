"""Extrae entidades físicas (pozos, plataformas, ductos, instalaciones, campos, asignaciones)
del texto de los contratos y las valida contra los catálogos públicos de SENER.

Uso: python scripts/extraer_entidades.py
Entradas: textos/*.jsonl.gz, catalogos/sener/*.csv
Salidas: tablas/entidades.csv, tablas/contrato_entidad.csv
Reglas:
- Pozo: <campo>-<número>. El nombre del campo se corrige por similitud (errores de OCR);
  el número debe coincidir exacto. Validación: 'produccion_sep2026' si el pozo aparece en el
  catálogo de producción; 'campo_valido' si solo el campo existe (pozo cerrado o sin reporte).
- Plataforma marina: <campo>-<letra(s)> (Akal-C, Abkatun-A, Nohoch-A Enlace), con prefijos PB/PP/HA.
- Nombres de campo que también son palabras comunes (General, Sitio, Ku…) solo cuentan con guion.
- Cada relación guarda páginas, número de menciones y un fragmento de contexto.
"""
import csv, difflib, glob, gzip, json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

def sin_acentos(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
def clave(s): return re.sub(r"[^A-Z0-9]", "", sin_acentos(s).upper())

CAT = Path("catalogos/sener")

def catalogo(patron):
    """Lee el único CSV de catalogos/sener que coincide con el patrón (el mes cambia en cada
    actualización de SENER). Si hay varios, hay que dejar solo el vigente."""
    hallados = sorted(CAT.glob(patron))
    if len(hallados) != 1:
        raise SystemExit(f"Se esperaba un archivo {CAT}/{patron} y hay {len(hallados)}: {[h.name for h in hallados]}")
    print("catálogo:", hallados[0].name)
    return list(csv.DictReader(open(hallados[0], encoding="utf-8-sig")))

prod = catalogo("produccion_pozo/dgmpb_produccion_nacional_sep.csv")  # referencia: septiembre de 2026
res = catalogo("3_DGRH_reservas_campo*.csv")
asig = catalogo("titulos_asignacion_desarrollo_propio*.csv")

POZOS = {clave(r["nombre_pozo"]): r for r in prod}
CAMPOS = {}
for r in prod: CAMPOS.setdefault(clave(r["nombre_campo"]), {"nombre": r["nombre_campo"], "denominacion": r["denominacion"]})
for r in res: CAMPOS.setdefault(clave(r["nombre_campo"]), {"nombre": r["nombre_campo"], "denominacion": ""})
ASIG = {}
for a in asig:
    m = re.match(r"(A[ER]?)-(\d{4})", a["ultimo_nombre_asignacion"])
    if m: ASIG[m.group(1) + m.group(2)] = a

T = {Path(f).name.split(".")[0]: [json.loads(l) for l in gzip.open(f, "rt")] for f in sorted(glob.glob("textos/*.jsonl.gz"))}
minus = Counter()
for pags in T.values():
    for p in pags:
        for w in re.findall(r"\b[a-záéíóúñ]{2,}\b", p["texto"]): minus[clave(w)] += 1
AMBIGUOS = {c for c in CAMPOS if minus[c] >= 3 or len(c) <= 3}
NOMBRES = sorted((sin_acentos(v["nombre"]).upper() for v in CAMPOS.values() if len(v["nombre"]) >= 2), key=len, reverse=True)

def campo_de(nombre, permitir_ocr=True):
    """Devuelve la clave del campo en el catálogo o None. Con permitir_ocr, corrige errores de
    OCR por similitud (misma inicial, nombre de 5+ letras)."""
    k = clave(nombre)
    if k in CAMPOS: return k
    if not permitir_ocr or len(k) < 5: return None
    m = difflib.get_close_matches(k, [c for c in CAMPOS if c[0] == k[0]], n=1, cutoff=0.86)
    return m[0] if m else None

PALABRA = r"[A-ZÁÉÍÓÚÑa-záéíóúñ]+(?: [A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ]+)?"
RE_POZO = re.compile(r"\b(" + PALABRA + r")(-| )(\d{1,4})([A-Z]{0,3})\b(?![.,]\d|\s*%)")
RE_PLAT = re.compile(r"\b((?:P[BPAC]|HA|CA|E)-)?([A-ZÁÉÍÓÚÑ][a-záéíóúñA-ZÁÉÍÓÚÑ]{1,14})-([A-Z]{1,2}\d?)(?![\w-])( (?:Enlace|Perforación|Producción|Compresión|Habitacional|ENLACE|PERFORACION|PRODUCCION|COMPRESION|HABITACIONAL))?")
RE_DUCTO = re.compile(r"((?:oleoducto|gasoducto|oleogasoducto|acueducto|gasolinoducto|l[ií]nea de descarga)\s+(?:de\s+)?\d{1,2}(?:[.,]\d)?\s*(?:\"|”|''|pulgadas|pulg\.?|pg\.?)\s*(?:[øØ]\s*)?(?:x\s*[\d.,]+\s*km\.?\s*)?(?:de|del|desde)\s+[A-ZÁÉÍÓÚÑ][^,.;\n]{2,45}?\s+(?:a|al|hasta)\s+[A-ZÁÉÍÓÚÑ][^,.;\n]{2,45})", re.I)
RE_INST = re.compile(r"\b((?:Bater[ií]a(?: de [Ss]eparaci[oó]n)?|Estaci[oó]n de (?:[Cc]ompresi[oó]n|[Rr]ecolecci[oó]n|[Bb]ombeo|[Ss]eparaci[oó]n)|Centro de [Pp]roceso|Complejo [Pp]rocesador(?: de [Gg]as)?|Terminal [Mm]ar[ií]tima|Central de [Aa]lmacenamiento(?: y [Bb]ombeo)?|Planta (?:de [Ii]nyecci[oó]n|[Dd]eshidratadora|de [Tt]ratamiento))\s+(?:No\.\s*\d+\s+)?((?:[A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+)(?:\s+[A-ZÁÉÍÓÚÑ0-9][\w\-áéíóúñ]+){0,2}))")
RE_ASIG = re.compile(r"\b(A[ER]?)-(\d{4})(?:-\d?M)?(?:\s*-\s*(?:Campo\s+)?([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ \-]{2,30}))?")
RE_XY = re.compile(r"\b(\d{6}(?:[.,]\d{1,4})?)\s+(\d{7}(?:[.,]\d{1,4})?)\b")

ent = {}     # entidad_id -> fila
rel = defaultdict(lambda: {"paginas": set(), "menciones": 0, "contexto": ""})

def registrar(contrato, tipo, nombre, pagina, texto, inicio, **extra):
    eid = f"{tipo}:{clave(nombre)}"
    if eid not in ent: ent[eid] = {"entidad_id": eid, "tipo": tipo, "nombre": nombre, **extra}
    else:
        for k, v in extra.items():
            if v and not ent[eid].get(k): ent[eid][k] = v
    r = rel[(contrato, eid)]
    r["paginas"].add(pagina); r["menciones"] += 1
    if not r["contexto"]:
        r["contexto"] = re.sub(r"\s+", " ", texto[max(0, inicio - 80): inicio + 120]).strip()

for contrato, pags in T.items():
    for p in pags:
        t, pg = p["texto"], p["pagina"]
        # pozos
        for m in RE_POZO.finditer(t):
            nombre_txt, sep, num, suf = m.groups()
            if not nombre_txt[0].isupper(): continue
            # con guion se corrige el OCR por similitud; con espacio, el nombre debe ser exacto
            ocr = sep == "-"
            k = campo_de(nombre_txt, ocr) or campo_de(nombre_txt.split()[-1], ocr)
            if not k: continue
            if k in AMBIGUOS and sep != "-": continue
            if num in ("2000",) or (len(num) == 4 and num.startswith(("19", "20")) and sep == " "): continue  # años
            pozo_k = k + num + suf
            nom_campo = sin_acentos(CAMPOS[k]["nombre"]).upper()
            nombre = f"{nom_campo}-{num}{suf}"
            if pozo_k in POZOS:
                info = POZOS[pozo_k]
                registrar(contrato, "pozo", info["nombre_pozo"], pg, t, m.start(), campo=info["nombre_campo"],
                          asignacion_o_contrato=info["denominacion"], validacion="produccion_sep2026")
            else:
                registrar(contrato, "pozo", nombre, pg, t, m.start(), campo=CAMPOS[k]["nombre"],
                          asignacion_o_contrato=CAMPOS[k]["denominacion"], validacion="campo_valido")
            # coordenadas en la misma línea (tablas de inventario)
            linea = t[m.end(): t.find("\n", m.end()) if "\n" in t[m.end():] else len(t)]
            xy = RE_XY.search(linea)
            if xy:
                eid = f"pozo:{clave(POZOS[pozo_k]['nombre_pozo'] if pozo_k in POZOS else nombre)}"
                ent[eid].setdefault("utm_x", xy.group(1).replace(",", "."))
                ent[eid].setdefault("utm_y", xy.group(2).replace(",", "."))
                ent[eid].setdefault("fuente_coordenadas", f"{contrato} p.{pg}")
        # plataformas
        for m in RE_PLAT.finditer(t):
            pref, nom, letra, desc = m.groups()
            k = campo_de(nom)
            if not k: continue
            nombre = f"{pref or ''}{sin_acentos(CAMPOS[k]['nombre']).upper()}-{letra}{(' ' + sin_acentos(desc).upper().strip()) if desc else ''}"
            registrar(contrato, "plataforma", nombre, pg, t, m.start(), campo=CAMPOS[k]["nombre"],
                      asignacion_o_contrato=CAMPOS[k]["denominacion"], validacion="campo_valido")
        # ductos
        for m in RE_DUCTO.finditer(t):
            nombre = re.sub(r"\s+", " ", m.group(1)).strip()
            registrar(contrato, "ducto", nombre, pg, t, m.start(), validacion="sin_validar")
        # instalaciones
        for m in RE_INST.finditer(t):
            nombre = re.sub(r"\s+", " ", m.group(1)).strip()
            nombre = re.sub(r"(?<=[A-Za-záéíóú]) \d{1,5}\b", "", nombre)          # números de columna pegados
            nombre = re.sub(r"\b(Nota|Las|Los|Batería|Bateria)$", "", nombre).strip()
            nombre = re.sub(r"^Bateria\b", "Batería", nombre)
            if re.search(r"\b(de|del|la|el|y|en)$", nombre, re.I) or len(nombre.split()) < 2: continue
            registrar(contrato, "instalacion", nombre, pg, t, m.start(), validacion="sin_validar")
        # asignaciones
        for m in RE_ASIG.finditer(t):
            k = m.group(1) + m.group(2)
            if k in ASIG:
                a = ASIG[k]
                registrar(contrato, "asignacion", a["ultimo_nombre_asignacion"], pg, t, m.start(),
                          clase=a["clase"], estado=a["estado"], validacion="catalogo_asignaciones")

Path("tablas").mkdir(exist_ok=True)
campos_e = ["entidad_id", "tipo", "nombre", "campo", "asignacion_o_contrato", "clase", "estado", "utm_x", "utm_y", "fuente_coordenadas", "validacion"]
with open("tablas/entidades.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, campos_e, extrasaction="ignore"); w.writeheader()
    for e in sorted(ent.values(), key=lambda e: (e["tipo"], e["nombre"])): w.writerow(e)
with open("tablas/contrato_entidad.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["contrato", "entidad_id", "tipo", "menciones", "paginas", "contexto"])
    for (c, eid), r in sorted(rel.items()):
        pags = sorted(r["paginas"])
        w.writerow([c, eid, ent[eid]["tipo"], r["menciones"], " ".join(map(str, pags[:30])) + (" …" if len(pags) > 30 else ""), r["contexto"]])
cnt = Counter(e["tipo"] for e in ent.values()); val = Counter((e["tipo"], e["validacion"]) for e in ent.values())
print("entidades:", dict(cnt)); print("validación:", dict(val)); print("relaciones:", len(rel))
