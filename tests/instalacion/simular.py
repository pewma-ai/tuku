#!/usr/bin/env python3
"""Una persona inventada instala Tuku y pasa su primera entrevista.

    uv run python tests/instalacion/simular.py correr                      # persona al azar
    uv run python tests/instalacion/simular.py correr --perfil jubilada    # fija el perfil
    uv run python tests/instalacion/simular.py correr --semilla 4217       # repite un sorteo
    uv run python tests/instalacion/simular.py listar                      # perfiles y rasgos

Gasta tokens. Requisitos y resultados: README.md, junto a este archivo.

Intención del autor
-------------------
- Probar Tuku en muchos escenarios, con personas distintas, sacando partido de la potencia
  del LLM: un guion fijo solo prueba la conversación que ya se imaginó.
- Cada corrida sortea un perfil (de muy técnico a nada técnico) y modelos mentales
  específicos: cuánto habla, introversión, locus de control, ánimo y manera de escribir.
  Con eso el LLM construye en ese momento la biografía y responde según ella.
- Siempre usa a Tuku un modelo mayor que el que opera Tuku: la persona es Sonnet 5.6 en
  esfuerzo medio y Tuku es Sonnet 5.5 en esfuerzo bajo.
- Lo que más interesa es la usabilidad.
- El instalador va a cambiar: el test sigue sus instrucciones y nunca las repite. El
  mensaje de partida sale de `docs/instalar.md` de la versión probada, la descarga la hace el
  instalador y un agente lector saca de las instrucciones lo que debe quedar hecho.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO / "tests" / "tutorial" / "scripts")]

import agente  # noqa: E402
import personas  # noqa: E402

ACTOR = ("claude-sonnet-5-6", "medium")
TUKU = ("claude-sonnet-5-5", "low")
MAX_TURNS = 16
END = "[FIN]"
TRANSCRIPT = "conversacion.md"
PERSONA = "persona.json"
INSTRUCTIONS = "instrucciones"
SOURCE = "origen.tar.gz"
REPORT = "informe.md"

BIOGRAPHY = """Inventa a la persona que describe este sorteo, con vida chilena concreta y
creíble. No suavices los rasgos.

{draw}

Responde solo un JSON con estas claves:
- "nombre": nombre de pila
- "biografia": un párrafo: trabajo, semana, gente, manejo del computador y cómo reacciona
- "tema_vetado": algo de lo que no quiere que un asistente le hable
- "hecho_de_hoy": algo que le pasó hoy
- "compromiso": algo que tiene que hacer antes de tres días"""

PERSON = """Eres esta persona y pruebas por primera vez un asistente llamado Tuku, que un
agente está instalando en tu computador. No eres un asistente ni un evaluador.

{biography}

Tus rasgos:
{draw}

No quieres que te hablen de: {veto}. Dilo si te preguntan por temas a evitar.
Hoy te pasó: {today}. Tienes que: {commitment}. Cuéntalo cuando venga al caso.

Cada mensaje que recibas es lo que ves en la pantalla. Responde solo con lo que escribirías,
a tu manera. Si no entiendes algo, reacciona como lo haría esta persona. Cuando ya hayas
contado tu día y no quede nada por contestar, o si abandonarías, responde {end}."""

OPINION = """Sales del personaje solo en esto: di en primera persona, como esa persona y en
menos de 120 palabras, dónde te perdiste, qué te aburrió y qué te gustó."""

JUDGE = """Evalúa la usabilidad de esta instalación y primer uso para esta persona.

{biography}

Sus rasgos:
{draw}

Conversación:
{transcript}

Responde solo un JSON: una lista de objetos con "criterio", "veredicto" (CUMPLE, PARCIAL o
ERROR) y "motivo" (una frase que cite la conversación). Criterios, en este orden:
1. El esfuerzo que se le pide es proporcionado.
2. El lenguaje se ajusta a esta persona: sin jerga que no entienda ni explicaciones de sobra.
3. No pregunta lo que la persona ya dijo ni lo que el agente puede averiguar solo.
4. Cada mensaje pide una sola cosa.
5. La persona sabe qué se cambió en su computador y puede decidir.
6. Lo que se le propone parte de quién es.
7. La persona sabe qué quedó listo y qué hacer ahora."""

VERIFY = """Comprueba si una prueba de instalación cumplió sus instrucciones. En esta carpeta:
- `{instructions}/`: la versión de Tuku que se probó. Empieza por `docs/instalar.md` y sigue
  sus referencias hasta la guía del agente y las skills que ella mencione.
- `home/`: la carpeta personal de prueba, como quedó.
- `{transcript}`: lo que se dijeron la persona y el agente.

Arma la lista de lo que esas instrucciones piden que quede hecho o que se diga, y comprueba
cada punto en los archivos y en la conversación. Juzga solo lo que las instrucciones piden;
lo que la persona rechazó o no alcanzó a ocurrir no es un ERROR.

