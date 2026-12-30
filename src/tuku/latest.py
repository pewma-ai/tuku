"""`tuku update`: get the newest Tuku and let it update the vault one is standing in.

The package is downloaded to `~/.tuku/descarga/` and it is its code, not the vault's,
that compares and applies (`python -m tuku.update`), with its own guide beside it.
`--apply` uses the download the comparison was made with, so what is applied is what
the person approved, and then removes it.

The origin is `--from`, else `TUKU_ORIGEN`, else the branch `update_channel` names in
the vault's book, else `main`.

**Qué lee y escribe:** baja el repositorio a `~/.tuku/descarga/`; en el vault escribe
solo lo que escribe `tuku.update` con `--apply`.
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

from tuku import config
from tuku.init import tuku_home
from tuku.resultado import Resultado

#: A branch of the published repository. The installer downloads `main`, and
#: `TUKU_ORIGEN` replaces the origin in both.
BRANCH = "https://github.com/pewma-ai/tuku/archive/refs/heads/{}.tar.gz"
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
    `.tar.gz`; without it, `TUKU_ORIGEN` or the vault's channel.
    """
    vault = vault.expanduser().resolve()
    local = Path(source).expanduser() if source else None
    said: list[str] = []
    # Which vault the download was compared for: channels differ between vaults.
    compared_for = tuku_home() / "descarga.vault"
    if local is not None and local.is_dir():
        package = local.resolve()
    else:
        package = tuku_home() / "descarga"
        if apply and source is None and package.is_dir():
            other = compared_for.read_text("utf-8") if compared_for.is_file() else str(vault)
            if other != str(vault):
                return Resultado(
                    False,
                    f"la descarga de {package} se comparó para {other}: corre "
                    "`tuku update` sin `--apply` en este vault y revisa la diferencia.",
                )
        else:
            origin = source or os.environ.get("TUKU_ORIGEN")
            if not origin:
                try:
                    channel = config.update_channel(vault)
                except config.ValoresInvalidos as error:
                    return Resultado(False, f"{config.LIBRO}: {error}")
                origin = BRANCH.format(channel)
                if channel != config.UPDATE_CHANNELS[0]:
                    said = [f"Canal `{channel}`, según `update_channel` del libro."]
            try:
                download(origin, package)
            except (OSError, ValueError, tarfile.TarError) as error:
                return Resultado(False, f"no se pudo bajar Tuku de {origin}: {error}")
            compared_for.write_text(str(vault), "utf-8")

    command = ["uv", "run", "--quiet", "--project", str(package)]
    command += ["python", "-m", "tuku.update", str(vault)]
    env = {k: v for k, v in os.environ.items() if k not in _OF_THE_VAULT}
    done = subprocess.run(
        [*command, "--apply"] if apply else command,
        env=env,
        capture_output=True,
        text=True,
    )
    if done.returncode != 0:
        return Resultado(False, (done.stderr or done.stdout).strip())

    lines = [*said, done.stdout.strip()]
    guide = package / GUIDE
    if apply and package == tuku_home() / "descarga":
        # Once applied, the vault carries the new guide and the download is dead weight.
        shutil.rmtree(package, ignore_errors=True)
        compared_for.unlink(missing_ok=True)
        guide = vault / "tuku" / GUIDE
    if "ya está en la versión" not in done.stdout:
        repeat = f" --from {package}" if local is not None and local.is_dir() else ""
        step = (
            "sigue desde «Fusionar»: resuelve lo que diga `fusionar`, deja `tuku doctor` sin "
            "errores nuevos, comprueba con `tuku agents pulse --check` que el pulse sigue "
            "funcionando, corre `tuku context` otra vez, informa en tres líneas y pide abrir "
            "una sesión nueva."
            if apply
            else "dile al usuario en pocas líneas qué cambia y espera su sí antes de "
            f"`tuku update --apply{repeat}`."
        )
        lines.append(f"Lee la guía de la versión nueva, {guide}. Después {step}")
    return Resultado(True, "\n".join(lines))
