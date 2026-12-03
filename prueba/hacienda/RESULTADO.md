# Prueba de descarga de Hacienda desde GitHub Actions

- Fecha (UTC): 2026-12-03 16:07

## 1. Descarga normal (verificación TLS estándar)

| URL | Resultado |
|---|---|
| https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv | HTTP 000 |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv | HTTP 000 |
| https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf | HTTP 000 |
| https://www.pef.hacienda.gob.mx/work/models/PEF2021/docs/52/r52_t9g_pie.pdf | HTTP 000 |
| https://www.pef.hacienda.gob.mx/work/models/PEF2026/docs/52/r52_t9g_pie.pdf | HTTP 000 |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 000 |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 000 |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2025/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 000 |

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
| https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos | HTTP 200 · 2451 B · text/html;charset=ISO-8859-1 | `datos_abiertos.html` |
| https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta | HTTP 200 · 27704 B · text/html;charset=ISO-8859-1 | `obra_publica_abierta.html` |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv | HTTP 200 · 1963042 B · text/csv | `opa_2021.csv` |
| https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv | HTTP 404 · 2978 B · text/html | `opa_2025.csv` |
| https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf | HTTP 200 · 65284 B · application/pdf | `pie_ppef2025_pep.pdf` |
| https://www.pef.hacienda.gob.mx/work/models/PEF2021/docs/52/r52_t9g_pie.pdf | HTTP 200 · 51374 B · application/pdf | `pie_pef2021_pep.pdf` |
| https://www.pef.hacienda.gob.mx/work/models/PEF2026/docs/52/r52_t9g_pie.pdf | HTTP 404 · 2978 B · text/html | `pie_pef2026_pep.pdf` |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 200 · 378413 B · application/pdf | `cp2022_ppi_pep.pdf` |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 200 · 224396 B · application/pdf | `cp2024_ppi_pep.pdf` |
| https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2025/tomo/VIII/Print.52T9G.04.INVAPECD.pdf | HTTP 200 · 230950 B · application/pdf | `cp2025_ppi_pep.pdf` |

## 4. Contenido

### opa_2021.csv

- Filas: 1,786 · de Pemex Exploración y Producción (UR T9G): 27
- Columnas (47): `CVE_CARTERA, NOMBRE_PPI, ID_RAMO, DESCRIPCION_RAMO, ID_UR, DESCRIPCION_UR, DESCRIPCION_TIPO_PPI, DESCRIPCION_PPI, LOCALIZACION, ID_ENTIDAD_FEDERATIVA, ENTIDAD_FEDERATIVA, LATITUD, LONGITUD, FECHA_INICIO_CAL_FF, FECHA_FIN_CAL_FF, ANIOS_HE, META_FISICA, BENEFICIOS_ESPERADOS, ID_PPI, PPEF, PEF, APROBADO, MODIFICADO, EJERCIDO, AVANCE_FISICO, MONTO_TOTAL_INVERSION, MONTO_OPERACION_MANTENIMIENTO, OTROS_COSTOS, COSTO_TOTAL_INVERSION, ANIO, FISCAL, PROPIO, ESTATAL, MUNICIPAL, PRIVADA, FIDEICOMISO, OTROS, CICLO, ESTATUS_OPERACION`; se omiten 8 columnas con datos de contacto de servidores públicos

