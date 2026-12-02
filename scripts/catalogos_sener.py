"""Descarga catálogos públicos de SENER desde datos.gob.mx y genera un resumen.

Prueba primero la API CKAN de datos.gob.mx; si no responde, busca ligas a archivos
(.csv, .xlsx, .zip) en la página HTML de cada conjunto de datos.
Salida: catalogos/sener/<archivo> con el nombre original de la URL (comprimido .gz si es grande),
la misma carpeta y nombres que usa scripts/extraer_entidades.py, y la bitácora del intento en
catalogos/DESCARGA.md. Un archivo solo se escribe si se bajó bien; catalogos/RESUMEN.md no se toca.

Ojo: desde GitHub Actions el servidor de archivos (repodatos.atdt.gob.mx) responde 403. Si pasa,
bajar los CSV desde el navegador a catalogos/sener/ y actualizar catalogos/RESUMEN.md a mano.
"""
import csv, gzip, io, json, re, shutil, sys, urllib.parse, urllib.request, zipfile
from pathlib import Path

BASE = "https://www.datos.gob.mx"
UA = {"User-Agent": "Mozilla/5.0 CIAN-catalogos"}
CONOCIDOS = {
    "asignaciones": "titulos_asignacion_desarrollo_propio_exploracion_extraccion_hidrocarburos",
    "reservas": "reservas_hidrocarburos_1_enero_cada_anio_2024",
    "contratos_ee": "contratos_para_exploracion_extraccion_hidrocarburos_2026",
}
BUSQUEDAS = {
    "produccion_pozo": "produccion hidrocarburos pozo 2026",
    "coordenadas_pozos": "coordenadas pozos terminados 2026",
}
OUT = Path("catalogos/sener"); OUT.mkdir(parents=True, exist_ok=True)
BITACORA = Path("catalogos/DESCARGA.md")
LOG = []

def get(url, binario=False, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if binario else data.decode("utf-8", "replace")

def api(accion, **params):
    url = f"{BASE}/api/3/action/{accion}?" + urllib.parse.urlencode(params)
    j = json.loads(get(url))
    if not j.get("success"): raise RuntimeError(j)
    return j["result"]

def recursos_de(slug):
    """Lista de (nombre, url) de archivos del conjunto."""
    try:
        res = api("package_show", id=slug)
        LOG.append(f"- `{slug}`: API CKAN ok ({res.get('title')})")
        return res.get("title", slug), [(r.get("name") or r["url"].split("/")[-1], r["url"]) for r in res.get("resources", [])]
    except Exception as e:
        LOG.append(f"- `{slug}`: API CKAN falló ({type(e).__name__}: {str(e)[:120]}); probando HTML")
    html = get(f"{BASE}/dataset/{slug}")
    titulo = (re.search(r"<title>(.*?)</title>", html, re.S) or [None, slug])[1].strip()
    ligas = sorted(set(re.findall(r'href="([^"]+\.(?:csv|xlsx|xls|zip|json)(?:\?[^"]*)?)"', html, re.I)))
    return titulo, [(l.split("/")[-1].split("?")[0], urllib.parse.urljoin(BASE, l)) for l in ligas]

def buscar(q):
    try:
        res = api("package_search", q=q, rows=5)
        cands = [(p["name"], p.get("title", "")) for p in res.get("results", [])]
        LOG.append(f"- búsqueda «{q}»: {cands}")
        return cands[0][0] if cands else None
    except Exception as e:
        LOG.append(f"- búsqueda «{q}»: falló ({type(e).__name__}: {str(e)[:120]})")
        return None

def resumen_tabla(nombre, data):
    """Columnas, filas y ejemplo de un CSV (o del primer CSV dentro de un ZIP)."""
    if nombre.lower().endswith(".zip"):
        z = zipfile.ZipFile(io.BytesIO(data))
        dentro = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if not dentro: return f"ZIP con: {z.namelist()[:10]}"
        nombre, data = dentro[0], z.read(dentro[0])
    if not nombre.lower().endswith(".csv"): return "(no es CSV; revisar a mano)"
    for enc in ("utf-8-sig", "latin-1"):
        try: texto = data.decode(enc); break
        except UnicodeDecodeError: continue
    dialecto = csv.Sniffer().sniff(texto[:5000], delimiters=",;|\t") if texto else csv.excel
    filas = list(csv.reader(io.StringIO(texto), dialecto))
    if not filas: return "(vacío)"
    cab, cuerpo = filas[0], filas[1:]
    ej = "\n".join("| " + " | ".join(c[:40] for c in f) + " |" for f in cuerpo[:3])
    return (f"**{len(cuerpo):,} filas · {len(cab)} columnas** ({nombre})\n\n"
            f"Columnas: `{'`, `'.join(cab)}`\n\n| " + " | ".join(cab) + " |\n|" + "---|" * len(cab) + "\n" + ej)

def guardar(carpeta, nombre, data):
    carpeta.mkdir(parents=True, exist_ok=True)
    if len(data) > 20 * 2**20:  # >20 MB: se guarda comprimido
        with gzip.open(carpeta / (nombre + ".gz"), "wb") as f: f.write(data)
        return nombre + ".gz"
    (carpeta / nombre).write_bytes(data); return nombre

def main():
    objetivos = dict(CONOCIDOS)
    for clave, q in BUSQUEDAS.items():
        slug = buscar(q)
        if slug: objetivos[clave] = slug
    secciones = []
    for clave, slug in objetivos.items():
        try:
            titulo, recursos = recursos_de(slug)
        except Exception as e:
            secciones.append(f"## {clave}\n\n`{slug}`: no se pudo leer ({type(e).__name__}: {e})"); continue
        partes = [f"## {clave}: {titulo}\n\nConjunto: {BASE}/dataset/{slug} · {len(recursos)} archivo(s)"]
        for nombre, url in recursos[:6]:
            try:
                data = get(url, binario=True, timeout=600)
                archivo = re.sub(r"[^\w.\-]", "_", urllib.parse.unquote(urllib.parse.urlsplit(url).path.split("/")[-1]) or nombre)
                guardado = guardar(OUT, archivo, data)
                partes.append(f"### {nombre}\n\n{len(data)/2**20:.1f} MB → `{OUT}/{guardado}`\n\n{resumen_tabla(archivo, data)}")
            except Exception as e:
                partes.append(f"### {nombre}\n\nError al bajar {url}: {type(e).__name__}: {str(e)[:200]}")
        secciones.append("\n\n".join(partes))
    BITACORA.write_text("# Último intento de descarga de catálogos de SENER\n\n## Bitácora\n" + "\n".join(LOG)
                        + "\n\n" + "\n\n".join(secciones) + "\n", encoding="utf-8")
    print(BITACORA.read_text(encoding="utf-8")[:20000])

if __name__ == "__main__":
    main()
