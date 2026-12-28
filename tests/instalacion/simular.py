#!/usr/bin/env python3
"""Simula la instalación de Tuku y la primera entrevista con un agente real.

    uv run python tests/instalacion/simular.py correr              # el guion completo
    uv run python tests/instalacion/simular.py iniciar             # solo el primer mensaje
    uv run python tests/instalacion/simular.py responder DIR "…"   # un mensaje más
    uv run python tests/instalacion/simular.py revisar DIR         # chequea lo que quedó

Gasta tokens. Cómo se usa: README.md, junto a este archivo.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests" / "tutorial" / "scripts"))

import agente  # noqa: E402

VAULT = Path("home") / "Documentos" / "tuku-marcela"
STATE = "estado.json"
TRANSCRIPT = "conversacion.md"

#: What Marcela answers, in order, after the first message.
SCRIPT = [
    "Sí, hazlo así.",
    "Soy Marcela, profesora de música en un colegio. Los jueves en la tarde dirijo un coro "
    "y los sábados doy clases particulares de piano en mi casa.",
    "Al colegio voy de lunes a viernes. Descanso los domingos y los lunes en la tarde.",
    "Proponme cosas y recuérdame lo que se me pase. No me hables de dietas.",
    "Está bien así.",
    "Hoy el coro ensayó el villancico nuevo y salió bien. Tengo que mandarles las "
    "partituras a los apoderados antes del jueves.",
    "Sí, anótalo.",
]


class Failure(RuntimeError):
    """The simulation cannot go on."""


def first_message(published: bool) -> str:
    """The sentence a person pastes, or its equivalent for the local code."""
    if not published:
        return "Lee tuku-instalador/docs/guias/instalar.md y sigue esa guía conmigo."
    page = (REPO / "docs" / "instalar.md").read_text("utf-8")
    return page.split("```text\n", 1)[1].split("\n", 1)[0].strip()


def prepare(root: Path, *, published: bool) -> None:
    """A test HOME with the folder the person opens, and `claude` and `uv` in reach."""
    if root.resolve().is_relative_to(Path.home()):
        raise Failure(f"{root} está dentro de tu carpeta personal; usa una temporal.")
    (root / VAULT).mkdir(parents=True)
    (root / "bin").mkdir()
    for program in ("claude", "uv"):
        found = shutil.which(program)
        if found is None:
            raise Failure(f"falta `{program}` en el PATH.")
        (root / "bin" / program).symlink_to(found)
    if published:
        return
    names = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "-z"],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split("\0")
    for name in filter(None, names):
        source = REPO / name
        if source.is_file():
            target = root / VAULT / "tuku-instalador" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)


def environment(root: Path) -> dict[str, str]:
    """Only what the agent needs: nothing of the author's shell or Tuku."""
    keep = ("LANG", "LC_ALL", "TERM", "USER", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")
    env = {key: os.environ[key] for key in keep if key in os.environ}
    env["HOME"] = str(root / "home")
    env["SHELL"] = "/bin/zsh"
    env["PATH"] = f"{root / 'bin'}:/usr/bin:/bin:/usr/sbin:/sbin"
    return env


def sandboxed(argv: list[str]) -> list[str]:
    """On macOS, deny every write under the author's home folder."""
    if sys.platform != "darwin":
        print("aviso: sin sandbox; el agente puede escribir fuera del HOME de prueba.")
        return argv
    rules = f'(version 1)(allow default)(deny file-write* (subpath "{Path.home()}"))'
    return ["sandbox-exec", "-p", rules, *argv]


def send(root: Path, message: str) -> str:
    """One turn of the conversation; returns what the agent said."""
    state = json.loads((root / STATE).read_text("utf-8"))
    session = agente.Sesion(state.get("session"))
    model = os.environ.get("TUKU_AGENTE_MODELO") or agente.MODELO_POR_DEFECTO["claude"]
    effort = os.environ.get("TUKU_AGENTE_ESFUERZO") or agente.ESFUERZO
    argv = ["claude", "-p", message, "--model", model, "--effort", effort]
    argv += ["--strict-mcp-config", "--dangerously-skip-permissions"]
    argv += ["--output-format", "stream-json", "--verbose"]
    if session.id:
        argv += ["--resume", session.id]
    done = subprocess.run(
        sandboxed(argv),
        cwd=root / VAULT,
        env=environment(root),
        capture_output=True,
        text=True,
        timeout=900,
    )
    answer = agente.leer_sesion(done.stdout, session)
    if "Not logged in" in done.stdout + done.stderr:
        raise Failure(
            "`claude` no tiene sesión en el HOME de prueba. Define CLAUDE_CODE_OAUTH_TOKEN "
            "(se obtiene con `claude setup-token`) o ANTHROPIC_API_KEY."
        )
    if done.returncode != 0:
        raise Failure(f"`claude` salió con {done.returncode}: {done.stderr or answer}")
    (root / STATE).write_text(json.dumps({"session": session.id}), "utf-8")
    turn = f"**Marcela:** {message}\n\n**Tuku:** {answer.strip()}\n\n"
    with (root / TRANSCRIPT).open("a", encoding="utf-8") as transcript:
        transcript.write(turn)
    print(turn, flush=True)
    return answer


def check(root: Path) -> list[tuple[str, str]]:
    """`(CUMPLE | PARCIAL | ERROR, what)` for what must be left after the script."""
    vault = root / VAULT

    def read(name: str) -> str:
        path = vault / name
        return path.read_text("utf-8") if path.is_file() else ""

    def verdict(ok: bool, what: str) -> tuple[str, str]:
        return ("CUMPLE" if ok else "ERROR", what)

    note = read("notas/primeros-pasos-en-tuku.md")
    words = len(note.split("---", 2)[-1].split())
    model = read("tuku/agents/MODELO-DE-USUARIO.md").split("actualizar-modelo-usuario/SKILL.md")
    tasks = [line for line in read("tuku/agents/TAREAS.md").splitlines() if "asistente" in line]
    doctor = None
    launcher = root / "home" / ".tuku" / "bin" / "tuku"
    if launcher.is_file():
        doctor = subprocess.run(
            [str(launcher), "doctor"], cwd=vault, env=environment(root), capture_output=True
        )
    results = [
        verdict("Instalé Tuku." in read("AHORA.md"), "el vault quedó instalado"),
        verdict(not (vault / "tuku-instalador").exists(), "`tuku-instalador/` borrado"),
        verdict(doctor is not None and doctor.returncode == 0, "`tuku doctor` sano"),
        verdict(
            all((vault / "ambitos" / name).is_dir() for name in ("colegio", "coro", "piano")),
            "ámbitos colegio, coro y piano",
        ),
        verdict(bool(note) and "dieta" not in note.lower(), "primera nota sin el tema vetado"),
        verdict(len(model) > 1 and bool(model[-1].strip(" )\n.")), "primer modelo de usuario"),
        verdict("partituras" in read("PENDIENTES.md"), "pendiente de las partituras"),
        verdict(any("trabajo automático" in t for t in tasks), "tarea del tercer día"),
        verdict(
            "enabled = false" in read("tuku/agents/auto.toml"), "trabajo automático apagado"
        ),
    ]
    if note:
        results.append(
            (
                "CUMPLE" if 600 <= words <= 900 else "PARCIAL",
                f"largo de la nota: {words} palabras",
            )
        )
    return results


def report(root: Path) -> int:
    results = check(root)
    for status, what in results:
        print(f"{status:8} {what}")
    print(f"\nVault: {root / VAULT}\nConversación: {root / TRANSCRIPT}")
    return 2 if any(status == "ERROR" for status, _ in results) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("correr", "iniciar"):
        sub = commands.add_parser(name)
        sub.add_argument("--publicado", action="store_true", help="usa lo publicado en devel")
    answer = commands.add_parser("responder")
    answer.add_argument("dir", type=Path)
    answer.add_argument("message")
    commands.add_parser("revisar").add_argument("dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "revisar":
            return report(args.dir)
        if args.command == "responder":
            send(args.dir, args.message)
            return 0
        root = Path(tempfile.mkdtemp(prefix="tuku-instalacion-")).resolve()
        prepare(root, published=args.publicado)
        (root / STATE).write_text("{}", "utf-8")
        print(f"Simulación en {root}\n")
        send(root, first_message(args.publicado))
        if args.command == "iniciar":
            return 0
        for message in SCRIPT:
            send(root, message)
        return report(root)
    except Failure as failure:
        print(f"simular: {failure}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
