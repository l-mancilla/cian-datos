"""Extrae la inversión por proyecto de Pemex Exploración y Producción de Cuenta Pública y PEF,
y liga cada proyecto con asignaciones y campos.

Uso: python scripts/extraer_inversion.py
Entradas (texto de los PDF de Hacienda, ver scripts/prueba_hacienda.sh):
  fuentes/hacienda/cp<año>_ppi_pep.pdf(.txt)   Cuenta Pública, detalle de programas y proyectos de inversión
  fuentes/hacienda/pie_*pef<año>_pep.pdf(.txt) PEF/PPEF, programas y proyectos de inversión (calendario y monto asignado)
  Los .txt salen de pdftotext -layout; las cifras del PEF se leen del PDF con pdfplumber, por coordenadas,
  porque en el texto las columnas se recorren cuando hay celdas vacías.
  catalogos/sener/*.csv                      asignaciones, producción por pozo y reservas por campo
Salidas:
  tablas/inversion_cp.csv         una fila por proyecto y año de Cuenta Pública (aprobado, modificado, pagado, avances)
  tablas/inversion_pef.csv        una fila por proyecto y edición del PEF (descripción, costo, flujo estimado, asignado)
  tablas/proyecto_campo.csv       proyecto → asignación → campo, con el método y la evidencia de cada liga
  tablas/inversion_proyectos.csv  catálogo de proyectos: descripción, campos ligados y motivo si no hay liga
Cada extracción se valida contra los totales que trae el propio documento.
"""
import csv, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

SRC = Path("fuentes/hacienda"); CAT = Path("catalogos/sener"); OUT = Path("tablas")
NUM = r"-?[\d,]+"

