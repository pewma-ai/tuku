# Reglas de `reportes/`

Cada reporte vive en `reportes/<tipo>/`. Suelto en esta carpeta solo está este archivo.

| Tipo | Archivo | Quién lo escribe |
| --- | --- | --- |
| `bitacoras/` | `AAAA.md` | solo `tuku`, desde `AHORA.md`; es de solo lectura |
| `periodos/` | `AAAA-MM-DD_AAAA-MM-DD_<período>.md` | `tuku agents plan` abre el plan y el REPORTERO completa el reporte |
| `radar/` | `AAAA-MM-DD-radar.md` | el ESTRATEGA, cada 2 días (skill `radar`) |

Un tipo nuevo estrena su carpeta y nombra cada archivo por las fechas que cubre: `mom/2026-12-17_2026-12-22_turno.md`, `meses/AAAA-MM.md`, `trimestres/AAAA-T1.md`, `anuales/AAAA.md`. Todo reporte lleva `type: Report` en su front matter; las bitácoras, `type: Logbook`.
