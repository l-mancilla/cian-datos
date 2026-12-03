"""Construye el lago de datos en Parquet (lago/) a partir de las tablas y catálogos públicos del repo.

Sigue el patrón de Verum (ADR 0005): Parquet zstd con esquema explícito, ordenado por la entidad para que
DuckDB salte grupos de filas, más agregados por campo para que una consulta de campo responda al momento.

Identidad: cada entidad (pozo, campo, título, proyecto) tiene un id BIGINT derivado del nombre normalizado
(md5 de "tipo:CLAVE", 60 bits). No depende de un registro ni del orden de carga: el mismo pozo tiene el mismo
id en cualquier reconstrucción. CLAVE = mayúsculas, sin acentos, solo A-Z y 0-9 ("Yaxché" → "YAXCHE").
El título es la asignación (A-0046, AE-0150, AR-0012) o, si no tiene ese formato, la denominación completa.

Uso: python scripts/construir_lago.py      (requiere duckdb)
Salida: lago/<dominio>/<tabla>.parquet, lago/_manifiesto.json y lago/LAGO.md.
Lectura, p. ej.: duckdb -c "from 'lago/produccion/pozos.parquet' where pozo_id = (from 'lago/dim/pozos.parquet' select pozo_id where pozo = 'TENTOK-2')"
"""
import hashlib, json, sys
from datetime import date
from pathlib import Path
import duckdb

LAGO = Path("lago"); T = "tablas"; C = "catalogos/sener"
ESQUEMA_VERSION = 1

MACROS = r"""
create macro clave(s) as regexp_replace(strip_accents(upper(coalesce(s, ''))), '[^A-Z0-9]', '', 'g');
create macro eid(tipo, s) as ('0x' || substr(md5(tipo || ':' || s), 1, 15))::BIGINT;
create macro clave_titulo(den) as coalesce(nullif(regexp_extract(den, '^\s*(A[ER]?-\d{4})', 1), ''), clave(den));
create macro num(s) as try_cast(replace(nullif(trim(s), ''), ',', '') as DOUBLE);
"""

def csv(ruta, **kw):
    opts = ", ".join(f"{k}={v}" for k, v in {"header": "true", "all_varchar": "true", **kw}.items())
    return f"read_csv('{ruta}', {opts})"