| CVE_CARTERA | NOMBRE_PPI | DESCRIPCION_TIPO_PPI | APROBADO | MODIFICADO | EJERCIDO | AVANCE_FISICO | COSTO_TOTAL_INVERSION | CICLO | ESTATUS_OPERACION |
|---|---|---|---|---|---|---|---|---|---|
| '001 02 001 | Proyecto Aceite Terciario del Golfo | Proyecto de Inversión de Infraestructura Económica | 4593403882 | 4234223995 | 1093883578 | 69.09 | 683665947071 | 2020 | Vigente |
| '018 01 016 | Integral Jujo-Tecominoacán | Proyecto de Inversión de Infraestructura Económica | 1066082167 | 3431207902 | 328444857 | 83.55 | 250540395714 | 2020 | Vigente |
| '020 96 020 | Cantarell | Proyecto de Inversión de Infraestructura Económica | 15862939949 | 22070812702 | 5147802282 | 82.6 | 2223746370155 | 2020 | Vigente |
| '021 96 021 | Burgos | Proyecto de Inversión de Infraestructura Económica | 4708958221 | 3705527740 | 941012141 | 91.04 | 803017924361 | 2020 | Vigente |
| '0218T4L0039 | Proyecto Tamaulipas Constituciones | Proyecto de Inversión de Infraestructura Económica | 2850400440 | 1904121035 | 458311475 | 89.57 | 114937850847 | 2020 | Vigente |
| '039 98 039 | Integral Ku-Maloob-Zaap | Proyecto de Inversión de Infraestructura Económica | 51363441597 | 55696192491 | 9688567052 | 87.02 | 1527207804238 | 2020 | Vigente |
| '069 98 069 | Integral Complejo Antonio J. Bermudez | Proyecto de Inversión de Infraestructura Económica | 4634337417 | 4845666413 | 859251046 | 84.08 | 501821612036 | 2020 | Vigente |
| '0718TZZ0001 | Integral Lakach | Proyecto de Inversión de Infraestructura Económica | 2212386626 | 551920034 | 58766559 | 81.03 | 50723404169 | 2020 | Vigente |
| '093 98 093 | Integral Poza Rica | Proyecto de Inversión de Infraestructura Económica | 2772720997 | 3600640596 | 940238933 | 86.18 | 154808324165 | 2020 | Vigente |
| '094 01 092 | Integral Arenque | Proyecto de Inversión de Infraestructura Económica | 295230439 | 105039176 | 20969150 | 84.38 | 80821672572 | 2020 | Vigente |
| '095 01 093 | Integral  Ayin-Alux | Proyecto de Inversión de Infraestructura Económica | 1968169669 | 0 | 0 | 30.45 | 23733739996 | 2020 | Vigente |
| '097 01 095 | Integral Bellota-Chinchorro | Proyecto de Inversión de Infraestructura Económica | 0 | 184444849 | 129601699 | 98.74 | 182350929782 | 2020 | Vigente |
| '098 01 096 | Integral Cactus Sitio-Grande | Proyecto de Inversión de Infraestructura Económica | 7934848 | 0 | 17019450 | 97.55 | 128058684395 | 2020 | Vigente |
| '101 01 099 | Integral Chuc | Proyecto de Inversión de Infraestructura Económica | 12968402649 | 16834805513 | 4442980099 | 87.56 | 545657136741 | 2020 | Vigente |
| '109 01 107 | Integral Yaxche | Proyecto de Inversión de Infraestructura Económica | 11626591460 | 14015131658 | 3241675477 | 89.25 | 164290102081 | 2020 | Vigente |
| '1118T4L0006 | Proyecto de adquisición de 2 plataformas autoelevables | Proyecto de Inversión de Infraestructura Económica | 953850771 | 766946645 | 209705719 | 66.59 | 26737187872 | 2020 | Vigente |
| '1218T4L0001 | Adquisición de 2 Equipos Modulares de Perforación | Proyecto de Inversión de Infraestructura Económica | 9500000 | 20290685 | 2449995 | 23.28 | 8324390256 | 2020 | Vigente |
| '1218T4L0017 | Proyecto Tsimin Xux | Proyecto de Inversión de Infraestructura Económica | 3870314643 | 3140187166 | 671175876 | 69.95 | 199428214613 | 2020 | Vigente |
| '1218T4L0018 | Proyecto Ogarrio - Sánchez Magallanes | Proyecto de Inversión de Infraestructura Económica | 7520772821 | 5964814276 | 1093933576 | 73.77 | 130657609260 | 2020 | Vigente |
| '1218T4L0021 | Proyecto Crudo Ligero Marino | Proyecto de Inversión de Infraestructura Económica | 8559941973 | 4717613789 | 1279734560 | 61.99 | 223643589235 | 2020 | Vigente |
| '1218T4L0022 | Proyecto Integral Cuenca de Macuspana | Proyecto de Inversión de Infraestructura Económica | 262501042 | 298020512 | 88962053 | 71.08 | 23885222622 | 2020 | Vigente |
| '1218T4L0024 | Proyecto Lankahuasa | Proyecto de Inversión de Infraestructura Económica | 7896927 | 7712940 | 7556043 | 17.2 | 9458947636 | 2020 | Vigente |
| '1218T4L0025 | Proyecto Integral Veracruz | Proyecto de Inversión de Infraestructura Económica | 7182560658 | 7532013301 | 1688023517 | 41.18 | 122719693306 | 2020 | Vigente |
| '1218T4L0026 | Proyecto Ixtal-Manik | Proyecto de Inversión de Infraestructura Económica | 2066548384 | 3895737055 | 800504016 | 69.17 | 64283635712 | 2020 | Vigente |
| '1218T4L0027 | Proyecto Costero Terrestre | Proyecto de Inversión de Infraestructura Económica | 666647364 | 191732280 | 30250571 | 39.01 | 23750527425 | 2020 | Vigente |
| '1218T4L0028 | Proyecto Aceite y Gas en Lutitas | Proyecto de Inversión de Infraestructura Económica | 2399928 | 67101199 | 12694124 | 25.49 | 19370068422 | 2020 | Vigente |
| '1318T4L0011 | Adquisición de nueve equipos de perforación terrestres | Proyecto de Inversión de Infraestructura Económica | 419335749 | 328671092 | 92211212 | 68.84 | 10434776398 | 2020 | Vigente |