def entero(s): return int(s.replace(",", "")) if s and s.strip() not in ("", "-") else None
def decimal(s): return float(s.replace(",", "")) if s and s.strip() not in ("", "-") else None
def sin_acentos(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
def juntar_letras(s):
    """Algunos nombres vienen con las letras separadas en el PDF: 'U k u n' → 'Ukun'."""
    return re.sub(r"\b(?:\w ){2,}\w\b", lambda m: m.group().replace(" ", ""), s) if re.fullmatch(r"(?:\w ){2,}\w", s) else s

def norm_clave(c):
    """Clave de cartera comparable entre documentos: '00000051294' y '51294' son la misma."""
    c = re.sub(r"\s+", " ", c.strip())
    return c.lstrip("0") if c.isdigit() else c

# ───────────────────────── Cuenta Pública ─────────────────────────
# la clave va sangrada; si el nombre es largo, empieza en la misma línea y la entidad y la fecha bajan
RE_CP = re.compile(r"^(?:\s{10,}|(?P<nombre>\S.*?)\s+)(?P<clave>\d{3} \d{2} \d{3}|\d{4}T[0-9A-Z]{2}\d{4}|\d{11})\s+(?:(?P<ent>[A-Z]{2,4}\.?)\s+)?(?:(?P<ini>\d\d-\d{4})\s+)?"
                   rf"(?P<total>{NUM})\s+(?P<apr>{NUM})\s+(?P<mod>{NUM})\s+(?P<pag>{NUM})\s+(?P<p_apr>-?[\d.,]+)\s+(?P<p_mod>-?[\d.,]+)"
                   r"(?:\s+(?P<f_prog>-?[\d.,]+)\s+(?P<f_real>-?[\d.,]+)\s+(?P<f_acum>-?[\d.,]+))?\s*$")
RE_CP_TOTAL = re.compile(rf"^TOTAL\s+({NUM})\s+({NUM})\s+({NUM})\s+({NUM})")
RE_SECCION = re.compile(rf"^([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ ,]+?)\s{{2,}}{NUM}\s")
ENCABEZADO = re.compile(r"^(TIPOS DE PROGRAMAS|DENOMINACI|PROYECTOS, DENOM|NOTAS\s*$|\s*\d+/|Cuenta Pública)")

def leer_cp(ruta, anio):
    filas, actual, seccion, total = [], None, "", None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if (m := RE_CP_TOTAL.match(linea)) and total is None:
            total = [entero(x) for x in m.groups()]; continue
        if (m := RE_CP.match(linea)):
            g = m.groupdict()
            actual = {"anio": anio, "clave": norm_clave(g["clave"]), "tipo": seccion, "nombre": g["nombre"] or "", "entidad": (g["ent"] or "").rstrip("."),
                      "inicio": g["ini"] or "", "fin": "", "inversion_total": entero(g["total"]), "aprobado": entero(g["apr"]),
                      "modificado": entero(g["mod"]), "pagado": entero(g["pag"]),
                      "avance_financiero_pagado_aprobado": decimal(g["p_apr"]), "avance_financiero_pagado_modificado": decimal(g["p_mod"]),
                      "avance_fisico_programado": decimal(g["f_prog"]), "avance_fisico_real": decimal(g["f_real"]),
                      "avance_fisico_acumulado": decimal(g["f_acum"]), "programa_presupuestario": ""}
            filas.append(actual); continue
        if (m := RE_SECCION.match(linea)) and not linea.startswith("TOTAL"):
            seccion = m.group(1).strip(); actual = None; continue
        if actual is None or not linea.strip(): continue
        s = linea.strip()
        if re.fullmatch(r"\d\d-\d{4}", s): actual["fin" if actual["inicio"] else "inicio"] = s; continue
        if (m := re.fullmatch(r"([A-Z]{2,4})\.?\s+(\d\d-\d{4})", s)) and not actual["entidad"]:
            actual["entidad"], actual["inicio"] = m.groups(); continue
        if s.startswith("T9G -"): continue
        if (m := re.match(r"([A-Z]-\d{3}-.*?)(?:\s{2,}|$)", s)):
            actual["programa_presupuestario"] = m.group(1).strip(); continue
        if actual["programa_presupuestario"]:
            # segunda línea del programa presupuestario ("hidrocarburos"); lo demás son encabezados de página
            if re.fullmatch(r"[a-záéíóúñ ]+", s): actual["programa_presupuestario"] += " " + s
            continue
        if not linea[0].isspace() and not ENCABEZADO.match(linea) and not actual["programa_presupuestario"]:
            actual["nombre"] = (actual["nombre"] + " " + s).strip()
    for f in filas: f["nombre"] = juntar_letras(f["nombre"])
    return filas, total

# ───────────────────────── PEF / PPEF ─────────────────────────
RE_PIE_CLAVE = re.compile(r"^ {0,2}(?P<clave>\d{3} \d{2} \d{3}|\d{4}T[0-9A-Z]{2}\d{4}|\d{4,11})\s{2,}(?=\S)")
RE_PIE_TOTAL = re.compile(r"TOTAL \((\d+)\)\s+(" + NUM + r")\s+(" + NUM + r")")

COLS_PIE = ["costo_total", "anios_anteriores", "flujo_anio", "flujo_anio_mas_1", "flujo_anio_mas_2",
            "flujo_anio_mas_3_y_despues", "monto_asignado", "recursos_fiscales", "recursos_propios"]

def cifras_pie(pdf):
    """{clave: {columna: monto}} y {sección: {columna: total}} leyendo coordenadas del PDF.
    Cada cifra va a la columna cuyo encabezado le queda más cerca por su borde derecho."""
    import pdfplumber
    filas, totales = {}, {}
    with pdfplumber.open(pdf) as doc:
        for pg in doc.pages:
            ws = pg.extract_words()
            enc = [w for w in ws if w["top"] < 160]
            def x1(texto, cond=lambda w: True):
                c = [w for w in enc if w["text"] == texto and cond(w)]
                return c[0]["x1"] if c else None
            anios = sorted((w for w in enc if re.fullmatch(r"20\d\d", w["text"]) and 140 < w["top"] < 155 and 440 < w["x0"] < 580), key=lambda w: w["x0"])
            anclas = [x1("TOTAL", lambda w: w["x0"] < 400), x1("ANTERIORES")] + [w["x1"] for w in anios[:3]] + \
                     [x1("ADELANTE"), x1("TOTAL", lambda w: w["x0"] > 600), x1("FISCALES"), x1("PROPIOS")]
            if None in anclas or len(anios) < 3: raise SystemExit(f"{pdf}: no se encontraron los encabezados de la página {pg.page_number}")
            # renglones: palabras a menos de 2 pt de altura entre sí (round() parte renglones en x.5)
            renglones, ultimo = [], None
            for w in sorted((w for w in ws if w["top"] >= 160), key=lambda w: w["top"]):
                if ultimo is None or w["top"] - ultimo > 2: renglones.append([])
                renglones[-1].append(w); ultimo = w["top"]
            for fila in renglones:
                fila.sort(key=lambda w: w["x0"])
                nums = [w for w in fila if w["x0"] > anclas[0] - 60 and re.fullmatch(r"-?\d{1,3}(?:,\d{3})*", w["text"])]
                if not nums: continue
                v = {}
                for w in nums:
                    i = min(range(len(anclas)), key=lambda i: abs(w["x1"] - anclas[i]))
                    v[COLS_PIE[i]] = entero(w["text"])
                izq = " ".join(w["text"] for w in fila if w["x0"] < 66)
                texto = " ".join(w["text"] for w in fila)
                if (m := re.search(r"(CON|SIN) ASIGNACI|TOTAL \(", texto)):
                    totales["total" if m.group().startswith("TOTAL") else m.group(1).lower() + " asignación"] = v
                elif re.fullmatch(r"\d{3} \d{2} \d{3}|\d{4}T[0-9A-Z]{2}\d{4}|\d{4,11}", izq):
                    filas[norm_clave(izq)] = v
    return filas, totales

def leer_pie(ruta):
    texto = ruta.read_text(encoding="utf-8")
    anio = int(re.search(r"EGRESOS DE LA FEDERACI[ÓO]N (\d{4})", texto).group(1))
    filas, actual, cols, seccion = [], None, None, ""
    for linea in texto.splitlines():
        if "REGISTRADOS CON ASIGNACI" in linea: seccion = "con asignación"; actual = None; continue
        if "REGISTRADOS SIN ASIGNACI" in linea: seccion = "sin asignación"; actual = None; continue
        if (m := RE_PIE_CLAVE.match(linea)) and re.search(r"\d{1,3},\d{3},\d{3}", linea):
            cuerpo = linea[m.end():]
            nums = list(re.finditer(r"(?<=\s)-?\d{1,3}(?:,\d{3})+(?![.\d])|(?<=\s)0(?=\s|$)", cuerpo))  # sin decimales: «1,285.2 km2» es texto
            texto_izq = cuerpo[: nums[0].start()] if nums else cuerpo
            partes = [(p.start() + m.end(), p.group()) for p in re.finditer(r"\S(?:.*?\S)?(?=\s{2,}|\s*$)", texto_izq)]
            # nombre, descripción, entidad federativa (número) y tipo de proyecto
            ient = next((i for i, (_, t) in enumerate(partes) if re.fullmatch(r"\d{1,2}", t)), None)
            if ient is None or ient < 1: actual = None; continue
            nombre = partes[0][1]; desc = " ".join(t for _, t in partes[1:ient]); tipo = " ".join(t for _, t in partes[ient + 1:])
            cols = {"desc": partes[1][0] if ient > 1 else partes[ient][0] - 1, "ent": partes[ient][0],
                    "tipo": partes[ient + 1][0] if ient + 1 < len(partes) else 10**6}
            v = [entero(n.group()) for n in nums]
            actual = {"anio_pef": anio, "seccion": seccion, "clave": norm_clave(m.group("clave")), "nombre": nombre,
                      "descripcion": desc, "entidad_federativa": partes[ient][1], "tipo": tipo,
                      "costo_total": v[0] if len(v) > 0 else None, "anios_anteriores": v[1] if len(v) > 1 else None,
                      "flujo_anio": v[2] if len(v) > 2 else None, "flujo_anio_mas_1": v[3] if len(v) > 3 else None,
                      "flujo_anio_mas_2": v[4] if len(v) > 4 else None, "flujo_anio_mas_3_y_despues": v[5] if len(v) > 5 else None,
                      "monto_asignado": v[-1] if len(v) > 6 else None}
            filas.append(actual); continue
        if actual is None or not linea.strip() or re.search(r"\d{1,3},\d{3},\d{3}", linea): continue
        if re.search(r"P[áa]gina:|ENTIDAD:|IDENTIFICACI|PRESUPUESTO DE EGRESOS|PROGRAMAS Y PROYECTOS DE INVERSI|\( pesos", linea):
            actual = None; continue   # cambio de página: las continuaciones no cruzan de página
        # continuación: cada fragmento va a la columna donde empieza
        for p in re.finditer(r"\S(?:.*?\S)?(?=\s{2,}|\s*$)", linea):
            x, t = p.start(), p.group()
            if x < cols["desc"] - 1: actual["nombre"] += " " + t
            elif x < cols["ent"] - 1: actual["descripcion"] += " " + t
            elif x >= cols["tipo"] - 1: actual["tipo"] += " " + t
    for f in filas:
        for k in ("nombre", "descripcion", "tipo"):
            f[k] = re.sub(r"(\w)- (\w)", r"\1-\2", re.sub(r"\s+", " ", f[k])).strip()
        f["nombre"] = juntar_letras(f["nombre"])
    cifras, totales = cifras_pie(ruta.with_suffix(""))
    for f in filas:
        v = cifras.get(f["clave"])
        if v is None: raise SystemExit(f"{ruta}: la clave {f['clave']} no aparece en el PDF")
        for c in COLS_PIE: f[c] = v.get(c)
    tot = RE_PIE_TOTAL.search(texto)
    return anio, filas, (int(tot.group(1)), entero(tot.group(2))) if tot else None, totales

# ───────────────────────── Ligas con campos ─────────────────────────
def catalogo(patron):
    h = sorted(CAT.glob(patron))
    if len(h) != 1: raise SystemExit(f"Se esperaba un archivo {CAT}/{patron} y hay {len(h)}")
    return list(csv.DictReader(open(h[0], encoding="utf-8-sig")))

def clave_txt(s): return re.sub(r"[^A-Z0-9]", "", sin_acentos(s).upper())

def ligar(proyectos):
    prod = catalogo("produccion_pozo/dgmpb_produccion_nacional_sep.csv"); res = catalogo("3_DGRH_reservas_campo*.csv")  # producción de referencia: septiembre de 2026
    asig = catalogo("titulos_asignacion_desarrollo_propio*.csv")
    ASIG = {}
    for a in asig:
        if (m := re.match(r"(A[ER]?)-(\d{4})", a["ultimo_nombre_asignacion"])): ASIG[m.group(1) + "-" + m.group(2)] = a
    campos_de_asig = defaultdict(set)
    for r in prod:
        if (m := re.match(r"(A[ER]?)-(\d{4})", r["denominacion"])): campos_de_asig[m.group(1) + "-" + m.group(2)].add(r["nombre_campo"])
    CAMPOS = {}
    for r in prod + res: CAMPOS.setdefault(clave_txt(r["nombre_campo"]), r["nombre_campo"])
    # nombres de campo que también son palabras de las descripciones ("Integral", "Grande", "Campo") no cuentan
    GENERICOS = {"INTEGRAL", "GRANDE", "CAMPO", "CAMPOS", "NORTE", "SUR", "ESTE", "OESTE", "MAR", "PLAYA", "MESA", "LOMA", "RIO", "SAN"}
    ORDEN = sorted((k for k in CAMPOS if k not in GENERICOS and len(k) >= 2), key=lambda k: -len(CAMPOS[k]))
    ligas = []
    for clave, p in proyectos.items():
        vistos = set()
        def agrega(asignacion, campo, metodo, evidencia):
            k = campo.upper() if campo else ("", asignacion)   # un campo se liga una sola vez por proyecto
            if k in vistos: return
            vistos.add(k)
            ligas.append({"clave": clave, "proyecto": p["nombre"], "asignacion": asignacion, "campo": campo, "metodo": metodo, "evidencia": evidencia})
        # 1) asignación en el nombre del proyecto (A-0338-M-Campo Tintal)
        for m in re.finditer(r"\b(A[ER]?)-(\d{4})\b", p["nombre"]):
            k = m.group(1) + "-" + m.group(2)
            nombre_asig = ASIG[k]["ultimo_nombre_asignacion"] if k in ASIG else k
            cs = sorted(campos_de_asig.get(k, []))
            for c in cs: agrega(nombre_asig, c, "asignacion_en_nombre", "campo con producción reportada en la asignación (SENER)")
            mc = re.search(r"Campo\s+(.+)$", p["nombre"], re.I)
            if mc and clave_txt(mc.group(1)) in CAMPOS: agrega(nombre_asig, CAMPOS[clave_txt(mc.group(1))], "asignacion_en_nombre", "campo en el nombre de la asignación")
            if not cs and not mc: agrega(nombre_asig, "", "asignacion_en_nombre", "asignación sin campos en el catálogo de producción")
        # 2) campos nombrados en el nombre o la descripción: nombres completos, del más largo al más corto,
        #    tachando lo ya usado ("Sitio Grande" no deja suelto "Grande")
        original = p["nombre"] + " · " + p["descripcion"]
        # misma longitud que el original, carácter por carácter, para que las posiciones coincidan ("Ø" no desaparece)
        texto = "".join(d if len(d := sin_acentos(c).upper()) == 1 else " " for c in original).replace("-", " ")
        for k in ORDEN:
            nombre = CAMPOS[k]
            patron = r"(?<![A-Z0-9])" + r"[ ]+".join(map(re.escape, sin_acentos(nombre).upper().replace("-", " ").split())) + r"(?![A-Z0-9])"
            for m in re.finditer(patron, texto):
                antes = texto[max(0, m.start() - 30): m.start()]
                if re.search(r"MUNICIPIOS? DE( [A-Z]+)*,? *$|ESTADOS? DE( [A-Z]+)*,? *$", antes): continue
                if original[m.start()].islower(): continue        # "petrolero" no es el campo Petrolero
                if re.match(r"-[A-ZÁÉÍÓÚÑ]{1,2}\d?(?![a-záéíóúñ])", original[m.end():]): continue   # Yaxché-C, Tsimin-A: plataforma
                agrega("", nombre, "campo_en_texto", re.sub(r"\s+", " ", original[max(0, m.start() - 40): m.end() + 40]))
                texto = texto[:m.start()] + "#" * (m.end() - m.start()) + texto[m.end():]
    return ligas

def escribir(nombre, filas):
    OUT.mkdir(exist_ok=True)
    with open(OUT / nombre, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(filas[0].keys())); w.writeheader(); w.writerows(filas)

def main():
    ok = True
    cp = []
    for ruta in sorted(SRC.glob("cp*_ppi_pep.pdf.txt")):
        anio = int(re.search(r"cp(\d{4})", ruta.name).group(1))
        filas, total = leer_cp(ruta, anio)
        suma = [sum(f[k] or 0 for f in filas) for k in ("inversion_total", "aprobado", "modificado", "pagado")]
        cuadra = total == suma
        ok &= cuadra
        print(f"Cuenta Pública {anio}: {len(filas)} proyectos · {'cuadra con el TOTAL' if cuadra else f'NO cuadra: total {total} vs suma {suma}'}"
              f" · sin nombre: {sum(not f['nombre'] for f in filas)}")
        cp += filas
    pef = []
    for ruta in sorted(SRC.glob("pie_*pef*_pep.pdf.txt")):
        anio, filas, total, totales = leer_pie(ruta)
        n_tot, _ = total or (None, None)
        # cada columna, por sección y en total, contra los renglones de totales del documento
        difs = []
        for sec, grupo in (("con asignación", [f for f in filas if f["seccion"] == "con asignación"]),
                           ("sin asignación", [f for f in filas if f["seccion"] == "sin asignación"]), ("total", filas)):
            esperado = totales.get(sec, {})
            for c in COLS_PIE:
                suma = sum(f[c] or 0 for f in grupo)
                if suma != (esperado.get(c) or 0): difs.append(f"{sec}/{c}: {suma:,} vs {esperado.get(c) or 0:,}")
        cuadra = len(filas) == n_tot and not difs
        ok &= cuadra
        print(f"PEF {anio}: {len(filas)} proyectos · {'cuadran las 9 columnas con los totales' if cuadra else 'NO cuadra: ' + '; '.join(difs[:6])}"
              f" · sin descripción: {sum(not f['descripcion'] for f in filas)}")
        pef += filas
    escribir("inversion_cp.csv", cp); escribir("inversion_pef.csv", pef)
    # catálogo de proyectos: descripción de la edición más reciente del PEF; si no, nombre de Cuenta Pública
    proyectos = {}
    for f in sorted(pef, key=lambda f: f["anio_pef"]): proyectos[f["clave"]] = {"nombre": f["nombre"], "descripcion": f["descripcion"]}
    for f in cp: proyectos.setdefault(f["clave"], {"nombre": f["nombre"], "descripcion": ""})
    ligas = ligar(proyectos)
    escribir("proyecto_campo.csv", ligas)
    # catálogo de proyectos con cobertura de la liga y, si no hay, el motivo
    n_campos = Counter(l["clave"] for l in ligas if l["campo"])
    prog = {f["clave"]: f["programa_presupuestario"] for f in cp}
    cat = []
    for clave, p in sorted(proyectos.items()):
        d = (p["nombre"] + " " + p["descripcion"]).lower()
        if n_campos[clave] or any(l["clave"] == clave for l in ligas): motivo = ""
        elif prog.get(clave, "").startswith(("K-027", "K-028", "K-030")) or re.match(r"(proyecto de )?adquisici|programa de mantenimiento|pre ?inversi", p["nombre"].lower()): motivo = "equipo, mantenimiento o estudios"
        elif "área contractual" in d or "area contractual" in d: motivo = "área contractual (contrato de exploración y extracción)"
        elif re.search(r"explorat|incorporaci[oó]n de reservas", d): motivo = "exploración por área, sin campos nombrados"
        else: motivo = "la descripción no nombra campos"
        cat.append({"clave": clave, "nombre": p["nombre"], "descripcion": p["descripcion"], "campos_ligados": n_campos[clave], "motivo_sin_liga": motivo})
    escribir("inversion_proyectos.csv", cat)
    print("Proyectos sin liga por motivo:", dict(Counter(c["motivo_sin_liga"] for c in cat if c["motivo_sin_liga"])))
    con = {l["clave"] for l in ligas}
    print(f"Ligas proyecto→campo: {len(ligas)} · proyectos ligados {len(con)} de {len(proyectos)} · por método {dict(Counter(l['metodo'] for l in ligas))}")
    if not ok: sys.exit("Alguna extracción no cuadra con los totales del documento")

if __name__ == "__main__":
    main()
