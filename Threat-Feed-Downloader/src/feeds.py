"""Catálogo de feeds públicos y modelo de metadatos."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Feed:
    """Describe una fuente de inteligencia descargable."""

    name: str
    url: str
    description: str


FEEDS: dict[str, Feed] = {
    "urlhaus": Feed(
        name="urlhaus",
        url="https://urlhaus.abuse.ch/downloads/text/",
        description="URLs maliciosas recientes de URLhaus (abuse.ch).",
    ),
    "feodotracker": Feed(
        name="feodotracker",
        url="https://feodotracker.abuse.ch/downloads/ipblocklist.txt",
        description="Servidores C2 de Feodo Tracker (abuse.ch).",
    ),
}


def get_feed(name: str) -> Feed:
    """Obtiene un feed conocido o indica los nombres disponibles."""
    try:
        return FEEDS[name.lower()]
    except KeyError as exc:
        available = ", ".join(sorted(FEEDS))
        raise ValueError(f"Feed desconocido: {name}. Disponibles: {available}") from exc