### cp2022_ppi_pep.pdf

- Pages:           29
- Texto completo: `prueba/hacienda/cp2022_ppi_pep.pdf.txt`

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

### cp2024_ppi_pep.pdf

- Pages:           43
- Texto completo: `prueba/hacienda/cp2024_ppi_pep.pdf.txt`

```
                                                                                 Cuenta Pública 2024
                                                                                                                                          1/
                                                                    DETALLE DE PROGRAMAS Y PROYECTOS DE INVERSIÓN
                                                                           PEMEX EXPLORACIÓN Y PRODUCCIÓN
                                                                                                                         INVERSIÓN                                                 PORCENTAJE DE AVANCE
                                                             FECHA DE                                       (PESOS)
                                                                                                                                                        PORCENTAJE DE AVANCE
                                                   ENTIDAD    INICIO Y                                                                                                               2024
TIPOS DE PROGRAMAS Y PROYECTOS,                                                                                                                            FINANCIERO 2024                           ACUMU-
                                       CLAVE       FEDERA- TÉRMINO DE                                                   2024
     DENOMINACIÓN Y NOTAS                                                               2/                                                                                                            LADO
                                                     TIVA  LA ETAPA DE                    2/
                                                                                                                                                                                                      HASTA
                                                            INVERSIÓN     INVERSIÓN TOTAL                                                               PAGADA/      PAGADA/     PROGRA-               2024
                                                                                                 APROBADA             MODIFICADA         PAGADA                                             REAL
                                                                                                                                                        APROBADA    MODIFICADA    MADO
TOTAL                                                                    9,165,233,698,443     222,464,373,579    288,783,279,194     288,783,279,194       129.8        100.0
PROGRAMAS DE INVERSIÓN                                                     30,858,823,439         483,675,898           323,328,588      323,328,588         66.8        100.0
PROGRAMA DE ESTUDIOS DE PREINVERSIÓN                                       30,858,823,439         483,675,898           323,328,588      323,328,588         66.8        100.0
                                  00000053657       NAC.    07-2017        30,375,667,467         476,801,507           282,567,547      282,567,547         59.2        100.0        2.1     1.1       31.3
Pre Inversión en Estudios para
                                                            12-2027
Nuevas Áreas de Exploración
                                 T9G - Pemex Exploración y Producción
                                   K-028-Estudios de preinversión                                 476,801,507           282,567,547      282,567,547         59.2        100.0
                                  00000065774       NAC.    01-2021            483,155,972           6,874,391           40,761,041        40,761,041       592.9        100.0        4.3     4.4       29.4
Han Fase II
                                                            12-2031
                                 T9G - Pemex Exploración y Producción
                                   K-028-Estudios de preinversión                                    6,874,391           40,761,041        40,761,041       592.9        100.0
PROYECTOS DE INVERSIÓN                                                   9,134,374,875,004     221,980,697,681    288,459,950,606     288,459,950,606       129.9        100.0
PROYECTO DE INVERSIÓN DE INFRAESTRUCTURA ECONÓMICA                       9,134,374,875,004     221,980,697,681    288,459,950,606     288,459,950,606       129.9        100.0
                                  00000051294       NAC.    01-2017          5,465,637,161        261,480,548           338,597,054      338,597,054        129.4        100.0       11.6     9.7       48.2
A-0338-M-Campo Tintal
                                                            12-2044
                                 T9G - Pemex Exploración y Producción
                                   K-002-Proyectos de infraestructura económica de                261,480,548           338,597,054      338,597,054        129.4        100.0
                                   hidrocarburos
                                                                                   PEMEX EXPLORACIÓN Y PRODUCCIÓN                                                                                  Página 1 de 43
                                                                              Cuenta Pública 2024
```

### cp2025_ppi_pep.pdf

- Pages:           45
- Texto completo: `prueba/hacienda/cp2025_ppi_pep.pdf.txt`

```
                                                                                 Cuenta Pública 2025
                                                                                                                                             1/
                                                                    DETALLE DE PROGRAMAS Y PROYECTOS DE INVERSIÓN
                                                                           PEMEX EXPLORACIÓN Y PRODUCCIÓN
                                                                                                                         INVERSIÓN                                                      PORCENTAJE DE AVANCE
                                                             FECHA DE                                       (PESOS)
                                                                                                                                                           PORCENTAJE DE AVANCE
                                                   ENTIDAD    INICIO Y                                                                                                                    2025
TIPOS DE PROGRAMAS Y PROYECTOS,                                                                                                                               FINANCIERO 2025                             ACUMU-
                                       CLAVE       FEDERA- TÉRMINO DE                                                   2025
     DENOMINACIÓN Y NOTAS                                                               2/                                                                                                                 LADO
                                                     TIVA  LA ETAPA DE                    2/
                                                                                                                                                                                                           HASTA
                                                            INVERSIÓN     INVERSIÓN TOTAL                                                                  PAGADA/       PAGADA/      PROGRA-               2025
                                                                                                 APROBADA             MODIFICADA            PAGADA                                               REAL
                                                                                                                                                           APROBADA     MODIFICADA     MADO
TOTAL                                                                    9,593,992,048,060     180,040,220,140    174,896,549,444        174,896,549,444        97.1         100.0
PROGRAMAS DE INVERSIÓN                                                      38,221,722,465        300,245,602           283,458,534         283,458,534         94.4         100.0
PROGRAMA DE INVERSIÓN DE MANTENIMIENTO                                       7,833,086,630                    0                      0                0           0.0           0.0
                                  00000048700       NAC.    03-2016          6,258,949,349                    0                      0                0           0.0           0.0        0.0    63.4       97.0
Programa de Mantenimiento de
                                                            12-2025
Equipos de Perforación y
Reparación de Pozos
                                 T9G - Pemex Exploración y Producción
                                   K-027-Mantenimiento de infraestructura                                     0                      0                0           0.0           0.0
                                  00000048712       NAC.    09-2016          1,574,137,281                    0                      0                0           0.0           0.0        0.0    53.9       98.9
Programa de Mantenimiento de
                                                            12-2025
Servicios a Pozos
                                 T9G - Pemex Exploración y Producción
                                   K-027-Mantenimiento de infraestructura                                     0                      0                0           0.0           0.0
PROGRAMA DE ESTUDIOS DE PREINVERSIÓN                                        30,388,635,835        300,245,602           283,458,534         283,458,534         94.4         100.0
                                  00000053657       NAC.    07-2017         29,909,088,099        279,726,727           272,120,580         272,120,580         97.2         100.0         3.4     2.3       33.7
Pre Inversión en Estudios para
                                                            12-2030
Nuevas Áreas de Exploración
                                 T9G - Pemex Exploración y Producción
                                   K-028-Estudios de preinversión                                 279,726,727           272,120,580         272,120,580         97.2         100.0
                                                                                   PEMEX EXPLORACIÓN Y PRODUCCIÓN                                                                                       Página 1 de 45
```

### pie_pef2021_pep.pdf

- Pages:           12
- Texto completo: `prueba/hacienda/pie_pef2021_pep.pdf.txt`

```
                                                                                                       PRESUPUESTO DE EGRESOS DE LA FEDERACIÓN 2021
                                                                                                           PROGRAMAS Y PROYECTOS DE INVERSIÓN
                                                                                                                      ( pesos de 2021 )                                                                                     
 ENTIDAD:         T9G        Pemex Exploración y Producción                                                                                                                                                                 
                                                       A. IDENTIFICACIÓN                                                                                         B. CALENDARIO DE INVERSIÓN REGISTRADO EN CARTERA
                                                                                                                                                                                                                            
                          PROGRAMA O PROYECTO DE INVERSIÓN                                                     TIPO DE                                                                  INVERSIÓN FEDERAL
                                                                                                             PROGRAMA                                                                                       FLUJO ESTIMADO
                                                                                           ENT.                   O                             COSTO              AÑOS                                                     
                                                                                                                                                                                                                            
 CLAVE                 NOMBRE                           DESCRIPCIÓN                        FED.              PROYECTO                           TOTAL            ANTERIORES                                                 
                                                                                                                                                                                         2021             2022              
 PROGRAMAS Y PROYECTOS DE INVERSIÓN REGISTRADOS CON ASIGNACIÓN DE RECURSOS EN EL 2021 (110)                                                  5,789,598,791,728 4,404,219,651,810     302,513,510,031   223,018,520,908   111
 001 02 001   Proyecto Aceite Terciario del   Se ubica en los estados de Veracruz y         35    Proyecto de Inversión de Infraestructura     447,941,855,029    309,632,398,856      4,755,313,161     4,909,166,600     4
              Golfo                           Puebla. Incluye 29 campos productivos               Económica
                                              de aceite y gas asociado. Se divide en
                                              ocho sectores: Soledad-Coyotes,
                                              Aguafria Coapechaca, Tajin-Corralillo,
                                              Pdte.Aleman-Furbero, Sitio-Tenexcuila,
                                              Amatitlán-Agua Nacida, Coyol Humapa y
                                              Miquetla-Miahuapan.
 018 01 016   Integral Jujo-Tecominoacán      Se localiza en los municipios de              35    Proyecto de Inversión de Infraestructura     127,210,796,494    104,941,441,896      1,102,683,909     1,054,149,447      
                                              Cardenas y Huimanguillo en el estado de             Económica
                                              Tabasco. Esta integrado por 5 campos en
                                              avanzada etapa de explotación Jujo-
                                              Tecominoacan, Jacinto, Paredón, Tepeyil
                                              y Fénix.
 020 96 020   Cantarell                       Contempla actividad de perforación,           35    Proyecto de Inversión de Infraestructura   1,380,989,099,495   1,139,722,029,374    16,430,966,548    14,507,446,161     9
                                              intervenciones mayores y menores a                  Económica
                                              pozos, mantenimiento de presión por
                                              inyección de N2 y gas amargo,
                                              construcción de infraestructura de
                                              aprovechamiento de gas, deshidratación
                                              de crudo.
 021 96 021   Burgos                          Se localiza en los estados de                 35    Proyecto de Inversión de Infraestructura     568,282,025,553    517,287,591,791      4,871,201,967     5,164,066,783     5
                                              Tamaulipas, Nuevo León y Coahuila.                  Económica
                                              Comprende únicamente la parte de
                                              desarrollo de 81 campos a través de
                                              explotación primaria perforando pozos
                                              convencionales y horizontales.
```

### pie_ppef2025_pep.pdf

- Pages:           16
- Texto completo: `prueba/hacienda/pie_ppef2025_pep.pdf.txt`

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

### datos_abiertos.html: ligas a archivos de datos


Ligas que mencionan inversión, PPI u OPA:

### obra_publica_abierta.html: ligas a archivos de datos


Ligas que mencionan inversión, PPI u OPA:
