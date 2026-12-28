"""Who tries Tuku: profiles and traits drawn at random. The actor writes the biography."""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass

PROFILES = {
    "pyme": "dueña de una pyme, 50 años",
    "jefe": "jefe de software senior, 60 años",
    "senior": "desarrollador senior, unos 40 años",
    "junior": "desarrollador junior, 25 años, recién titulado",
    "letras": "estudiante universitario de Letras",
    "faena": "supervisor de faena minera, con turnos 7x7",
    "jubilada": "jubilada de 70 años",
    "electricista": "electricista independiente, que dicta por el teléfono o el micrófono",
}

TRAITS = {
    "cuanto_habla": [
        "responde con monosílabos o frases mínimas",
        "responde lo justo",
        "se va por las ramas y cuenta más de lo que le preguntan",
    ],
    "temperamento": ["introvertido", "extrovertido"],
    "control": [
        "locus de control interno: decide por su cuenta y cambia lo que le proponen",
        "acepta casi cualquier sugerencia sin mirarla",
        "desconfía, pregunta qué significa cada cosa y no acepta lo que no entiende",
    ],
    "animo": ["tiene apuro", "tiene curiosidad", "es escéptico y cree que no le va a servir"],
    "escritura": [
        "escribe con cuidado",
        "escribe rápido, sin tildes y con errores",
        "dicta: frases largas, cortadas, con autocorrecciones y alguna palabra mal entendida",
    ],
}


@dataclass(frozen=True)
class Draw:
    """What chance decided for one run; `seed` repeats it."""

    seed: int
    profile: str
    traits: dict[str, str]

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def draw(seed: int | None = None, profile: str | None = None) -> Draw:
    """A profile and one value per trait. The same seed gives the same draw."""
    seed = random.randrange(1_000_000) if seed is None else seed
    chance = random.Random(seed)
    drawn_profile = chance.choice(sorted(PROFILES))
    traits = {name: chance.choice(values) for name, values in TRAITS.items()}
    return Draw(seed, profile or drawn_profile, traits)


def describe(who: Draw) -> str:
    lines = [f"- perfil: {PROFILES[who.profile]}"]
    lines += [f"- {name.replace('_', ' ')}: {value}" for name, value in who.traits.items()]
    return "\n".join(lines)
