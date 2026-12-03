# Coordenadas extraídas de los contratos

Generado con `scripts/extraer_coordenadas.py` desde `textos/`. Son coordenadas que Pemex dejó sin testar en las versiones públicas: muchos contratos omiten mapas y coordenadas por «Seguridad Nacional», así que esto **no es un inventario completo**.

## Áreas contractuales (polígonos)

10 polígonos de 10 contratos, con 70 vértices. Cada vértice viene en geográficas y en UTM: se usa la geográfica si las dos coinciden a 100 m o menos.

| Contrato | Polígono | Vértices | Con discrepancia | Área (km²) | Declarada (km²) | Validación |
|---|---:|---:|---:|---:|---:|---|
| 424102853 | 0 | 8 | 0 | 1,840.1 | 1,839.0 | área cuadra con la declarada |
| 424102854 | 0 | 8 | 0 | 1,626.7 | 1,625.0 | área cuadra con la declarada |
| 424102855 | 0 | 10 | 0 | 208.6 | 209.0 | área cuadra con la declarada |
| 424102856 | 0 | 6 | 3 | 358.1 | 358.0 | área cuadra con la declarada |
| 424102883 | 0 | 12 | 0 | 2,035.6 | 2,035.0 | área cuadra con la declarada |
| 424103812 | 0 | 4 | 0 | 128.2 | 128.1 | área cuadra con la declarada |
| 424103814 | 0 | 8 | 2 | 124.8 | 124.7 | área cuadra con la declarada |
| 424104803 | 0 | 6 | 0 | 230.2 | 230.0 | área cuadra con la declarada |
| 424104804 | 0 | 4 | 0 | 230.4 | 230.0 | área cuadra con la declarada |
| 424104805 | 0 | 4 | 0 | 128.2 | 128.2 | área cuadra con la declarada |

## Puntos

- **4,824 puntos** en 19 contratos; 4,598 son pozos.
- **Convertidos a latitud/longitud:** 4,775. **Sin aviso de validación:** 4,659.
- **Ligados a un pozo de SENER** (producción 2026): 340. La mayoría son pozos antiguos, taponados o cerrados, que ya no reportan producción.

- **Trayectorias direccionales:** 741 estaciones (profundidad, inclinación, azimut, X, Y) en 3 contratos. No son ubicaciones de pozo y no se incluyen; quedan para un análisis aparte.
- **Zona puesta a mano:** 424102889: zona 14, Área Contractual Ébano, San Luis Potosí (~98.4° O).

| Contrato | Puntos | Pozos | Datum | Zona | Dentro del área | Con aviso | Ligados a SENER |
|---|---:|---:|---|---:|---:|---:|---:|
| 424102853 | 2,867 | 2,790 | WGS84, WGS84 (contrato) | 14 | 2,860 | 7 | 126 |
| 424102889 | 648 | 595 | NAD27, NAD27 (contrato) | 14 | 0 | 1 | 62 |
| 424102855 | 425 | 424 | WGS84 | 14 | 425 | 0 | 58 |
| 424103814 | 303 | 301 | WGS84, WGS84 (contrato) | 14 | 245 | 58 | 30 |
| 424102856 | 215 | 211 | WGS84, WGS84 (contrato) | 14 | 213 | 2 | 23 |
| 424102854 | 109 | 109 | WGS84 | 14 | 109 | 0 | 6 |
| 424102883 | 64 | 64 | WGS84, WGS84 (contrato) | 14 | 63 | 5 | 15 |
| 645014812 | 45 | 0 | WGS84 (supuesto) | 14 | 0 | 37 | 0 |
| 424103812 | 41 | 41 | WGS84 | 14 | 40 | 1 | 9 |
| 424104805 | 29 | 29 | WGS84, WGS84 (contrato) | 14 | 24 | 5 | 5 |
| 424104804 | 18 | 18 | WGS84, WGS84 (contrato) | 14 | 9 | 9 | 0 |
| 424104803 | 16 | 16 | WGS84 | 14 | 16 | 0 | 6 |
| 658226801 | 12 | 0 | WGS84 (supuesto) | 14 | 0 | 8 | 0 |
| 648812826 | 12 | 0 | WGS84 (supuesto) | — | 0 | 12 | 0 |
| 648812827 | 7 | 0 | WGS84 (supuesto) | — | 0 | 7 | 0 |
| 648812825 | 7 | 0 | WGS84 (supuesto) | — | 0 | 7 | 0 |
| 4600007529 | 4 | 0 | WGS84 (supuesto) | — | 0 | 4 | 0 |
| 640852827 | 1 | 0 | WGS84 (supuesto) | — | 0 | 1 | 0 |
| 655025800 | 1 | 0 | WGS84 (supuesto) | — | 0 | 1 | 0 |

### Avisos

| Aviso | Puntos |
|---|---:|
| a más de 50 km de los demás puntos del contrato | 110 |
| corregido (OCR) | 99 |
| fuera del área del contrato | 83 |
| sin zona UTM | 49 |
| UTM y lat/long del texto no coinciden (315 km) | 2 |
| fuera de México | 1 |
| UTM y lat/long del texto no coinciden (446 km) | 1 |
| UTM y lat/long del texto no coinciden (420 km) | 1 |
| UTM y lat/long del texto no coinciden (101 km) | 1 |
| UTM y lat/long del texto no coinciden (45 km) | 1 |

## Límites

- **Datum:** NAD27 y WGS84 difieren unos 200 m. Cuando la página no lo dice se toma el del contrato y, si tampoco, WGS84 (columna `datum_fuente`).
- **OCR:** las tablas son escaneos; un dígito mal leído mueve el punto. Los avisos marcan lo que cae fuera del área o lejos del resto.
- **Etiquetas:** combinan campo y pozo tal como vienen en la tabla; la liga con SENER busca las últimas palabras.

## Archivos

- `tablas/coordenadas_puntos.csv`, `tablas/coordenadas_vertices.csv`, `tablas/areas_contractuales.csv` (con WKT).
- `lago/geo/puntos_contratos.parquet` y `lago/geo/areas_contractuales.parquet` (geometría con la extensión spatial de DuckDB).
- `lago/geo/*.geojson` para el mapa de la app.
