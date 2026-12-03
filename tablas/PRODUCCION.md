# Producción mensual por pozo (SENER)

Generado con `scripts/serie_produccion_pozo.py` a partir de 9 archivo(s) de `catalogos/sener/produccion_pozo/`.

- **Meses:** 2026-01 a 2026-10 (10 meses)
- **Pozos distintos:** 7,773 · con dato en todos los meses: 4,910
- **Filas:** 64,606 en `tablas/produccion_pozo_mensual.csv.gz` (pozo, mes y título; un pozo puede reportar bajo dos títulos en el mismo mes)

| Mes | Pozos | Petróleo (bls) | Condensado (bls) | Agua (bls) | Gas asociado (MMpc) | Gas no asociado (MMpc) | Archivo |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026-01 | 6,487 | 45,518,948 | 8,790,957 | 14,432,997 | 82,133 | 68,180 | `DGMPB_produccion_nacional_ene_feb.csv` |
| 2026-02 | 6,596 | 41,073,167 | 7,828,054 | 12,856,753 | 73,355 | 62,051 | `DGMPB_produccion_nacional_ene_feb.csv` |
| 2026-03 | 6,607 | 45,063,511 | 9,034,060 | 14,338,300 | 80,555 | 70,749 | `01_DGMPB_produccion_nacional_mar26.csv` |
| 2026-04 | 6,570 | 43,841,278 | 8,627,126 | 13,714,039 | 78,040 | 69,273 | `dgmpb_produccion_nacional_abr.csv` |
| 2026-05 | 6,418 | 45,451,662 | 9,140,432 | 14,582,630 | 80,526 | 73,333 | `dgmpb_produccion_nacional_may.csv` |
| 2026-06 | 6,396 | 44,259,610 | 8,862,778 | 14,027,957 | 77,893 | 71,579 | `dgmpb_produccion_nacional_jun.csv` |
| 2026-07 | 6,337 | 45,389,831 | 9,513,059 | 15,053,584 | 80,379 | 75,187 | `dgmpb_produccion_nacional_jul.csv` |
| 2026-08 | 6,272 | 44,258,485 | 9,333,966 | 14,957,629 | 80,359 | 74,723 | `dgmpb_produccion_nacional_ago.csv` |
| 2026-09 | 6,243 | 42,006,982 | 9,153,958 | 14,523,794 | 78,059 | 74,348 | `dgmpb_produccion_nacional_sep.csv` |
| 2026-10 | 6,285 | 44,391,644 | 9,508,863 | 15,573,987 | 81,106 | 76,704 | `dgmpb_produccion_nacional.csv` |

## Avisos

- `dgmpb_produccion_nacional_may.csv`: NAGUIN-1 en 2026-05 (ADM-E-0011-MADREFIL-BELLOTA) trae dos renglones con cifras distintas; se suman
