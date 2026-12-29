"""`tuku update`: get the newest Tuku and let it update the vault one is standing in.

The package is downloaded to `~/.tuku/descarga/` and it is its code, not the vault's,
that compares and applies (`python -m tuku.update`), with its own guide beside it.
`--apply` uses the download the comparison was made with, so what is applied is what
the person approved, and then removes it.

**Qué lee y escribe:** baja el repositorio a `~/.tuku/descarga/`; en el vault escribe
solo lo que escribe `tuku.update` con `--aplicar`.
**A mano:** `instalar/instalar.sh` en una carpeta fuera del vault y
`python -m tuku.update`, como dice la guía de actualizar.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from tuku.init import tuku_home
from tuku.resultado import Resultado

#: The same source the installer downloads; `TUKU_ORIGEN` replaces it in both.
ORIGIN = "https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz"
GUIDE = "docs/guias/actualizar.md"
#: What the launcher sets to run the vault's code; the new package must not see it.
_OF_THE_VAULT = (
    "PYTHONPATH",
    "PYTHONPYCACHEPREFIX",
    "PYTHONSAFEPATH",
    "TUKU_VAULT",
    "UV_PROJECT_ENVIRONMENT",
    "VIRTUAL_ENV",
)


def download(origin: str, target: Path) -> Path:
    """Replace `target` with what is inside the top folder of the `.tar.gz` at `origin`."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        archive_file = Path(tmp) / "tuku.tar.gz"
        with urllib.request.urlopen(origin, timeout=60) as response:
            archive_file.write_bytes(response.read())
        with tarfile.open(archive_file) as tar:
            tar.extractall(Path(tmp) / "content", filter="data")
        (top,) = [p for p in (Path(tmp) / "content").iterdir() if p.is_dir()]
        shutil.rmtree(target, ignore_errors=True)
        top.rename(target)
    return target


def update(vault: Path, *, apply: bool, source: str | None = None) -> Resultado:
    """Compare `vault` with the newest Tuku, or with `apply` update it.

    `source` is a folder with a checkout or an unpacked package, or the URL of a
    `.tar.gz`; without it, `TUKU_ORIGEN` or the published repository.
    """
    vault = vault.expanduser().resolve()
    local = Path(source).expanduser() if source else None
    if local is not None and local.is_dir():
        package = local.resolve()
    else:
        package = tuku_home() / "descarga"
        if not (apply and source is None and package.is_dir()):
            origin = source or os.environ.get("TUKU_ORIGEN") or ORIGIN
            try:
                download(origin, package)
            except (OSError, ValueError, tarfile.TarError) as error:
                return Resultado(False, f"no se pudo bajar Tuku de {origin}: {error}")

    command = ["uv", "run", "--quiet", "--project", str(package)]
    command += ["python", "-m", "tuku.update", str(vault)]
    env = {k: v for k, v in os.environ.items() if k not in _OF_THE_VAULT}
    done = subprocess.run(
        [*command, "--aplicar"] if apply else command,
        env=env,
        capture_output=True,
        text=True,
    )
    if done.returncode != 0:
        return Resultado(False, (done.stderr or done.stdout).strip())

    lines = [done.stdout.strip()]
    guide = package / GUIDE
    if apply and package == tuku_home() / "descarga":
        # Once applied, the vault carries the new guide and the download is dead weight.
        shutil.rmtree(package, ignore_errors=True)
        guide = vault / "tuku" / GUIDE
    if "ya está en la versión" not in done.stdout:
        repeat = f" --from {package}" if local is not None and local.is_dir() else ""
        step = (
            "sigue desde «Fusionar». Falta: aplicar cada cambio de tu plan, adaptar los "
            "archivos del usuario, dejar `tuku doctor` sin errores nuevos, que el crítico "
            "revise el vault y pedir al usuario abrir una sesión nueva."
            if apply
            else "escribe el plan, hazlo revisar por un crítico y espera el sí antes de "
            f"`tuku update --apply{repeat}`."
        )
        lines.append(f"Lee la guía de la versión nueva, {guide}. Después {step}")
    return Resultado(True, "\n".join(lines))