TABLAS = {
    # ── producción ────────────────────────────────────────────────────────────────
    "produccion/pozos": (f"""
        select eid('pozo', clave(nombre_pozo)) pozo_id, eid('campo', clave(nombre_campo)) campo_id,
               eid('titulo', clave_titulo(denominacion)) titulo_id,
               nombre_pozo pozo, nombre_campo campo, denominacion, tipo_contractual,
               cast(fecha || '-01' as DATE) fecha,
               num(produccion_petroleo_bls) petroleo_bls, num(produccion_condensado_bls) condensado_bls,
               num(produccion_agua_bls) agua_bls, num(gas_asociado_mmpc) gas_asociado_mmpc,
               num(gas_no_asociado_mmpc) gas_no_asociado_mmpc
        from {csv(f'{T}/produccion_pozo_mensual.csv.gz')}
        order by pozo_id, fecha, denominacion""",
        "Producción mensual por pozo y título (SENER). Un pozo puede reportar bajo dos títulos en el mismo mes."),
    "produccion/campos": ("""
        select campo_id, any_value(campo) campo, fecha, count(distinct pozo_id) pozos,
               sum(petroleo_bls) petroleo_bls, sum(condensado_bls) condensado_bls, sum(agua_bls) agua_bls,
               sum(gas_asociado_mmpc) gas_asociado_mmpc, sum(gas_no_asociado_mmpc) gas_no_asociado_mmpc
        from 'lago/produccion/pozos.parquet' group by campo_id, fecha order by campo_id, fecha""",
        "Agregado mensual por campo, calculado de produccion/pozos."),
    "produccion/titulos": ("""
        select titulo_id, any_value(clave_titulo(denominacion)) titulo, fecha, count(distinct pozo_id) pozos,
               sum(petroleo_bls) petroleo_bls, sum(condensado_bls) condensado_bls, sum(agua_bls) agua_bls,
               sum(gas_asociado_mmpc) gas_asociado_mmpc, sum(gas_no_asociado_mmpc) gas_no_asociado_mmpc
        from 'lago/produccion/pozos.parquet' group by titulo_id, fecha order by titulo_id, fecha""",
        "Agregado mensual por título (asignación o contrato)."),
    # ── reservas ──────────────────────────────────────────────────────────────────
    "reservas/campos": (f"""
        select eid('campo', clave(nombre_campo)) campo_id, nombre_campo campo, operador, categoria_reserva categoria,
               num(reserva_aceite_mmb) aceite_mmb, num(reserva_gas_natural_mmmpc) gas_mmmpc,
               num(reserva_condensado_mmb) condensado_mmb, num(reserva_petroleo_crudo_equivalente_mmbpce) pce_mmbpce
        from {csv(f'{C}/3_DGRH_reservas_campo.csv')} order by campo_id, categoria""",
        "Reservas por campo y categoría (SENER, evaluación al 1 de enero de 2024)."),
    # ── inversión ─────────────────────────────────────────────────────────────────
    "inversion/cuenta_publica": (f"""
        select eid('proyecto', clave) proyecto_id, cast(anio as INTEGER) anio, clave, tipo, nombre, entidad, inicio, fin,
               num(inversion_total) inversion_total, num(aprobado) aprobado, num(modificado) modificado, num(pagado) pagado,
               num(avance_financiero_pagado_aprobado) avance_fin_pag_apr, num(avance_financiero_pagado_modificado) avance_fin_pag_mod,
               num(avance_fisico_programado) avance_fisico_programado, num(avance_fisico_real) avance_fisico_real,
               num(avance_fisico_acumulado) avance_fisico_acumulado, programa_presupuestario
        from {csv(f'{T}/inversion_cp.csv')} order by proyecto_id, anio""",
        "Inversión por proyecto y año de Cuenta Pública (pesos corrientes)."),
    "inversion/pef": (f"""
        select eid('proyecto', clave) proyecto_id, cast(anio_pef as INTEGER) anio_pef, seccion, clave, nombre, descripcion,
               entidad_federativa, tipo, num(costo_total) costo_total, num(anios_anteriores) anios_anteriores,
               num(flujo_anio) flujo_anio, num(flujo_anio_mas_1) flujo_anio_mas_1, num(flujo_anio_mas_2) flujo_anio_mas_2,
               num(flujo_anio_mas_3_y_despues) flujo_anio_mas_3_y_despues, num(monto_asignado) monto_asignado,
               num(recursos_fiscales) recursos_fiscales, num(recursos_propios) recursos_propios
        from {csv(f'{T}/inversion_pef.csv')} order by proyecto_id, anio_pef""",
        "Proyectos del PEF: descripción y flujo estimado por año."),
    "inversion/proyecto_campo": (f"""
        select eid('proyecto', clave) proyecto_id, nullif(eid('campo', clave(campo)), eid('campo', '')) campo_id,
               case when asignacion <> '' then eid('titulo', clave_titulo(asignacion)) end titulo_id,
               clave, proyecto, asignacion, campo, metodo, evidencia
        from {csv(f'{T}/proyecto_campo.csv')} order by proyecto_id, campo_id""",
        "Liga proyecto → título → campo, con método y evidencia."),
    "inversion/pozo_estimada": (f"""
        select eid('pozo', clave(nombre_pozo)) pozo_id, eid('campo', clave(nombre_campo)) campo_id,
               eid('titulo', clave_titulo(denominacion)) titulo_id, eid('proyecto', clave_proyecto) proyecto_id,
               2025 anio_inversion, nombre_pozo pozo, nombre_campo campo, denominacion, clave_proyecto, proyecto,
               num(pagado_proyecto) pagado_proyecto, metodo_liga, num(produccion_bpce) produccion_bpce,
               num(participacion) participacion, num(inversion_estimada) inversion_estimada
        from {csv(f'{T}/inversion_pozo_estimada.csv')} order by pozo_id, proyecto_id""",
        "ESTIMACIÓN: pagado 2025 por proyecto repartido entre sus pozos según producción (ver tablas/INVERSION_POZO.md)."),
    # ── contratos ─────────────────────────────────────────────────────────────────
    "contratos/contratos": (f"""
        select id, numeroContrato contrato, tipoAbastecimiento tipo_abastecimiento, eps, num(mb) mb_pdf, hipervContrato url_pdf
        from {csv('lotes/vigentes.csv')} order by contrato""",
        "Contratos vigentes de Pemex con liga al PDF público (sin RFC ni montos)."),
    "contratos/entidades": (f"""
        select entidad_id, tipo, nombre, case when campo <> '' then eid('campo', clave(campo)) end campo_id, campo,
               asignacion_o_contrato, clase, estado, num(utm_x) utm_x, num(utm_y) utm_y, fuente_coordenadas, validacion
        from {csv(f'{T}/entidades.csv')} order by entidad_id""",
        "Entidades (pozos, plataformas, campos…) mencionadas en los contratos."),
    "contratos/contrato_entidad": (f"""
        select contrato, entidad_id, tipo, cast(menciones as INTEGER) menciones, paginas, contexto
        from {csv(f'{T}/contrato_entidad.csv')} order by contrato, entidad_id""",
        "Menciones de cada entidad en cada contrato."),
    "contratos/partidas": (f"""
        select contrato, cast(pagina as INTEGER) pagina, metodo, clave, concepto, unidad, num(cantidad) cantidad,
               num(precio_unitario) precio_unitario, num(importe) importe
        from {csv(f'{T}/partidas.csv.gz')} order by contrato, pagina""",
        "Partidas de precios unitarios extraídas de los anexos."),
    # ── dimensiones (al final: se arman de lo anterior) ───────────────────────────
    "dim/campos": ("""
        with n as (
            select campo_id, campo, 'produccion' fuente from 'lago/produccion/pozos.parquet'
            union all select campo_id, campo, 'reservas' from 'lago/reservas/campos.parquet'
            union all select campo_id, campo, 'inversion' from 'lago/inversion/proyecto_campo.parquet' where campo_id is not null)
        select campo_id, first(campo order by (fuente = 'produccion') desc, campo) campo, list(distinct campo order by campo) nombres_fuente,
               bool_or(fuente = 'produccion') en_produccion, bool_or(fuente = 'reservas') en_reservas,
               bool_or(fuente = 'inversion') en_inversion
        from n group by campo_id order by campo_id""",
        "Campos: id, nombre más frecuente y en qué fuentes aparecen."),
    "dim/pozos": ("""
        select pozo_id, any_value(pozo) pozo, first(campo_id order by fecha desc, campo) campo_id, first(campo order by fecha desc, campo) campo,
               list(distinct denominacion order by denominacion) titulos, min(fecha) primer_mes, max(fecha) ultimo_mes,
               count(distinct fecha) meses_con_dato
        from 'lago/produccion/pozos.parquet' group by pozo_id order by pozo_id""",
        "Pozos con producción reportada: campo, títulos y meses con dato."),
    "dim/titulos": (f"""
        with p as (select titulo_id, clave_titulo(denominacion) titulo, first(denominacion order by fecha desc, denominacion) denominacion,
                          first(tipo_contractual order by fecha desc, tipo_contractual) tipo_contractual
                   from 'lago/produccion/pozos.parquet' group by all),
             -- el catálogo trae una fila por asignación, estado y municipio: se junta en una por asignación
             a0 as (select eid('titulo', clave_titulo(ultimo_nombre_asignacion)) titulo_id,
                          clave_titulo(ultimo_nombre_asignacion) titulo, ultimo_nombre_asignacion,
                          min(tipo) tipo, min(actividad_derecho) actividad_derecho, min(clase) clase,
                          string_agg(distinct estado, ' | ' order by estado) estado,
                          list(distinct municipios order by municipios) filter (municipios <> 'No aplica') municipios,
                          min(fecha_otorgamiento) fecha_otorgamiento, min(vigencia) vigencia, min(vencimiento_vigencia) vencimiento_vigencia
                   from {csv(f'{C}/titulos_asignacion_desarrollo_propio_oct26.csv')} group by all),
             -- una misma clave con dos asignaciones distintas (p. ej. AE-0187: Campo Lacamango y LLAVE 4) es un error
             -- de la fuente: no se juntan; cada una toma un id de su nombre completo y queda el aviso
             a as (select * exclude (n) replace (
                          case when n > 1 then eid('titulo', clave(ultimo_nombre_asignacion)) else titulo_id end as titulo_id),
                          case when n > 1 then 'clave repetida en el catálogo de SENER: no se liga con producción por clave' end aviso
                   from (select *, count(*) over (partition by titulo_id) n from a0))
        select coalesce(p.titulo_id, a.titulo_id) titulo_id, coalesce(p.titulo, a.titulo) titulo,
               coalesce(a.ultimo_nombre_asignacion, p.denominacion) nombre, p.tipo_contractual, a.tipo tipo_asignacion,
               a.actividad_derecho, a.clase, a.estado, a.municipios, a.fecha_otorgamiento, a.vigencia, a.vencimiento_vigencia,
               p.titulo_id is not null con_produccion, a.aviso
        from p full join a using (titulo_id) order by titulo_id""",
        "Títulos (asignaciones y contratos) con producción o en el catálogo de asignaciones de SENER."),
    "dim/proyectos": ("""
        select proyecto_id, any_value(clave) clave, arg_max(nombre, anio) nombre, list(distinct anio order by anio) anios_cuenta_publica
        from 'lago/inversion/cuenta_publica.parquet' group by proyecto_id order by proyecto_id""",
        "Proyectos de inversión (clave de cartera de Hacienda)."),
}

