# Prueba de descarga de Hacienda desde GitHub Actions

- Fecha (UTC): 2026-12-03 16:05

## 1. Descarga normal (verificación TLS estándar)

| URL | Resultado |
|---|---|
| https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2026/proyectos_opa.csv | HTTP 000 |
| https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf | HTTP 000 |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 000 |

## 2. Completar la cadena con el intermedio que indica el certificado

- www.transparenciapresupuestaria.gob.mx
  - intermedio: subject=C=US, O=Let's Encrypt, CN=YR2 ← http://yr2.i.lencr.org/
  - intermedio: subject=C=US, O=ISRG, CN=Root YR ← http://yr.i.lencr.org/
prueba/hacienda/hoja.pem: OK
- www.ppef.hacienda.gob.mx
  - intermedio: subject=C=US, O=Let's Encrypt, CN=YR2 ← http://yr2.i.lencr.org/
  - intermedio: subject=C=US, O=ISRG, CN=Root YR ← http://yr.i.lencr.org/
prueba/hacienda/hoja.pem: OK

## 3. Descargas

| URL | Resultado | Archivo |
|---|---|---|
| https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos | HTTP 200 · 2451 B · text/html;charset=ISO-8859-1 | `Datos-Abiertos.html` |
| https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta | HTTP 200 · 27704 B · text/html;charset=ISO-8859-1 | `Obra-Publica-Abierta.html` |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv | HTTP 200 · 1963042 B · text/csv | `proyectos_opa.csv` |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv | HTTP 404 · 2978 B · text/html | `proyectos_opa.csv` |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2026/proyectos_opa.csv | HTTP 404 · 2978 B · text/html | `proyectos_opa.csv` |
| https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf | HTTP 200 · 65284 B · application/pdf | `r52_t9g_pie.pdf` |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 200 · 378413 B · application/pdf | `Print.52T9G.04.INVAPECD.pdf` |

## 4. Contenido

### proyectos_opa.csv

- Filas: 66
- Columnas: `<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Strict//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd">`
- Filas de Pemex Exploración y Producción: 0

```
```

### Print.52T9G.04.INVAPECD.pdf

- Pages:           29

```
                                                                                 Cuenta Pública 2022
                                                                                                                                            1/
                                                                  DETALLE DE PROGRAMAS Y PROYECTOS DE INVERSIÓN
                                                                         PEMEX EXPLORACIÓN Y PRODUCCIÓN
                                                                                                                         INVERSIÓN                                                         PORCENTAJE DE AVANCE
                                                           FECHA DE
                                                                                                            (PESOS)
                                                            INICIO Y                                                                                           PORCENTAJE DE AVANCE
   TIPOS DE PROGRAMAS Y                           ENTIDAD                                                                                                                                     2022
                                                           TÉRMINO                                                                                                FINANCIERO 2022
 PROYECTOS, DENOMINACIÓN Y            CLAVE       FEDERA-                                                                2022                                                                                  ACUMU-
                                                             DE LA                     2/
           NOTAS                                    TIVA                                    2/                                                                                                                  LADO
                                                           ETAPA DE
                                                                       INVERSIÓN TOTAL                                                                                                                        HASTA 2022
                                                          INVERSIÓN                                                                                             PAGADA/       PAGADA/   PROGRA-
                                                                                                 APROBADA             MODIFICADA          PAGADA                                                     REAL
                                                                                                                                                               APROBADA      MODIFICADA  MADO
TOTAL                                                                     7,512,125,462,028      362,926,468,356      286,530,240,928    286,430,624,718             78.9           99.9
PROGRAMAS DE INVERSIÓN                                                     42,670,628,560               506,250           843,892,184       843,892,184          166,694.7         100.0
PROGRAMA DE INVERSIÓN DE MANTENIMIENTO                                     20,573,889,540                     0             5,699,933             5,699,933           0.0          100.0
                                  00000048700      NAC.    03-2016          17,347,625,800                    0             5,699,933             5,699,933           0.0          100.0        0        0         33.4
Programa de Mantenimiento
                                                           12-2023
de Equipos de Perforación y
Reparación de Pozos
                                 K-027-Mantenimiento de infraestructura                                       0             5,699,933             5,699,933           0.0          100.0
                                  00000048712      NAC.    09-2016           3,226,263,740                    0                      0                    0           0.0           0.0         0        0         44.9
Programa de Mantenimiento
                                                           12-2023
de Servicios a Pozos
                                 K-027-Mantenimiento de infraestructura                                       0                      0                    0           0.0           0.0
PROGRAMA DE ESTUDIOS DE PREINVERSIÓN                                       22,096,739,020               506,250            838,192,251           838,192,251     165,568.8         100.0
                                  00000053657      NAC.    07-2017          21,668,073,094                    0           808,250,112        808,250,112              0.0          100.0        0      3.6         28.8
Pre Inversión en Estudios para
                                                           12-2025
Nuevas Áreas de Exploración
                                 K-028-Estudios de preinversión                                               0           808,250,112        808,250,112              0.0          100.0
                                  00000065774      NAC.     01-2021           428,665,926               506,250            29,942,139            29,942,139        5,914.4         100.0       0.1     13.2         15.9
Han Fase II
```

