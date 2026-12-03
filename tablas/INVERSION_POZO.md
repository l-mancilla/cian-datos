# Inversión estimada por pozo (2025)

> **Es una estimación.** Ninguna fuente pública reporta inversión por pozo. Se reparte lo pagado de cada proyecto entre sus pozos en proporción a su producción. Sirve para ordenar y comparar, no como cifra contable.

## Regla

- **Inversión:** pagado por proyecto en la Cuenta Pública 2025 (`inversion_cp.csv`).
- **Producción:** acumulada de 2026-01 a 2026-10 (`produccion_pozo_mensual.csv.gz`), en barriles de petróleo crudo equivalente: petróleo + condensado + gas × 172.4 bpce por MMpc (5,800 pies cúbicos por barril).
- **Desfase:** la inversión es de 2025 y la producción de 2026; no hay inversión por proyecto publicada para 2026 ni producción por pozo anterior a 2026.
- **Pozos de cada proyecto:** los que reportan bajo la asignación del nombre del proyecto, o los de los campos que nombra su descripción (`proyecto_campo.csv`).
- Un pozo que pertenece a varios proyectos (p. ej. un integral y su «Fase II») recibe una parte de cada uno.

## Resultado

| Concepto | Miles de millones de pesos | % |
|---|---:|---:|
| Pagado 2025 (Cuenta Pública) | 174.9 | 100% |
| Repartido a pozos | 134.3 | 77% |
| No asignado a pozos | 40.6 | 23% |

- **Pozos con inversión estimada:** 3,582 · proyectos repartidos: 117

### Lo no asignado, por motivo

| Motivo | Proyectos | Pagado (mmdp) |
|---|---:|---:|
| la descripción no nombra campos | 5 | 20.9 |
| exploración por área, sin campos nombrados | 7 | 17.8 |
| campos ligados sin producción en la serie | 16 | 1.4 |
| equipo, mantenimiento o estudios | 3 | 0.4 |
| área contractual (contrato de exploración y extracción) | 11 | 0.1 |

### Pozos con mayor inversión estimada

| Pozo | Campo | Inversión estimada (mdp) | Producción (miles de bpce) | Pesos por bpce | Proyectos |
|---|---|---:|---:|---:|---|
| ATOYATL-2 | ATOYATL | 2,058.1 | 319.1 | 6,450 | Campo Atoyatl |
| ATOYATL-1DL | ATOYATL | 1,865.6 | 289.2 | 6,450 | Campo Atoyatl |
| TENTOK-2 | TENTOK | 1,864.2 | 886.2 | 2,104 | Campo Tentok |
| POKCHE-103 | POKCHE-NE | 1,823.9 | 817.3 | 2,232 | Campo Pokche NE |
| CHUC-201 | CHUC | 1,529.6 | 631.2 | 2,423 | Integral Chuc | Integral Chuc Fase II |
| TENTOK-4 | TENTOK | 1,516.8 | 721.0 | 2,104 | Campo Tentok |
| CHUC-172 | CHUC | 1,376.5 | 568.1 | 2,423 | Integral Chuc | Integral Chuc Fase II |
| TENTOK-3 | TENTOK | 1,223.1 | 581.4 | 2,104 | Campo Tentok |
| CAMATL-2 | CAMATL | 1,110.8 | 395.3 | 2,810 | Campo Camatl |
| TENTOK-1EXP | TENTOK | 1,065.9 | 506.6 | 2,104 | Campo Tentok |
| TLALKIVAK-4DES | TLALKIVAK | 961.1 | 1,290.3 | 745 | Campo Tlalkivak |
| YAXCHE-37 | YAXCHE | 868.7 | 1,577.6 | 551 | A-0373-2M - Campo Yaxché |
| CHUC-63 | CHUC | 832.3 | 343.5 | 2,423 | Integral Chuc | Integral Chuc Fase II |
| TSIMIN-24 | TSIMIN | 820.0 | 2,460.4 | 333 | Proyecto Tsimin Xux |
| TUPILCO-3005 | TUPILCO PROFUNDO | 697.8 | 2,860.3 | 244 | Campo Tupilco Profundo |

## Límites

- Reparte por producción: los pozos nuevos o en reparación, que concentran la inversión real, reciben poco; los grandes productores, mucho.
- La inversión de exploración, equipos y áreas contractuales no se reparte a pozos productores.
- Los pozos que no producen en la serie no reciben inversión.

## Tablas

- `inversion_pozo_estimada.csv`: pozo × proyecto, con la participación y el monto.
- `inversion_pozo_total.csv`: total por pozo, producción y pesos por barril equivalente.
- `inversion_no_asignada.csv`: proyectos con pagado que no se repartieron, y por qué.
