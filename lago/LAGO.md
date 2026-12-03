# Lago de datos (Parquet)

Generado con `scripts/construir_lago.py` desde `tablas/` y `catalogos/sener/`. No se edita a mano: se reconstruye.

## Convenciones

- **Formato:** Parquet con compresión zstd, esquema explícito, ordenado por la entidad principal (`pozo_id`, `campo_id`…) para que DuckDB lea solo los grupos de filas que necesita.
- **Identidad:** `pozo_id`, `campo_id`, `titulo_id` y `proyecto_id` son BIGINT derivados del nombre normalizado (md5 de `tipo:CLAVE`, 60 bits). Son estables entre reconstrucciones y entre tablas: sirven para cruzar sin comparar nombres. La clave normalizada quita acentos y todo lo que no sea letra o número.
- **Título:** la asignación (`A-0046`, `AE-0150`) o, si no tiene ese formato, la denominación completa (contratos y migraciones).
- **Agregados:** `produccion/campos` y `produccion/titulos` se calculan al construir, para que una consulta de campo o título no recorra los pozos.
- **Versiones:** cada commit es una versión; `_manifiesto.json` guarda filas, bytes, sha256 y esquema de cada tabla.

## Tablas

| Tabla | Filas | KB | Contenido |
|---|---:|---:|---|
| `produccion/pozos.parquet` | 64,606 | 1,218 | Producción mensual por pozo y título (SENER). Un pozo puede reportar bajo dos títulos en el mismo mes. |
| `produccion/campos.parquet` | 3,528 | 76 | Agregado mensual por campo, calculado de produccion/pozos. |
| `produccion/titulos.parquet` | 2,718 | 61 | Agregado mensual por título (asignación o contrato). |
| `reservas/campos.parquet` | 2,127 | 40 | Reservas por campo y categoría (SENER, evaluación al 1 de enero de 2024). |
| `inversion/cuenta_publica.parquet` | 491 | 25 | Inversión por proyecto y año de Cuenta Pública (pesos corrientes). |
| `inversion/pef.parquet` | 274 | 28 | Proyectos del PEF: descripción y flujo estimado por año. |
| `inversion/proyecto_campo.parquet` | 238 | 13 | Liga proyecto → título → campo, con método y evidencia. |
| `inversion/pozo_estimada.parquet` | 4,641 | 162 | ESTIMACIÓN: pagado 2025 por proyecto repartido entre sus pozos según producción (ver tablas/INVERSION_POZO.md). |
| `contratos/contratos.parquet` | 1,931 | 32 | Contratos vigentes de Pemex con liga al PDF público (sin RFC ni montos). |
| `contratos/entidades.parquet` | 3,384 | 43 | Entidades (pozos, plataformas, campos…) mencionadas en los contratos. |
| `contratos/contrato_entidad.parquet` | 5,851 | 196 | Menciones de cada entidad en cada contrato. |
| `contratos/partidas.parquet` | 189,320 | 3,524 | Partidas de precios unitarios extraídas de los anexos. |
| `dim/campos.parquet` | 717 | 18 | Campos: id, nombre más frecuente y en qué fuentes aparecen. |
| `dim/pozos.parquet` | 7,773 | 139 | Pozos con producción reportada: campo, títulos y meses con dato. |
| `dim/titulos.parquet` | 447 | 19 | Títulos (asignaciones y contratos) con producción o en el catálogo de asignaciones de SENER. |
| `dim/proyectos.parquet` | 179 | 5 | Proyectos de inversión (clave de cartera de Hacienda). |

## Geografía (de los contratos)

Generada con `scripts/extraer_coordenadas.py` (ver `tablas/COORDENADAS.md`). Geometría en WGS84 (EPSG:4326).

| Archivo | Filas | KB |
|---|---:|---:|
| `geo/areas_contractuales.geojson` | 10 | 4 |
| `geo/areas_contractuales.parquet` | 10 | 2 |
| `geo/puntos_contratos.geojson` | 4,775 | 1,823 |
| `geo/puntos_contratos.parquet` | 4,824 | 244 |

## Textos de contratos

Generados con `scripts/construir_lago_textos.py`. 1,927 contratos, 533,665 páginas (55,448 con OCR, 2 pendientes).

- **Páginas:** 19 partes `paginas-NNN.parquet` (215 MB) en el [release `lago-textos`](https://github.com/l-mancilla/cian-datos/releases/tag/lago-textos), no en git. Cada parte tiene contratos completos en orden de número.
- **Índice:** `lago/textos/contratos.parquet` dice en qué parte está cada contrato; `lago/textos/_manifiesto.json` guarda el rango de contratos, filas y sha256 de cada parte.
- **Consulta de un contrato:** buscar su `archivo` en el índice y leer solo esa parte.
- **Búsqueda de texto:** recorrer todas las partes (`paginas-*.parquet`) tarda unos 2 s en local.

## Consulta

```sql
-- DuckDB, local o directo desde GitHub (lee por rangos HTTP, sin bajar el archivo completo)
select fecha, petroleo_bls from 'https://raw.githubusercontent.com/l-mancilla/cian-datos/main/lago/produccion/campos.parquet'
where campo_id = (select campo_id from 'https://raw.githubusercontent.com/l-mancilla/cian-datos/main/lago/dim/campos.parquet' where campo = 'TENTOK');
```