### r52_t9g_pie.pdf

- Pages:           16

```
                                                                                          PROYECTO DE PRESUPUESTO DE EGRESOS DE LA FEDERACIÓN 2025
                                                                                                    PROGRAMAS Y PROYECTOS DE INVERSIÓN
                                                                                                               ( pesos de 2025 )                                                                                            
 ENTIDAD:         T9G        Pemex Exploración y Producción                                                                                                                                                                 
                                                      A. IDENTIFICACIÓN                                                                                         B. CALENDARIO DE INVERSIÓN REGISTRADO EN CARTERA
                                                                                                                                                                                                                            
                         PROGRAMA O PROYECTO DE INVERSIÓN                                                     TIPO DE                                                                INVERSIÓN FEDERAL
                                                                                                            PROGRAMA                                                                                     FLUJO ESTIMADO
                                                                                          ENT.                   O                             COSTO              AÑOS                                                      
                                                                                                                                                                                                                            
 CLAVE                 NOMBRE                           DESCRIPCIÓN                       FED.              PROYECTO                           TOTAL            ANTERIORES                                                  
                                                                                                                                                                                      2025             2026               20
 PROGRAMAS Y PROYECTOS DE INVERSIÓN REGISTRADOS CON ASIGNACIÓN DE RECURSOS EN EL 2025 (149)                                                 6,304,436,250,233 3,321,756,349,188   480,761,806,565   344,260,983,123   282,88
 001 02 001   Proyecto Aceite Terciario del   Se ubica en los estados de Veracruz y        35    Proyecto de Inversión de Infraestructura     460,966,000,377   385,886,973,536     5,555,338,503     4,350,082,830     4,01
              Golfo                           Puebla. Incluye 29 campos productivos              Económica
                                              de aceite y gas asociado. Se divide en
                                              ocho sectores: Soledad-Coyotes,
                                              Aguafria Coapechaca, Tajin-Corralillo,
                                              Pdte.Aleman-Furbero, Sitio-Tenexcuila,
                                              Amatitlán-Agua Nacida, Coyol Humapa y
                                              Miquetla-Miahuapan.
 018 01 016   Integral Jujo-Tecominoacán      Se localiza en los municipios de             35    Proyecto de Inversión de Infraestructura     152,804,646,243   135,368,503,385     6,054,361,273     2,542,750,243     1,73
                                              Cardenas y Huimanguillo en el estado de            Económica
                                              Tabasco. Esta integrado por 5 campos en
                                              avanzada etapa de explotación Jujo-
                                              Tecominoacan, Jacinto, Paredón, Tepeyil
                                              y Fénix.
 021 96 021   Burgos                          Se localiza en los estados de                35    Proyecto de Inversión de Infraestructura     687,559,463,817   633,148,430,376     8,126,970,471     7,752,198,060     5,90
                                              Tamaulipas, Nuevo León y Coahuila.                 Económica
                                              Comprende únicamente la parte de
                                              desarrollo de 81 campos a través de
                                              explotación primaria perforando pozos
                                              convencionales y horizontales.
0218T4L0039   Proyecto Tamaulipas             Se localiza en los estados de                35    Proyecto de Inversión de Infraestructura      76,920,798,626    71,375,307,227       798,215,514       544,697,679       49
              Constituciones                  Tamaulipas, Veracruz y San Luis Potosi.            Económica
                                              Contempla la perforación de pozos de
                                              desarrollo, construcción de instalaciones
                                              y mantenimiento a pozos e instalaciones
                                              existentes. En 2012 se licitaron los
                                              bloques Pánuco, Altamira y Ébano para
```

### Datos-Abiertos.html: ligas a archivos de datos


Ligas que mencionan inversión, PPI u OPA:

### Obra-Publica-Abierta.html: ligas a archivos de datos


Ligas que mencionan inversión, PPI u OPA:
