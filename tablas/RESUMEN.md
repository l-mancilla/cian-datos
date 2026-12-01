# Entidades y partidas del piloto (26 contratos)

Generado con `scripts/extraer_entidades.py` y `scripts/extraer_partidas.py` sobre `textos/`, validando contra `catalogos/sener/`.

## Totales
- **Entidades:** 376 pozos · 104 plataformas · 35 instalaciones · 1 ducto · 1 asignación citada por clave
- **Pozos:** 49 con producción en septiembre de 2026 (validados contra el catálogo de SENER) · 327 con campo válido pero sin producción reportada (cerrados, inactivos o error de OCR en el número)
- **Pozos con coordenadas UTM** tomadas de tablas de los contratos: 34
- **Relaciones contrato–entidad:** 524
- **Partidas:** 811 en 10 contratos · 665 con precio unitario · 111 con cantidad

## Por contrato
| Contrato | Tipo | Objeto | Pozos | Plataformas | Ductos | Instalaciones | Asignaciones | Partidas |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `420234810` | Arrendamientos | ARRENDAMIENTO FINANCIERO CON OPCIÓN A COMPRA DE UN EQUIPO… |  |  |  |  |  |  |
| `5400037050` | Servicios | SERVICIO DE ARMADO Y DESARMADO DE ANDAMIOS PARA ATENCIÓN DE… |  |  |  |  |  |  |
| `4162940085` | Servicios | SERVICIOS DE REHABILITACIÓN A LOS SISTEMAS DE GAS Y FUEGO,… |  |  |  |  |  |  |
| `5400037051` | Servicios | SERVICIO DE DESAZOLVE Y EXTRACCIÓN MECÁNICA DE SEDIMIENTO… |  |  |  |  |  |  |
| `656205804` | Servicios | SERVICIOS DE PROCESAMIENTO, ATRIBUTOS ESPECTRALES Y FASE DE… |  |  |  |  |  |  |
| `424104805` | Obra | SERVICIOS PARA LA PRODUCCIÓN DE HIDROCARBUROS EN CAMPOS DE… | 48 |  |  |  |  |  |
| `5400037181` | Servicios de obra | REHABILITACIÓN DE MOTORES ELÉCTRICOS BA-103-A-B |  |  |  |  |  |  |
| `648224876` | Servicios | SERVICIOS ESPECIALIZADOS DE GENERACIÓN, TRANSPORTE,… |  |  |  |  |  | 2 |
| `5200011842` | Obra | REHABILITACIÓN DE LOS TANQUES ESFÉRICOS DE AMONIACO TE-200,… |  |  |  |  |  |  |
| `654016603` | Adquisiciones | ADQUISICIÓN DE COMPONENTES PARA EL SISTEMA ARTIFICIAL TIPO… |  |  |  |  |  | 40 |
| `651006811` | Arrendamientos | ARRENDAMIENTO SIN OPCIÓN A COMPRA, DE PLATAFORMAS DE… | 1 |  |  |  |  | 6 |
| `5100447410` | Adquisiciones | ADQUISICIÓN DE EQUIPOS DE SEGURIDAD INDUSTRIAL: ESCÁNER DE… |  |  |  |  |  |  |
| `641004800` | Arrendamientos | ARRENDAMIENTO SIN OPCIÓN A COMPRA, DE EQUIPO MODULAR TIPO… | 2 | 1 |  |  |  | 1 |
| `646204603` | Adquisiciones | SUMINISTRO DE TUBING Y CONECTORES PARA LOS ACTIVOS DE… |  |  |  |  |  |  |
| `424507806` | Obra | EJECUCION DE OBRAS RELACIONADAS CON EL DESARROLLO,… | 25 |  |  | 2 |  |  |
| `424102856` | Servicios de obra | SEIS(6) CONTRATOS DE SERVICIOS PARA LA EXPLORACIÓN,… | 160 |  | 1 | 11 |  |  |
| `658026802` | Servicios | REHABILITACIÓN DE EQUIPOS ROTATIVOS Y SISTEMAS AUXILIARES… | 1 |  |  |  | 1 | 260 |
| `648224877` | Servicios | SERVICIO DE ASISTENCIA A BUQUES EN PUERTOS, TERMINALES E… |  |  |  | 1 |  | 1 |
| `648224812` | Servicios | SERVICIO DE TRANSPORTE DE MATERIALES, EQUIPOS Y… |  |  |  |  |  | 29 |
| `658236804` | Servicios | MANTENIMIENTO INTEGRAL A VÁLVULAS EN OPERACIÓN DE… | 32 | 101 |  | 21 |  | 443 |
| `658026607` | Adquisiciones | ADQUISICIÓN DE ACEITES LUBRICANTES PARA LOS EQUIPOS… |  |  |  |  |  | 3 |
| `648234819` | Obra | MANTENIMIENTO A INSTALACIONES COSTA FUERA DE LA REGIÓN… |  | 8 |  |  |  | 26 |
| `5100448344` | Adquisiciones | ADQUISICIÓN DE MATERIALES METÁLICOS ESTRUCTURALES (PLACA,… |  |  |  |  |  |  |
| `424102854` | Servicios de obra | SEIS(6) CONTRATOS DE SERVICIOS PARA LA EXPLORACIÓN,… | 62 |  |  |  |  |  |
| `424102883` | Servicios de obra | SEIS(6) CONTRATOS DE SERVICIOS PARA LA EXPLORACIÓN,… | 45 |  |  | 1 |  |  |
| `5300002252` | Arrendamientos | ARRENDAMIENTO DE AUTOTRANSPORTE PARA LA ESTRATEGIA DE… |  |  |  |  |  |  |

## Asignaciones o contratos de E&E a los que pertenecen los pozos (catálogo SENER)
- AE-0394-TIERRA BLANCA: 138 pozos
- AE-0389-ALTAMIRA: 62 pozos
- AE-0386-MIAHUAPAN: 47 pozos
- AE-0390-ARENQUE: 38 pozos
- A-0234-CAMPO NEJO: 25 pozos
- A-0106-CAMPO COYOTES: 16 pozos
- A-0008-CAMPO AKAL: 7 pozos
- A-0001-CAMPO ABKATUN: 2 pozos
- CNH-M1-EK-BALAM/2017: 2 pozos
- A-0089-CAMPO CHUC: 2 pozos
- A-0183-CAMPO KU: 2 pozos
- A-0203-CAMPO MALOOB: 2 pozos
- A-0210-CAMPO MAY: 2 pozos
- A-0309-CAMPO SINAN: 2 pozos
- A-0324-CAMPO TARATUNICH: 2 pozos

## Plataformas marinas identificadas (104)
ABKATUN-A, ABKATUN-A ENLACE, ABKATUN-C, ABKATUN-D, ABKATUN-F, ABKATUN-G, ABKATUN-H, AKAL-B, AKAL-BN, AKAL-C, AKAL-C4, AKAL-C6, AKAL-C7, AKAL-C8, AKAL-CI, AKAL-D, AKAL-DB, AKAL-E, AKAL-F, AKAL-FO, AKAL-G, AKAL-GP, AKAL-GR, AKAL-H, AKAL-I, AKAL-J, AKAL-J4, AKAL-L, AKAL-M, AKAL-N, AKAL-P, AKAL-R, AKAL-S, AKAL-TI, AKAL-TM, AKAL-TQ, AYATSIL-A, AYIN-A, BACAB-A, BALAM-TC, BALAM-TS, BATAB-A, BATAB-L4, CAAN-A, CAAN-TA, CAAN-TC, CAMATL-A, CHUC-A, CHUHUK-A, EK-A, EK-T, HOMOL-A, IXTAL-A, IXTAL-B, IXTOC-A, KU-A, KU-AI, KU-C, KU-F, KU-G, KU-H, KU-M, KU-P, KU-S, KUIL-A, KUIL-B, KUTZ-TA, MALOOB-A, MALOOB-B, MALOOB-C, MALOOB-D, MALOOB-I, MANIK-A, MAY-A, MAY-B, MAY-C, NOHOCH-A, NOHOCH-A ENLACE, OCH-TA, ONEL-A, POL-A, POL-D, POL-P, POL-TF, PP-KU-A, PP-MALOOB-A, PP-MALOOB-D, PP-TEKEL-A, SIHIL-A, SINAN-D, TARATUNICH-TE, TARATUNICH-TF, TSIMIN-A, TSIMIN-C, TUM-A, TUMUT-A, UECH-A, UECH-TB, XANAB-A, XUX-A, ZAAP-C, ZAAP-D, ZAAP-P, ZAAP-S

## Instalaciones identificadas (35)
Batería Alazan, Batería Arenque, Batería Potrero, Batería Potrero Llano-18, Batería Potrero Llano-4, Batería Temapache Entronque Oleoducto, Batería Temapache-123 Temapache, Batería Temapache-126 Temapache, Batería Temapache-210 Temapache, Batería Tierra, Batería Tierra Blanca, Batería Tierra Chapopote Blan, Centro de Proceso Plataforma Abkatun-A, Centro de Proceso Plataforma Abkatun-D, Centro de Proceso Plataforma Akal-B, Centro de Proceso Plataforma Akal-C, Centro de Proceso Plataforma Akal-G, Centro de Proceso Plataforma Akal-J, Centro de Proceso Plataforma Akal-L, Centro de Proceso Plataforma Cayo Arcas, Centro de Proceso Plataforma Eco-1 19, Centro de Proceso Plataforma Ek-A, Centro de Proceso Plataforma Enlace Litoral, Centro de Proceso Plataforma Ixtoc-A, Centro de Proceso Plataforma Ku-A, Centro de Proceso Plataforma Ku-H, Centro de Proceso Plataforma Ku-M, Centro de Proceso Plataforma Ku-S, Centro de Proceso Plataforma Nohoch-A, Centro de Proceso Plataforma Pol-A, Centro de Proceso Plataforma Rebombeo Habitacional, Centro de Proceso Plataforma Zaap-C, Estación de Recolección Nejo, Estación de Recolección Nejo-1, Terminal Marítima Dos Bocas

## Limitaciones conocidas
- **Ductos:** casi no aparecen como texto corrido; vienen en tablas (diámetro, espesor, servicio, origen y destino) que requieren un lector de tablas específico.
- **Plataformas:** solo se validan por el nombre del campo (no hay catálogo público de plataformas). Los nombres con dígitos después de la letra (AKAL-C4, C6…) pueden ser plataformas o claves de equipo; revisar en contexto.
- **Pozos "campo_valido":** el campo existe, pero el pozo no aparece en la producción de septiembre de 2026. Puede estar cerrado o haber un error de OCR en el número.
- **Partidas:** se reconocen en tablas con clave, concepto, unidad y precios. Muchos contratos refieren su catálogo a un anexo económico que no viene en el PDF público, o lo traen como imagen con OCR desordenado. Las cantidades y los importes casi nunca vienen en el catálogo de precios unitarios.
- Todo dato conserva contrato y página de origen para verificarlo en el PDF.
