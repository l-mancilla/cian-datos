"""Extrae coordenadas de los textos de los contratos: vértices de áreas contractuales y puntos (pozos, sitios).

Fuente: textos/*.jsonl.gz. Solo se leen páginas con contexto de coordenadas (coordenadas, UTM, datum, X/Y) o a
tres páginas o menos de una que lo tenga: sin eso, los pares de números grandes suelen ser cantidades.

Tres formatos:
- Vértice: número, longitud y latitud en grados-minutos-segundos y X, Y en UTM. Se valida uno contra otro.
- Punto con coordenada decimal: etiqueta, X, Y, longitud y latitud decimales.
- Punto: etiqueta (campo y pozo, sitio…), X, Y y atributos (año de perforación, profundidad, tipo).

Zona UTM: la explícita («Z14», «zona 14») o la de la longitud de los vértices del mismo contrato.
Datum: la palabra que sigue a «UTM» en la página (NAD27 / WGS84 / ITRF08; el OCR la deforma: «nar-z7», «wscss»).
Sin datum se supone WGS84 y queda anotado; NAD27 frente a WGS84 mueve el punto unos 200 m.

Validación:
- Vértices: distancia entre la posición geográfica y la UTM; el área del polígono contra la superficie que declara el texto.
- Puntos: dentro del polígono de su contrato (con 2 km de margen) cuando lo hay; distancia a la mediana del contrato.
- Pozos: liga con los pozos de SENER (lago/dim/pozos.parquet) por nombre normalizado.

Uso: python scripts/extraer_coordenadas.py     (requiere duckdb, pyproj y shapely)
Salidas: tablas/coordenadas_puntos.csv, tablas/coordenadas_vertices.csv, tablas/areas_contractuales.csv,
         lago/geo/{puntos_contratos,areas_contractuales}.parquet y .geojson, tablas/COORDENADAS.md.
"""
import csv, json, re, statistics, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import duckdb
from pyproj import Geod, Transformer
from shapely.geometry import Point, Polygon, mapping

T = Path("tablas"); GEO = Path("lago/geo")
# contratos sin vértices ni zona escrita: zona por la ubicación conocida del área
ZONA_MANUAL = {"424102889": (14, "Área Contractual Ébano, San Luis Potosí (~98.4° O)")}
GEOD = Geod(ellps="WGS84")

NUM_X = r"([1-8]\d{2}[,]?\d{3}(?:\s?[.,]\s?\d{1,4})?)"
NUM_Y = r"([1-3][,]?\d{3}[,/]{0,2}\d{3}(?:\s?[.,]\s?\d{1,4})?)"
RX_PAR = re.compile(NUM_X + r"\s*[|;]?\s*[|;]?\s+" + NUM_Y + r"(?!\d)")
RX_CTX = re.compile(r"(?i)coordenad|\butm|nad\s*-?\s*27|itrf|wgs\s*-?\s*84|\bdatum\b")
GMS = r"(\d{2,3})\D{0,3}?\s?(\d{1,2})\D{0,3}?\s?(\d{1,2}(?:[.,]\d+)?)"
RX_VERT = re.compile(r"^\W*[A-Za-z]?\W*(\d{1,3})[\s_|\[\]¡!]+" + GMS + r"[^\d]{0,8}?\s*" + GMS + r"\D")
RX_DEC = re.compile(r"(-\d{2,3}\.\d{3,})\s*\|?\s*(\d{2}\.\d{3,})")
RX_SECCION = re.compile(r"(?i)\bpozos?\s+(productores|taponados|cerrados|inyectores|abandonados|improductivos|en espera\b[^|\n]{0,20}|operando|activos|inactivos)")
RX_SUP = re.compile(r"(?i)superf[ií]cie (?:aproximada )?de\s*([\d,.]+)\s*(km|kil[oó]metros)")

