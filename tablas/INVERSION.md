# Inversión de Pemex Exploración y Producción por proyecto

Generado con `scripts/extraer_inversion.py` a partir de documentos públicos de Hacienda (`fuentes/hacienda/`), ligando cada proyecto con los campos de los catálogos de SENER (`catalogos/sener/`). Requiere `pdfplumber`.

## Fuentes y validación
Cada extracción se compara contra los renglones de totales del propio documento; el script se detiene si algo no cuadra.

| Documento | Proyectos | Aprobado | Modificado | Pagado | Validación |
|---|---:|---:|---:|---:|---|
| Cuenta Pública 2022 | 147 | 362.9 | 286.5 | 286.4 | ✅ cuadran inversión total, aprobado, modificado y pagado |
| Cuenta Pública 2024 | 169 | 222.5 | 288.8 | 288.8 | ✅ |
| Cuenta Pública 2025 | 175 | 180.0 | 174.9 | 174.9 | ✅ |

Miles de millones de pesos corrientes.

| Documento | Proyectos | Monto asignado | Validación |
|---|---:|---:|---|
| PEF 2021 | 117 | 289.0 | ✅ cuadran las 9 columnas (costo total, años anteriores, flujo por año, asignado, recursos fiscales y propios), por sección y en total |
| PPEF 2025 | 157 | 180.0 | ✅ |

El PEF 2026 no está en la ruta de Hacienda donde están los demás; falta ubicarlo.

## Tablas
- `inversion_cp.csv`: una fila por proyecto y año de Cuenta Pública: aprobado, modificado, pagado, avance financiero y físico, programa presupuestario, fechas.
- `inversion_pef.csv`: una fila por proyecto y edición del PEF: descripción, tipo, costo total, años anteriores, flujo estimado (año, +1, +2, +3 y después) y monto asignado.
- `inversion_proyectos.csv`: catálogo de proyectos por clave de cartera, con el número de campos ligados y, si no hay liga, el motivo.
- `proyecto_campo.csv`: proyecto → asignación → campo, con método y evidencia.

La estimación de inversión por pozo está en [`INVERSION_POZO.md`](INVERSION_POZO.md).

La clave de cartera (`018 01 016`, `0218T4L0039`, `51294`…) es la misma en Cuenta Pública, PEF y Obra Pública Abierta; las claves numéricas se guardan sin ceros a la izquierda.

## Liga con campos
- **145 de 179 proyectos** ligados a 206 campos (238 ligas).
- **Por la asignación en el nombre** (66 ligas): proyectos como `A-0338-M-Campo Tintal`; los campos salen del catálogo de producción de SENER para esa asignación.
- **Por los campos que nombra el texto** (172 ligas): proyectos integrales como Ku-Maloob-Zaap (Ku, Maloob, Zaap, Bacab, Lum, Ayatsil, Tekel, Pit). Se buscan nombres completos del catálogo, del más largo al más corto. No cuentan: los precedidos por «municipio(s) de» o «estado(s) de», los escritos en minúscula («petrolero» no es el campo Petrolero) ni los que nombran una plataforma (`Yaxché-C`, `Tsimin-A`), que aparecen en las descripciones de ductos hacia otros campos.
- **Inversión pagada que queda ligada a campos:** 74% en 2022, 76% en 2024 y 78% en 2025.

| Sin liga | Proyectos | Ejemplos |
|---|---:|---|
| Área contractual (contratos de exploración y extracción) | 13 | Área Contractual 2 Perdido, 22 Cuenca Salina |
| Exploración por área, sin campos nombrados | 8 | Comalcalco, Cuichapa, Holok y Chalabil Fase II |
| Equipo, mantenimiento o estudios | 7 | equipos de perforación, plataformas autoelevables, preinversión |
| La descripción no nombra campos | 6 | Cantarell y Cantarell Fase II, Burgos, Integral Veracruz, Uchukil Fase II |

## Mayores proyectos de 2025 (pagado)
| Proyecto | Pagado 2025 (mmdp) | Campos ligados |
|---|---:|---:|
| A-0203-3M - Campo Maloob | 14.1 | 1 |
| Cantarell Fase II | 7.4 | 0 |
| Campo Ixachi | 7.3 | 1 |
| A-0373-2M - Campo Yaxché | 7.2 | 1 |
| Comalcalco Fase II | 7.1 | 0 |
| Campo Quesqui | 6.5 | 1 |
| Uchukil Fase II | 6.5 | 0 |
| Integral Chuc Fase II | 6.0 | 1 |

## Limitaciones
- La inversión pública llega a **proyecto por año**, no a pozo ni a mes. El reparto entre pozos por producción es una estimación: ver [`INVERSION_POZO.md`](INVERSION_POZO.md).
- Un campo puede aparecer en varios proyectos (p. ej. el integral y su «Fase II»); no sumar la inversión por campo sin repartirla antes.
- Las ligas por texto dependen de que el nombre del campo esté en los catálogos de producción (sep. 2026) o de reservas (2024).