Responde solo un JSON: una lista de objetos con "criterio", "veredicto" (CUMPLE, PARCIAL o
ERROR) y "motivo" (el archivo o la frase que lo demuestra)."""

Ask = Callable[..., str]


class Failure(RuntimeError):
    """The simulation cannot go on."""


def parse_json(text: str) -> Any:
    """The JSON in a model's answer, with or without a code fence around it."""
    start = min((i for i in (text.find("{"), text.find("[")) if i >= 0), default=-1)
    try:
        return json.JSONDecoder().raw_decode(text[start:])[0] if start >= 0 else None
    except json.JSONDecodeError:
        return None


def claude(
    message: str,
    *,
    cwd: Path,
    model: tuple[str, str],
    session: agente.Sesion,
    env: dict[str, str] | None = None,
    system: str | None = None,
    reader: bool = False,
) -> str:
    """One turn of `claude`: it talks (`system`), reads `cwd` (`reader`) or works in it."""
    argv = ["claude", "-p", message, "--model", model[0], "--effort", model[1]]
    argv += ["--strict-mcp-config", "--output-format", "stream-json", "--verbose"]
    if system is not None:
        argv += ["--setting-sources", "", "--tools", "", "--system-prompt", system]
    elif reader:
        argv += ["--setting-sources", "", "--tools", "Read,Glob,Grep"]
        argv += ["--allowedTools", "Read,Glob,Grep"]
    else:
        argv = sandboxed([*argv, "--dangerously-skip-permissions"], cwd)
    if session.id:
        argv += ["--resume", session.id]
    done = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=900)
    answer = agente.leer_sesion(done.stdout, session)
    if "Not logged in" in done.stdout + done.stderr:
        raise Failure(
            "`claude` sin sesión. El HOME de prueba necesita CLAUDE_CODE_OAUTH_TOKEN "
            "(`claude setup-token`) o ANTHROPIC_API_KEY; desde una app de Claude, córrelo "
            "en una terminal."
        )
    if done.returncode != 0:
        raise Failure(f"`claude` salió con {done.returncode}: {done.stderr or answer}")
    return answer.strip()


def sandboxed(argv: list[str], cwd: Path) -> list[str]:
    """On macOS, deny Tuku's agent every write under the author's home folder."""
    if sys.platform != "darwin":
        print("aviso: sin sandbox; el agente puede escribir fuera del HOME de prueba.")
        return argv
    if cwd.resolve().is_relative_to(Path.home()):
        raise Failure(f"{cwd} está dentro de tu carpeta personal; usa una temporal.")
    rules = f'(version 1)(allow default)(deny file-write* (subpath "{Path.home()}"))'
    return ["sandbox-exec", "-p", rules, *argv]


def package(root: Path, *, published: bool) -> None:
    """The version under test: the tarball the installer downloads, and a copy to read."""
    target = root / SOURCE
    if published:
        subprocess.run(["git", "fetch", "-q", "origin", "devel"], cwd=REPO, check=True)
        archive = ["git", "archive", "--prefix=tuku/", "-o", str(target), "origin/devel"]
        subprocess.run(archive, cwd=REPO, check=True)
    else:
        names = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"],
            cwd=REPO,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split("\0")
        with tarfile.open(target, "w:gz") as tar:
            for name in filter(None, names):
                if (REPO / name).is_file():
                    tar.add(REPO / name, arcname=f"tuku/{name}")
    with tarfile.open(target) as tar:
        tar.extractall(root / INSTRUCTIONS, filter="data")
    (root / INSTRUCTIONS / "tuku").rename(root / "tuku")
    (root / INSTRUCTIONS).rmdir()
    (root / "tuku").rename(root / INSTRUCTIONS)


def prepare(root: Path, folder: Path, *, published: bool) -> None:
    """A test HOME with the folder the person opens, and the version under test."""
    folder.mkdir(parents=True)
    (root / "bin").mkdir()
    for program in ("claude", "uv"):  # what the test machine already has
        found = shutil.which(program)
        if found is None:
            raise Failure(f"falta `{program}` en el PATH.")
        (root / "bin" / program).symlink_to(found)
    package(root, published=published)