def num(s):
    s = re.sub(r"[\s/]", "", s)
    m = re.fullmatch(r"([\d,]+?)[.,](\d{1,4})", s)   # el último separador con 1-4 dígitos es el decimal
    entero, dec = (m.group(1), m.group(2)) if m and len(m.group(1).replace(",", "")) in (6, 7) else (s, "")
    return float(entero.replace(",", "").replace(".", "") + ("." + dec if dec else ""))

CONFUSIONES = {"8": "63", "6": "850", "9": "3", "3": "98", "5": "6", "0": "6", "7": "1", "1": "7", "2": "7"}

def variantes(v, posiciones, digitos_enteros):
    """Lecturas alternativas de un número con errores típicos de OCR: decimal perdido y dígitos confundidos."""
    base = {v}
    if v >= 10 ** digitos_enteros: base.add(v / 100)                      # 82149428 → 821494.28
    out = set(base)
    for b in base:
        t = f"{b:.2f}"
        for i in posiciones:
            for alt in CONFUSIONES.get(t[i], ""):
                out.add(float(t[:i] + alt + t[i + 1:]))
    return out

def gms(g, m, s): return int(g) + int(m) / 60 + float(s.replace(",", ".")) / 3600

def clave(s): return re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper())

def datum_de(texto):
    """Datum de la palabra que sigue a «UTM» (el OCR la deforma) o de una mención explícita en la página.
    NAD27: contiene 27/z7 o empieza con «na» (nad27, nar-z7, nat-27). WGS84: «w» + g/o/s/c (wgs84, woss4, wscss).
    Otra cosa (p. ej. «wr22») no decide: se usa el del resto del contrato."""
    m = re.search(r"(?i)\bUTM[\s,:]*([A-Za-z0-9\-]{3,8})", texto)
    t = m.group(1).lower() if m else ""
    if re.search(r"(?i)nad\s*-?\s*27", texto) or "27" in t or "z7" in t or t.startswith("na"): return "NAD27", "texto"
    if re.search(r"(?i)itrf", texto) or t.startswith("itrf"): return "ITRF08", "texto"
    if re.search(r"(?i)wgs\s*-?\s*84", texto) or re.match(r"w[gosc]", t): return "WGS84", "texto"
    return None, None

def zona_de(texto):
    m = re.search(r"(?i)\b(?:zona|z)\s*-?\s*(1[1-6])\b", texto)
    return int(m.group(1)) if m else None

