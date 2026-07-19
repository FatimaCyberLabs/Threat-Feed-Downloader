"""Validación, clasificación y normalización de IOCs."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import asdict, dataclass
from typing import Any
from urllib.parse import urlparse


DOMAIN_RE = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+[a-z]{2,63}$", re.I)
HASH_LENGTHS = {32: "md5", 40: "sha1", 64: "sha256", 128: "sha512"}


@dataclass(frozen=True, slots=True)
class Indicator:
    """IOC normalizado y exportable."""

    value: str
    ioc_type: str
    source: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def normalize(value: str, source: str) -> Indicator | None:
    """Clasifica un valor; devuelve ``None`` si no es un IOC admitido."""
    candidate = str(value).strip()
    if not candidate or candidate.startswith("#"):
        return None
    try:
        address = ipaddress.ip_address(candidate)
        if address.version == 4:
            return Indicator(str(address), "ipv4", source)
    except ValueError:
        pass
    parsed = urlparse(candidate)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return Indicator(candidate, "url", source)
    lowered = candidate.lower().rstrip(".")
    if DOMAIN_RE.fullmatch(lowered):
        return Indicator(lowered, "domain", source)
    ioc_type = HASH_LENGTHS.get(len(candidate))
    if ioc_type and all(char in "0123456789abcdefABCDEF" for char in candidate):
        return Indicator(candidate.lower(), ioc_type, source)
    return None


def deduplicate(indicators: list[Indicator]) -> tuple[list[Indicator], int]:
    """Elimina duplicados por tipo y valor conservando el primer origen."""
    unique: list[Indicator] = []
    seen: set[tuple[str, str]] = set()
    for indicator in indicators:
        key = (indicator.ioc_type, indicator.value)
        if key not in seen:
            seen.add(key)
            unique.append(indicator)
    return unique, len(indicators) - len(unique)