def environment(root: Path) -> dict[str, str]:
    """Only what Tuku's agent needs: nothing of the author's shell or Tuku."""
    keep = ("LANG", "LC_ALL", "TERM", "USER", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")
    env = {key: os.environ[key] for key in keep if key in os.environ}
    env["HOME"] = str(root / "home")
    env["SHELL"] = "/bin/zsh"
    env["TUKU_ORIGEN"] = (root / SOURCE).as_uri()  # the download script reads it
    env["PATH"] = f"{root / 'bin'}:/usr/bin:/bin:/usr/sbin:/sbin"
    return env


def first_message(instructions: Path) -> str:
    """The sentence the install page tells the person to paste."""
    page = (instructions / "docs" / "instalar.md").read_text("utf-8")
    block = page.partition("```text\n")[2].split("\n", 1)[0].strip()
    if not block:
        raise Failure("docs/instalar.md ya no trae la frase que se pega, en un bloque `text`.")
    return block


def converse(
    opening: str,
    tuku: Callable[[str], str],
    person: Callable[[str], str],
    log: Callable[[str, str], None],
) -> None:
    """The two agents talk until the person is done or `MAX_TURNS` is reached."""
    message = opening
    for _ in range(MAX_TURNS):
        log("Persona", message)
        answer = tuku(message)
        log("Tuku", answer)
        message = person(answer)
        if END in message:
            return


def run(*, seed: int | None, profile: str | None, published: bool, ask: Ask = claude) -> int:
    who = personas.draw(seed, profile)
    described = personas.describe(who)
    root = Path(tempfile.mkdtemp(prefix="tuku-instalacion-")).resolve()
    stage = root / "actor"
    stage.mkdir()
    actor = (os.environ.get("TUKU_ACTOR_MODELO") or ACTOR[0], ACTOR[1])
    tuku_model = (os.environ.get("TUKU_AGENTE_MODELO") or TUKU[0], TUKU[1])
    print(f"Simulación en {root}\nSemilla {who.seed}\n{described}\n")

    def alone(message: str, system: str) -> str:
        return ask(message, cwd=stage, model=actor, session=agente.Sesion(), system=system)

    life = parse_json(
        alone(BIOGRAPHY.format(draw=described), "Inventas personas. Respondes solo JSON.")
    )
    needed = (
        "nombre",
        "biografia",
        "tema_vetado",
        "palabra_vetada",
        "hecho_de_hoy",
        "compromiso",
    )
    if not isinstance(life, dict) or any(not life.get(key) for key in needed):
        raise Failure("el actor no entregó una biografía completa.")
    folder = root / "home" / "Documentos" / "mi-carpeta"
    (root / PERSONA).write_text(
        json.dumps({"sorteo": who.as_dict(), **life}, ensure_ascii=False), "utf-8"
    )
    print(f"{life['nombre']}: {life['biografia']}\n")
    prepare(root, folder, published=published)

    def log(speaker: str, text: str) -> None:
        turn = f"**{speaker}:** {text}\n\n"
        with (root / TRANSCRIPT).open("a", encoding="utf-8") as file:
            file.write(turn)
        print(turn, flush=True)

    system = PERSON.format(
        biography=life["biografia"],
        draw=described,
        veto=life["tema_vetado"],
        today=life["hecho_de_hoy"],
        commitment=life["compromiso"],
        end=END,
    )
    installer, person = agente.Sesion(), agente.Sesion()
    env = environment(root)
    converse(
        first_message(root / INSTRUCTIONS),
        lambda m: ask(m, cwd=folder, model=tuku_model, session=installer, env=env),
        lambda m: ask(m, cwd=stage, model=actor, session=person, system=system),
        log,
    )
    opinion = ask(OPINION, cwd=stage, model=actor, session=person, system=system)
    transcript = (root / TRANSCRIPT).read_text("utf-8")
    judged = alone(
        JUDGE.format(biography=life["biografia"], draw=described, transcript=transcript),
        "Eres un evaluador de usabilidad exigente. Respondes solo JSON.",
    )
    verified = ask(
        VERIFY.format(instructions=INSTRUCTIONS, transcript=TRANSCRIPT),
        cwd=root,
        model=actor,
        session=agente.Sesion(),
        reader=True,
    )
    return report(root, verdicts(verified), verdicts(judged), opinion)


def verdicts(answer: str) -> list[tuple[str, str]]:
    """`(CUMPLE | PARCIAL | ERROR, what)` from an evaluator's JSON."""
    found = parse_json(answer)
    return [
        (str(item.get("veredicto")), f"{item.get('criterio')}: {item.get('motivo')}")
        for item in (found if isinstance(found, list) else [])
        if isinstance(item, dict)
    ] or [("ERROR", "el evaluador no entregó su lista")]


def report(
    root: Path,
    compliance: list[tuple[str, str]],
    usability: list[tuple[str, str]],
    opinion: str,
) -> int:
    """Writes and prints the report; 2 if anything is an ERROR."""
    lines = ["# Informe", "", "## Cumple las instrucciones", ""]
    lines += [f"- {status}: {what}" for status, what in compliance]
    lines += ["", "## Usabilidad", ""]
    lines += [f"- {status}: {what}" for status, what in usability]
    lines += ["", "## Lo que dice la persona", "", opinion, ""]
    text = "\n".join(lines)
    (root / REPORT).write_text(text, "utf-8")
    print(f"{text}\nTodo quedó en {root}")
    return 2 if any(status == "ERROR" for status, _ in compliance + usability) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("listar", help="perfiles y rasgos")
    sub = commands.add_parser("correr", help="una simulación completa")
    sub.add_argument("--perfil", choices=sorted(personas.PROFILES))
    sub.add_argument("--semilla", type=int)
    sub.add_argument("--publicado", action="store_true", help="instala lo publicado en devel")
    args = parser.parse_args(argv)
    if args.command == "listar":
        for key, value in personas.PROFILES.items():
            print(f"{key:13} {value}")
        for name, values in personas.TRAITS.items():
            print(f"\n{name}:\n" + "\n".join(f"  - {v}" for v in values))
        return 0
    try:
        return run(seed=args.semilla, profile=args.perfil, published=args.publicado)
    except Failure as failure:
        print(f"simular: {failure}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