def zona_lon(lon): return int((lon + 180) // 6) + 1

_trans = {}
def a_geo(x, y, zona, datum):
    epsg = (26700 if datum == "NAD27" else 32600) + zona      # ITRF08 ≈ WGS84 (diferencia de 1 m o menos)
    if epsg not in _trans: _trans[epsg] = Transformer.from_crs(f"EPSG:{epsg}", "EPSG:4326", always_xy=True)
    return _trans[epsg].transform(x, y)

def leer_paginas():
    con = duckdb.connect()
    filas = con.execute("""
        select contrato, pagina, texto from read_json('textos/*.jsonl.gz', format = 'newline_delimited',
             columns = {contrato: 'VARCHAR', pagina: 'INTEGER', metodo: 'VARCHAR', texto: 'VARCHAR'})
        where texto is not null and (regexp_matches(texto, '\\d{3},?\\d{3}\\D{1,6}[1-3],?\\d{3},?\\d{3}')
                                     or regexp_matches(texto, '(?i)coordenad|\\butm|nad\\s*-?\\s*27|itrf|wgs\\s*-?\\s*84'))
        order by contrato, pagina""").fetchall()
    por = defaultdict(dict)
    for c, p, t in filas: por[c][p] = t
    return por

def main():
    por = leer_paginas()
    vertices, puntos, trayectorias = [], [], []
    for ct, pags in por.items():
        con_ctx = [p for p, t in pags.items() if RX_CTX.search(t)]
        poligono, ultimo_vertice = 0, 0
        for p, t in sorted(pags.items()):
            if not any(abs(p - q) <= 3 for q in con_ctx): continue
            datum, dfuente = datum_de(t)
            zona = zona_de(t)
            seccion = None
            for linea in t.splitlines():
                if (s := RX_SECCION.search(linea)): seccion = s.group(0).strip().capitalize()
                m = RX_PAR.search(linea)
                if not m: continue
                x, y = num(m.group(1)), num(m.group(2))
                antes, despues = linea[:m.start()], linea[m.end():]
                base = {"contrato": ct, "pagina": p, "x": round(x, 2), "y": round(y, 2), "zona": zona, "datum": datum,
                        "datum_fuente": dfuente, "linea": re.sub(r"\s{2,}", " ", linea.strip())[:200]}
                if (v := RX_VERT.search(antes + " ")):
                    n = int(v.group(1))
                    if n <= ultimo_vertice: poligono += 1          # la numeración vuelve a empezar: otro polígono
                    ultimo_vertice = n
                    lon = -gms(*v.group(2, 3, 4)); lat = gms(*v.group(5, 6, 7))
                    vertices.append(base | {"poligono": poligono, "vertice": n, "lon_gms": round(lon, 6), "lat_gms": round(lat, 6),
                                            "datum": datum or "WGS84", "datum_fuente": dfuente or "supuesto"})
                    continue
                if not re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]{2}", antes) and len(re.findall(r"\d+(?:[.,]\d+)?", antes)) >= 3:
                    trayectorias.append(base); continue
                d = RX_DEC.search(despues)
                etiqueta = re.sub(r"^[\W\d_]*?(?=[A-Za-zÁÉÍÓÚÑáéíóúñ])", "", antes).strip(" |[]{}_—-:;")
                etiqueta = re.sub(r"\s*\|\s*", " ", etiqueta)
                anio = re.search(r"\b(18[6-9]\d|19\d\d|20[0-2]\d)\b", despues)
                prof = re.search(r"\b(18[6-9]\d|19\d\d|20[0-2]\d)\D{1,4}(\d{2,4}(?:[.,]\d+)?)\b", despues)
                tipo = re.search(r"(?i)\b(vertical|desviado|direccional|horizontal)\b", despues)
                puntos.append(base | {"seccion": seccion, "etiqueta": etiqueta[:80],
                                      "lon_texto": float(d.group(1)) if d else None, "lat_texto": float(d.group(2)) if d else None,
                                      "anio_perforacion": int(anio.group(1)) if anio else None,
                                      "profundidad_m": float(prof.group(2).replace(",", ".")) if prof else None,
                                      "tipo_pozo": tipo.group(1).capitalize() if tipo else None})

    # ── vértices: zona por longitud, posición UTM y diferencia con la geográfica ─────────────────────
    zona_contrato = {}
    for ct in {v["contrato"] for v in vertices}:
        zs = Counter(zona_lon(v["lon_gms"]) for v in vertices if v["contrato"] == ct and -118 < v["lon_gms"] < -86)
        if zs: zona_contrato[ct] = zs.most_common(1)[0][0]
    for v in vertices:
        z = v["zona"] or zona_contrato.get(v["contrato"])
        v["zona"] = z
        if z is None:   # longitud fuera de México: no es un vértice real (lo leído como grados es otra cosa)
            v["descartar"] = True; continue
        lon, lat = a_geo(v["x"], v["y"], z, v["datum"])
        v["lon_utm"], v["lat_utm"] = round(lon, 6), round(lat, 6)
        v["dif_m"] = round(GEOD.inv(lon, lat, v["lon_gms"], v["lat_gms"])[2], 1)
        # posición final: la geográfica (en minutos enteros: es la de la delimitación) si cuadra con la UTM
        m = RX_VERT.search(v["linea"] + " ")
        posible = m and all(int(m.group(i)) < 60 for i in (3, 6)) and all(float(m.group(i).replace(",", ".")) < 60 for i in (4, 7)) \
                  and -118 < v["lon_gms"] < -86 and 14 < v["lat_gms"] < 33
        if v["dif_m"] <= 100: v["validacion"] = "geo y UTM coinciden"
        elif posible: v["validacion"] = f"UTM con error de lectura ({v['dif_m']:,.0f} m); se usa la geográfica"
        else: v["validacion"] = "geográfica imposible (minutos o segundos ≥ 60); se usa la UTM"
        v["lon"], v["lat"] = (v["lon_gms"], v["lat_gms"]) if posible else (v["lon_utm"], v["lat_utm"])

    descartados = [v for v in vertices if v.get("descartar")]
    for v in descartados: print("vértice descartado:", v["contrato"], v["pagina"], v["linea"][:120])
    vertices = [v for v in vertices if not v.get("descartar")]
    areas = []
    grupos = defaultdict(list)
    for v in vertices: grupos[(v["contrato"], v["poligono"])].append(v)
    texto_sup = {}
    for ct, pags in por.items():
        sups = [float(m.group(1).replace(",", "")) for t in pags.values() for m in RX_SUP.finditer(t)]
        if sups: texto_sup[ct] = sups
    for (ct, pol), vs in sorted(grupos.items()):
        vs = sorted(vs, key=lambda v: v["vertice"])
        malos = sum(not v["validacion"].startswith("geo y UTM coinciden") for v in vs)
        if len(vs) < 3: continue
        poly = Polygon([(v["lon"], v["lat"]) for v in vs])
        km2 = abs(GEOD.geometry_area_perimeter(poly)[0]) / 1e6
        decl = min(texto_sup.get(ct, []), key=lambda s: abs(s - km2), default=None)
        ok_area = decl is not None and abs(km2 - decl) / decl <= 0.05
        areas.append({"contrato": ct, "poligono": pol, "vertices": len(vs), "vertices_con_discrepancia": malos,
                      "area_km2": round(km2, 2), "superficie_declarada_km2": decl, "valido": poly.is_valid,
                      "validacion": ("área cuadra con la declarada" if ok_area else
                                     "sin superficie declarada" if decl is None else "área distinta de la declarada")
                                    + ("" if poly.is_valid else "; polígono inválido"),
                      "wkt": poly.wkt, "_poly": poly})

    # ── puntos: zona, datum, conversión y validación ───────────────────────────────────────────────
    poligonos = defaultdict(list)
    for a in areas:
        if a["valido"]: poligonos[a["contrato"]].append(a["_poly"])
    datum_contrato = {}
    for ct in {p["contrato"] for p in puntos}:
        ds = Counter(p["datum"] for p in puntos if p["contrato"] == ct and p["datum"])
        if ds: datum_contrato[ct] = ds.most_common(1)[0][0]
    for p in puntos:
        if p["lon_texto"] is not None and -118 < p["lon_texto"] < -86 and 14 < (p["lat_texto"] or 0) < 33:
            p["zona"] = p["zona"] or zona_lon(p["lon_texto"])
        p["zona"] = p["zona"] or zona_contrato.get(p["contrato"]) or ZONA_MANUAL.get(p["contrato"], (None,))[0]
        p["zona_fuente"] = "manual: " + ZONA_MANUAL[p["contrato"]][1] if p["contrato"] in ZONA_MANUAL and p["contrato"] not in zona_contrato else None
        if not p["datum"]:
            p["datum"] = datum_contrato.get(p["contrato"], "WGS84")
            p["datum_fuente"] = "contrato" if p["contrato"] in datum_contrato else "supuesto"
        p["lon"] = p["lat"] = p["dentro_area"] = None; p["avisos"] = []
        if p["zona"] is None:
            p["avisos"].append("sin zona UTM"); continue
        lon, lat = a_geo(p["x"], p["y"], p["zona"], p["datum"])
        p["lon"], p["lat"] = round(lon, 6), round(lat, 6)
        if not (-118 < lon < -86 and 14 < lat < 33): p["avisos"].append("fuera de México")
        if p["lon_texto"] is not None:
            dif = GEOD.inv(lon, lat, p["lon_texto"], p["lat_texto"])[2] if abs(p["lon_texto"]) < 180 else 9e9
            if dif > 100: p["avisos"].append(f"UTM y lat/long del texto no coinciden ({dif / 1000:,.0f} km)")
        if poligonos.get(p["contrato"]) and all(not pg.buffer(0.02).contains(Point(lon, lat)) for pg in poligonos[p["contrato"]]):
            # corrección de OCR: solo si las lecturas alternativas que caen dentro del área coinciden en un punto
            dentro = []
            for x2 in variantes(p["x"], (0, 1), 6):
                for y2 in variantes(p["y"], (0, 1, 2), 7):
                    if (x2, y2) == (p["x"], p["y"]): continue
                    lo2, la2 = a_geo(x2, y2, p["zona"], p["datum"])
                    if any(pg.contains(Point(lo2, la2)) for pg in poligonos[p["contrato"]]): dentro.append((x2, y2, lo2, la2))
            if dentro and max(GEOD.inv(dentro[0][2], dentro[0][3], d[2], d[3])[2] for d in dentro) <= 100:
                x2, y2, lon, lat = dentro[0]
                p["avisos"].append(f"corregido (OCR): {p['x']:,.2f}, {p['y']:,.2f} → {x2:,.2f}, {y2:,.2f}")
                p["x_original"], p["y_original"], p["x"], p["y"] = p["x"], p["y"], round(x2, 2), round(y2, 2)
                p["lon"], p["lat"] = round(lon, 6), round(lat, 6)
        if poligonos.get(p["contrato"]):
            fuera = all(not pg.buffer(0.02).contains(Point(lon, lat)) for pg in poligonos[p["contrato"]])
            p["dentro_area"] = not fuera
            if fuera: p["avisos"].append("fuera del área del contrato")
        else: p["dentro_area"] = None
    for ct in {p["contrato"] for p in puntos}:
        ps = [p for p in puntos if p["contrato"] == ct and p["lon"] is not None]
        if len(ps) < 5: continue
        mlon, mlat = statistics.median(p["lon"] for p in ps), statistics.median(p["lat"] for p in ps)
        for p in ps:
            if GEOD.inv(p["lon"], p["lat"], mlon, mlat)[2] > 50_000 and "fuera de México" not in p["avisos"]:
                p["avisos"].append("a más de 50 km de los demás puntos del contrato")

    # liga con pozos de SENER: últimas 1-3 palabras de la etiqueta («Panuco Corona 125» → CORONA125)
    pozos = {k: (pid, n) for pid, n, k in duckdb.connect().execute(
        "select pozo_id, pozo, regexp_replace(strip_accents(upper(pozo)), '[^A-Z0-9]', '', 'g') from 'lago/dim/pozos.parquet'").fetchall()}
    for p in puntos:
        p["categoria"] = "pozo" if (p["seccion"] or p["anio_perforacion"] or p["tipo_pozo"]) else "punto"
        palabras = re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+|\d+[A-Za-z]?", p["etiqueta"])
        p["pozo_id"] = p["pozo_sener"] = None
        for k in (3, 2, 1):
            if len(palabras) >= k and (h := pozos.get(clave("".join(palabras[-k:])))):
                p["pozo_id"], p["pozo_sener"] = h; break
        av = p.pop("avisos")
        ok = "dentro del área del contrato" if p["dentro_area"] else "sin polígono para validar"
        p["validacion"] = "; ".join(av) if [a for a in av if not a.startswith("corregido")] else "; ".join([ok] + av)

    # ── salidas ────────────────────────────────────────────────────────────────────────────────────
    GEO.mkdir(parents=True, exist_ok=True)
    cv = ["contrato", "pagina", "poligono", "vertice", "lon_gms", "lat_gms", "x", "y", "zona", "datum", "datum_fuente",
          "lon_utm", "lat_utm", "dif_m", "lon", "lat", "validacion", "linea"]
    with open(T / "coordenadas_vertices.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cv, extrasaction="ignore"); w.writeheader(); w.writerows(vertices)
    ca = ["contrato", "poligono", "vertices", "vertices_con_discrepancia", "area_km2", "superficie_declarada_km2", "valido", "validacion", "wkt"]
    with open(T / "areas_contractuales.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ca, extrasaction="ignore"); w.writeheader(); w.writerows(areas)
    cp = ["contrato", "pagina", "categoria", "seccion", "etiqueta", "pozo_id", "pozo_sener", "x", "y", "x_original", "y_original", "zona", "zona_fuente", "datum", "datum_fuente",
          "lon", "lat", "lon_texto", "lat_texto", "anio_perforacion", "profundidad_m", "tipo_pozo", "dentro_area", "validacion", "linea"]
    with open(T / "coordenadas_puntos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cp, extrasaction="ignore"); w.writeheader(); w.writerows(puntos)

    con = duckdb.connect(); con.execute("install spatial; load spatial")
    con.execute(f"""copy (select * replace (pozo_id::BIGINT as pozo_id), case when lon is not null then ST_Point(lon, lat) end geom
                         from read_csv('{T}/coordenadas_puntos.csv', all_varchar = false, types = {{'contrato': 'VARCHAR', 'pozo_id': 'BIGINT'}})
                         order by contrato, pagina) to '{GEO}/puntos_contratos.parquet' (format parquet, compression zstd)""")
    con.execute(f"""copy (select * exclude (wkt), ST_GeomFromText(wkt) geom from read_csv('{T}/areas_contractuales.csv', types = {{'contrato': 'VARCHAR'}}))
                    to '{GEO}/areas_contractuales.parquet' (format parquet, compression zstd)""")
    fc = lambda feats: {"type": "FeatureCollection", "features": feats}
    (GEO / "puntos_contratos.geojson").write_text(json.dumps(fc([
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
         "properties": {k: p[k] for k in ("contrato", "pagina", "categoria", "seccion", "etiqueta", "pozo_sener", "datum", "anio_perforacion", "profundidad_m", "tipo_pozo", "validacion")}}
        for p in puntos if p["lon"] is not None]), ensure_ascii=False), encoding="utf-8")
    (GEO / "areas_contractuales.geojson").write_text(json.dumps(fc([
        {"type": "Feature", "geometry": mapping(a["_poly"]),
         "properties": {k: a[k] for k in ("contrato", "poligono", "vertices", "area_km2", "superficie_declarada_km2", "validacion")}}
        for a in areas]), ensure_ascii=False), encoding="utf-8")

    # ── resumen ────────────────────────────────────────────────────────────────────────────────────
    conv = [p for p in puntos if p["lon"] is not None]
    buenos = [p for p in conv if p["validacion"].startswith(("dentro del área del contrato", "sin polígono para validar"))]
    md = ["# Coordenadas extraídas de los contratos", "",
          "Generado con `scripts/extraer_coordenadas.py` desde `textos/`. Son coordenadas que Pemex dejó sin testar en las versiones públicas: "
          "muchos contratos omiten mapas y coordenadas por «Seguridad Nacional», así que esto **no es un inventario completo**.", "",
          "## Áreas contractuales (polígonos)", "",
          f"{len(areas)} polígonos de {len({a['contrato'] for a in areas})} contratos, con {len(vertices)} vértices. "
          "Cada vértice viene en geográficas y en UTM: se usa la geográfica si las dos coinciden a 100 m o menos.", "",
          "| Contrato | Polígono | Vértices | Con discrepancia | Área (km²) | Declarada (km²) | Validación |", "|---|---:|---:|---:|---:|---:|---|"]
    fmt = lambda x: "" if x is None else f"{x:,.1f}"
    md += [f"| {a['contrato']} | {a['poligono']} | {a['vertices']} | {a['vertices_con_discrepancia']} | {a['area_km2']:,.1f} | "
           f"{fmt(a['superficie_declarada_km2'])} | {a['validacion']} |" for a in areas]
    md += ["", "## Puntos", "",
           f"- **{len(puntos):,} puntos** en {len({p['contrato'] for p in puntos})} contratos; {sum(p['categoria'] == 'pozo' for p in puntos):,} son pozos.",
           f"- **Convertidos a latitud/longitud:** {len(conv):,}. **Sin aviso de validación:** {len(buenos):,}.",
           f"- **Ligados a un pozo de SENER** (producción 2026): {sum(p['pozo_id'] is not None for p in puntos):,}. "
           "La mayoría son pozos antiguos, taponados o cerrados, que ya no reportan producción.", "",
           f"- **Trayectorias direccionales:** {len(trayectorias):,} estaciones (profundidad, inclinación, azimut, X, Y) en "
           f"{len({t['contrato'] for t in trayectorias})} contratos. No son ubicaciones de pozo y no se incluyen; quedan para un análisis aparte.",
           *[f"- **Zona puesta a mano:** {ct}: zona {z}, {d}." for ct, (z, d) in ZONA_MANUAL.items()], "",
           "| Contrato | Puntos | Pozos | Datum | Zona | Dentro del área | Con aviso | Ligados a SENER |", "|---|---:|---:|---|---:|---:|---:|---:|"]
    for ct in sorted({p["contrato"] for p in puntos}, key=lambda c: -sum(p["contrato"] == c for p in puntos)):
        ps = [p for p in puntos if p["contrato"] == ct]
        md.append(f"| {ct} | {len(ps):,} | {sum(p['categoria'] == 'pozo' for p in ps):,} | "
                  f"{', '.join(sorted({p['datum'] + ('' if p['datum_fuente'] == 'texto' else ' (' + p['datum_fuente'] + ')') for p in ps}))} | "
                  f"{', '.join(str(z) for z in sorted({p['zona'] for p in ps if p['zona']})) or '—'} | {sum(bool(p['dentro_area']) for p in ps):,} | "
                  f"{sum(not p['validacion'].startswith(('dentro del área del contrato', 'sin polígono para validar')) for p in ps):,} | {sum(p['pozo_id'] is not None for p in ps):,} |")
    avisos = Counter(("corregido (OCR)" if a.startswith("corregido") else a) for p in puntos for a in p["validacion"].split("; ")
                     if a not in ("dentro del área del contrato", "sin polígono para validar"))
    md += ["", "### Avisos", "", "| Aviso | Puntos |", "|---|---:|"] + [f"| {k} | {v:,} |" for k, v in avisos.most_common()]
    md += ["", "## Límites", "",
           "- **Datum:** NAD27 y WGS84 difieren unos 200 m. Cuando la página no lo dice se toma el del contrato y, si tampoco, WGS84 (columna `datum_fuente`).",
           "- **OCR:** las tablas son escaneos; un dígito mal leído mueve el punto. Los avisos marcan lo que cae fuera del área o lejos del resto.",
           "- **Etiquetas:** combinan campo y pozo tal como vienen en la tabla; la liga con SENER busca las últimas palabras.", "",
           "## Archivos", "",
           "- `tablas/coordenadas_puntos.csv`, `tablas/coordenadas_vertices.csv`, `tablas/areas_contractuales.csv` (con WKT).",
           "- `lago/geo/puntos_contratos.parquet` y `lago/geo/areas_contractuales.parquet` (geometría con la extensión spatial de DuckDB).",
           "- `lago/geo/*.geojson` para el mapa de la app."]
    (T / "COORDENADAS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"trayectorias {len(trayectorias)} en {sorted({t['contrato'] for t in trayectorias})}")
    print(f"vértices {len(vertices)} · polígonos {len(areas)} · puntos {len(puntos)} · convertidos {len(conv)} · sin aviso {len(buenos)}")
    for a in areas: print(f"  área {a['contrato']}/{a['poligono']}: {a['vertices']} v, {a['area_km2']:,.1f} km² vs {a['superficie_declarada_km2']} → {a['validacion']}")
    for k, v in avisos.most_common(): print(f"  aviso: {k}: {v}")

if __name__ == "__main__":
    main()
