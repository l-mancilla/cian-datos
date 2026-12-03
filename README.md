# cian-datos

Procesamiento de información **pública** de Pemex para la bóveda CIAN (el análisis y las notas viven en un repo privado aparte).

- `lotes/`: listas de contratos a procesar (salen de las fichas del Portal Público de Contratos).
- `scripts/extraer_texto.py`: baja cada PDF, extrae el texto por página (capa de texto o OCR en español) y borra el PDF.
- `textos/`: texto por contrato, una línea JSON por página (`.jsonl.gz`).
- `bitacora/`: tiempo, páginas y páginas con OCR por contrato.
- `fuentes/hacienda/`: Cuenta Pública y PEF (PDF y texto) con la inversión por proyecto de Pemex Exploración y Producción.
- `tablas/`: entidades y partidas de los contratos, producción mensual por pozo (`tablas/PRODUCCION.md`), inversión por proyecto y su liga con campos (`tablas/INVERSION.md`) e inversión estimada por pozo (`tablas/INVERSION_POZO.md`).
- `scripts/archivar_contratos.py` y `.github/workflows/archivar.yml`: copia en Google Drive los originales (PDF de contratos, `fuentes/`, `catalogos/`), con sha256 en `bitacora/archivo_<lote>.csv`. Usa el secreto `RCLONE_CONFIG`.
- `docs/`: página del proyecto y política de privacidad (GitHub Pages).
- `tablas/COORDENADAS.md`: polígonos de áreas contractuales y coordenadas de pozos extraídas de los contratos (`scripts/extraer_coordenadas.py`).
- `lago/`: las mismas tablas en Parquet, con ids estables por pozo, campo, título y proyecto, y agregados por campo. Se reconstruye con `scripts/construir_lago.py` (requiere `duckdb`). Ver `lago/LAGO.md`.

Fuente: https://aplicaciones.pemex.com/pemexpass/ppc/ — documentos públicos publicados por Pemex.
