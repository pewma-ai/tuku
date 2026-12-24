"""`tuku doctor link` y `tuku fix link` sobre un vault mínimo en disco."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import pytest

from tuku import doctor, fix, init

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent


def _vault(tmp_path: Path, archivos: dict[str, str]) -> Path:
    for rel, texto in archivos.items():
        ruta = tmp_path / rel
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")
    return tmp_path


def test_doctor_link_reporta_wikilinks_y_rotos_e_ignora_transclusiones_y_codigo(
    tmp_path: Path,
) -> None:
    assert doctor.revisar_links(init.init(tmp_path / "v", home=RAIZ_REPO)).sano

    wiki = doctor.revisar_links(
        _vault(
            tmp_path / "a", {"AHORA.md": "- 09:00 - [[x]] algo\n", "ambitos/x/x.md": "# x\n"}
        )
    )
    assert not wiki.sano
    assert "AHORA.md:1" in wiki.salida and "tuku fix link" in wiki.salida

    roto = doctor.revisar_links(
        _vault(tmp_path / "b", {"AHORA.md": "ver [x](ambitos/x/x.md)\n"})
    )
    assert not roto.sano and "no existe" in roto.salida

    ignora = {"AHORA.md": "![[otro.md#^a]] `[[b]]`\n```\n[[c]]\n```\n"}
    assert doctor.revisar_links(_vault(tmp_path / "c", ignora)).sano

    v = _vault(tmp_path / "d", {"AHORA.md": "sin links\n"})
    r = doctor.revisar_vault(v, tema="link")
    assert r.ok and r.mensaje == "doctor link: sin hallazgos."
    detallado = doctor.revisar_vault(v, tema="link", verbose=True)
    assert "link: sin wikilinks ni links rotos." in detallado.mensaje


def test_fix_convierte_conserva_la_fecha_y_es_idempotente(tmp_path: Path) -> None:
    v = _vault(
        tmp_path,
        {"AHORA.md": "- 09:00 - [[x]] algo\n", "ambitos/x/x.md": "# x\n![[../P.md#^x]]\n"},
    )
    ahora = v / "AHORA.md"
    os.utime(ahora, ns=(1_000_000_000_000_000_000, 1_000_000_000_000_000_000))
    antes = ahora.stat().st_mtime_ns

    r = fix.fix_link(v)

    assert r.ok, r.mensaje
    assert ahora.read_text(encoding="utf-8") == "- 09:00 - [x](ambitos/x/x.md) algo\n"
    assert ahora.stat().st_mtime_ns == antes
    assert "![[../P.md#^x]]" in (v / "ambitos/x/x.md").read_text(encoding="utf-8")

    segunda = fix.fix_link(v)
    assert segunda.ok and "nada que convertir" in segunda.mensaje
    assert ahora.stat().st_mtime_ns == antes


def test_fix_con_hallazgos_mixtos_aplica_lo_determinista_y_lista_las_decisiones(
    tmp_path: Path,
) -> None:
    v = _vault(
        tmp_path,
        {
            "AHORA.md": "[[x]] y [[fantasma]] y [[doble]] y [roto](no/esta.md)\n",
            "ambitos/x/x.md": "# x\n",
            "a/doble.md": "",
            "b/doble.md": "",
        },
    )
    r = fix.fix_link(v)

    assert not r.ok and not r.error
    assert (v / "AHORA.md").read_text(encoding="utf-8") == (
        "[x](ambitos/x/x.md) y [[fantasma]] y [[doble]] y [roto](no/esta.md)\n"
    )
    assert "3 decisión(es)" in r.mensaje
    assert "[[fantasma]]" in r.mensaje and "ambiguo" in r.mensaje and "no/esta.md" in r.mensaje


def test_fix_alcanza_los_ciclos_cerrados_y_corregir_despacha_por_tema(tmp_path: Path) -> None:
    v = _vault(
        tmp_path, {"reportes/bitacoras/b.md": "- 09:00 - [[x]]\n", "ambitos/x/x.md": "# x\n"}
    )
    assert fix.corregir(v, "link", now=datetime(2026, 8, 5, 9, 0)).ok
    assert (v / "reportes/bitacoras/b.md").read_text(encoding="utf-8") == (
        "- 09:00 - [x](../../ambitos/x/x.md)\n"
    )
    with pytest.raises(KeyError):
        fix.corregir(v, "inexistente", now=datetime(2026, 8, 5, 9, 0))


def test_repair_link_redirige_o_marca_roto_y_conserva_mtime(tmp_path: Path) -> None:
    v = _vault(
        tmp_path,
        {
            "reportes/bitacoras/2026.md": (
                "- [Vieja](../../vieja.md#sec) y [Perdida](../../perdida.md) "
                "y [[fantasma|Fantasma]] y `[no](../../perdida.md)`\n"
            ),
            "notas/nueva.md": "# Nueva\n",
        },
    )
    bita = v / "reportes/bitacoras/2026.md"
    os.utime(bita, (1_700_000_000, 1_700_000_000))

    r1 = fix.repair_link(
        v,
        file_rel="reportes/bitacoras/2026.md",
        target="../../vieja.md#sec",
        to="notas/nueva.md",
    )
    r2 = fix.repair_link(
        v, file_rel="reportes/bitacoras/2026.md", target="../../perdida.md", broken=True
    )
    r3 = fix.repair_link(
        v, file_rel="reportes/bitacoras/2026.md", target="[[fantasma|Fantasma]]", broken=True
    )

    assert r1.ok and r2.ok and r3.ok
    assert int(bita.stat().st_mtime) == 1_700_000_000
    assert bita.read_text(encoding="utf-8") == (
        '- [Vieja](../../notas/nueva.md#sec) y "Perdida" (link roto) '
        'y "Fantasma" (link roto) y `[no](../../perdida.md)`\n'
    )


def test_repair_link_rechaza_destino_inexistente_o_sin_coincidencia(tmp_path: Path) -> None:
    v = _vault(tmp_path, {"AHORA.md": "- [a](roto.md)\n"})
    assert not fix.repair_link(v, file_rel="AHORA.md", target="roto.md", to="no/existe.md").ok
    assert not fix.repair_link(v, file_rel="AHORA.md", target="otro.md", broken=True).ok
    assert not fix.repair_link(v, file_rel="no.md", target="roto.md", broken=True).ok
