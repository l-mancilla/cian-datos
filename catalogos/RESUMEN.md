# Catálogos de SENER (datos.gob.mx)

Archivos de `catalogos/sener/`, bajados **a mano desde el navegador el 01/12/2026**: desde GitHub Actions, `repodatos.atdt.gob.mx` responde 403 a todas las descargas (la API CKAN de datos.gob.mx sí responde, pero los archivos no).

| Archivo | Filas | Conjunto de datos | Lo usa |
|---|---:|---|---|
| `titulos_asignacion_desarrollo_propio_oct26.csv` | 906 | [Títulos de Asignación para Desarrollo Propio](https://www.datos.gob.mx/dataset/titulos_asignacion_desarrollo_propio_exploracion_extraccion_hidrocarburos) (oct. 2026) | `extraer_entidades.py` |
| `dgmpb_produccion_nacional_sep.csv` | 6,246 | [Producción de Hidrocarburos (2026)](https://www.datos.gob.mx/dataset/produccion_hidrocarburos_2026) (sep. 2026, por pozo) | `extraer_entidades.py` |
| `3_DGRH_reservas_campo.csv` | 2,127 | [Reservas de Hidrocarburos al 1 de enero (2024)](https://www.datos.gob.mx/dataset/reservas_hidrocarburos_1_enero_cada_anio_2024) | `extraer_entidades.py` |
| `1_DGRH_reservas_modalidad.csv` | 12 | Reservas (2024), por modalidad | — |
| `2_DGRH_reservas_categoria.csv` | 3 | Reservas (2024), por categoría | — |
| `5_DGRH_reservas_produccion.csv` | 3 | Reservas (2024), relación reservas/producción | — |
| `dgace_pozos_terminados_oct.csv` | 4 | [Coordenadas de pozos terminados (2026)](https://www.datos.gob.mx/dataset/coordenadas_pozos_terminados_2026) (oct. 2026) | — |
| `dgmpb_comercializacion_sep.csv` | 23 | [Contratos para la Exploración y Extracción (2026)](https://www.datos.gob.mx/dataset/contratos_para_exploracion_extraccion_hidrocarburos_2026): comercialización, sep. 2026 | — |

## Actualizar

1. Bajar el CSV nuevo desde la página del conjunto de datos a `catalogos/sener/`, con su nombre original.
2. Borrar el del mes anterior: `extraer_entidades.py` busca por patrón (`dgmpb_produccion_nacional_*.csv`, `3_DGRH_reservas_campo*.csv`, `titulos_asignacion_desarrollo_propio*.csv`) y se detiene si hay más de uno.
3. Actualizar esta tabla.

`scripts/catalogos_sener.py` (workflow manual «Catálogos de SENER») intenta la descarga automática y deja la bitácora en `catalogos/DESCARGA.md`; si falla, no borra ni reemplaza nada.
