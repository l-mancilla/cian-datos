# cian-datos

Procesamiento de información **pública** de Pemex para la bóveda CIAN (el análisis y las notas viven en un repo privado aparte).

- `lotes/`: listas de contratos a procesar (salen de las fichas del Portal Público de Contratos).
- `scripts/extraer_texto.py`: baja cada PDF, extrae el texto por página (capa de texto o OCR en español) y borra el PDF.
- `textos/`: texto por contrato, una línea JSON por página (`.jsonl.gz`).
- `bitacora/`: tiempo, páginas y páginas con OCR por contrato.
- `fuentes/hacienda/`: Cuenta Pública y PEF (PDF y texto) con la inversión por proyecto de Pemex Exploración y Producción.
- `tablas/`: entidades y partidas de los contratos, inversión por proyecto y su liga con campos (`tablas/INVERSION.md`).

Fuente: https://aplicaciones.pemex.com/pemexpass/ppc/ — documentos públicos publicados por Pemex.