def main():
    con = duckdb.connect()
    con.execute(MACROS)
    man = {"esquema_version": ESQUEMA_VERSION, "generado": date.today().isoformat(), "tablas": {}}
    for nombre, (sql, desc) in TABLAS.items():
        ruta = LAGO / f"{nombre}.parquet"; ruta.parent.mkdir(parents=True, exist_ok=True)
        con.execute(f"copy ({sql}) to '{ruta}' (format parquet, compression zstd, row_group_size 100000)")
        filas = con.execute(f"select count(*) from '{ruta}'").fetchone()[0]
        esquema = [(c, str(t)) for c, t, *_ in con.execute(f"describe from '{ruta}'").fetchall()]
        man["tablas"][nombre] = {"archivo": str(ruta), "filas": filas, "bytes": ruta.stat().st_size,
                                 "sha256": hashlib.sha256(ruta.read_bytes()).hexdigest(), "descripcion": desc,
                                 "columnas": dict(esquema)}
        print(f"{nombre:28} {filas:>8,} filas · {ruta.stat().st_size / 1024:>7,.0f} KB")

    # comprobaciones: ids sin colisión y totales que cuadran con las fuentes
    errores = []
    for tabla, col, nom in [("dim/pozos", "pozo_id", "pozo"), ("dim/campos", "campo_id", "campo"),
                            ("dim/titulos", "titulo_id", "titulo"), ("dim/proyectos", "proyecto_id", "clave")]:
        n = con.execute(f"select count(*) - count(distinct {col}) from 'lago/{tabla}.parquet'").fetchone()[0]
        if n: errores.append(f"{tabla}: {n} ids repetidos")
    a, b = con.execute("""select (select sum(petroleo_bls) from 'lago/produccion/pozos.parquet'),
                             (select sum(petroleo_bls) from 'lago/produccion/campos.parquet')""").fetchone()
    if abs(a - b) > 1: errores.append(f"petróleo por pozo {a:,.0f} ≠ por campo {b:,.0f}")
    sin = con.execute("select count(*) from 'lago/inversion/pozo_estimada.parquet' e anti join 'lago/dim/pozos.parquet' using (pozo_id)").fetchone()[0]
    if sin: errores.append(f"{sin} filas de inversión estimada con pozo que no está en dim/pozos")
    if errores: sys.exit("Errores:\n- " + "\n- ".join(errores))

    (LAGO / "_manifiesto.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = ["# Lago de datos (Parquet)", "",
          "Generado con `scripts/construir_lago.py` desde `tablas/` y `catalogos/sener/`. No se edita a mano: se reconstruye.", "",
          "## Convenciones", "",
          "- **Formato:** Parquet con compresión zstd, esquema explícito, ordenado por la entidad principal (`pozo_id`, `campo_id`…) para que DuckDB lea solo los grupos de filas que necesita.",
          "- **Identidad:** `pozo_id`, `campo_id`, `titulo_id` y `proyecto_id` son BIGINT derivados del nombre normalizado (md5 de `tipo:CLAVE`, 60 bits). Son estables entre reconstrucciones y entre tablas: sirven para cruzar sin comparar nombres. La clave normalizada quita acentos y todo lo que no sea letra o número.",
          "- **Título:** la asignación (`A-0046`, `AE-0150`) o, si no tiene ese formato, la denominación completa (contratos y migraciones).",
          "- **Agregados:** `produccion/campos` y `produccion/titulos` se calculan al construir, para que una consulta de campo o título no recorra los pozos.",
          "- **Versiones:** cada commit es una versión; `_manifiesto.json` guarda filas, bytes, sha256 y esquema de cada tabla.", "",
          "## Tablas", "", "| Tabla | Filas | KB | Contenido |", "|---|---:|---:|---|"]
    md += [f"| `{k}.parquet` | {v['filas']:,} | {v['bytes'] / 1024:,.0f} | {v['descripcion']} |" for k, v in man["tablas"].items()]
    if (LAGO / "geo").exists():
        md += ["", "## Geografía (de los contratos)", "",
               "Generada con `scripts/extraer_coordenadas.py` (ver `tablas/COORDENADAS.md`). Geometría en WGS84 (EPSG:4326).", "",
               "| Archivo | Filas | KB |", "|---|---:|---:|"]
        for f in sorted((LAGO / "geo").glob("*")):
            filas = con.execute(f"select count(*) from '{f}'").fetchone()[0] if f.suffix == ".parquet" else \
                    len(json.loads(f.read_text(encoding="utf-8"))["features"])
            md.append(f"| `geo/{f.name}` | {filas:,} | {f.stat().st_size / 1024:,.0f} |")
    mt = LAGO / "textos" / "_manifiesto.json"
    if mt.exists():
        t = json.loads(mt.read_text(encoding="utf-8"))
        md += ["", "## Textos de contratos", "",
               f"Generados con `scripts/construir_lago_textos.py`. {t['totales']['contratos']:,} contratos, {t['totales']['paginas']:,} páginas "
               f"({t['totales']['paginas_ocr']:,} con OCR, {t['totales']['paginas_pendientes']:,} pendientes).", "",
               f"- **Páginas:** {len(t['partes'])} partes `paginas-NNN.parquet` ({sum(x['bytes'] for x in t['partes']) / 1e6:,.0f} MB) en el "
               f"[release `lago-textos`]({t['release']}), no en git. Cada parte tiene contratos completos en orden de número.",
               "- **Índice:** `lago/textos/contratos.parquet` dice en qué parte está cada contrato; `lago/textos/_manifiesto.json` guarda el rango de contratos, filas y sha256 de cada parte.",
               "- **Consulta de un contrato:** buscar su `archivo` en el índice y leer solo esa parte.",
               "- **Búsqueda de texto:** recorrer todas las partes (`paginas-*.parquet`) tarda unos 2 s en local."]
    md += ["", "## Consulta", "", "```sql",
           "-- DuckDB, local o directo desde GitHub (lee por rangos HTTP, sin bajar el archivo completo)",
           "select fecha, petroleo_bls from 'https://raw.githubusercontent.com/l-mancilla/cian-datos/main/lago/produccion/campos.parquet'",
           "where campo_id = (select campo_id from 'https://raw.githubusercontent.com/l-mancilla/cian-datos/main/lago/dim/campos.parquet' where campo = 'TENTOK');",
           "```"]
    (LAGO / "LAGO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
