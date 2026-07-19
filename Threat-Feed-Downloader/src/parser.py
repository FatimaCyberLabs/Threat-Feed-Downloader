"""Detección de formato y extracción defensiva de valores candidatos."""

from __future__ import annotations

import csv
import io
import json
from typing import Any


def detect_format(content: bytes, hint: str = "") -> str:
    """Detecta JSON, CSV o texto plano usando extensión y contenido."""
    suffix = hint.lower().rsplit(".", 1)[-1] if "." in hint else ""
    if suffix in {"json", "csv", "txt"}:
        return suffix
    stripped = content.lstrip()
    if stripped.startswith((b"{", b"[")):
        return "json"
    first_line = content.decode("utf-8", errors="replace").splitlines()[0:1]
    return "csv" if first_line and "," in first_line[0] else "txt"


def _walk_json(data: Any) -> list[str]:
    if isinstance(data, str):
        return [data]
    if isinstance(data, list):
        return [value for item in data for value in _walk_json(item)]
    if isinstance(data, dict):
        preferred = ("ioc", "indicator", "value", "url", "domain", "ip", "hash")
        values = [data[key] for key in preferred if key in data and isinstance(data[key], str)]
        return values or [value for item in data.values() for value in _walk_json(item)]
    return []


def parse(content: bytes, content_format: str) -> list[str]:
    """Extrae candidatos desde TXT, CSV o JSON sin asumir un esquema único."""
    text = content.decode("utf-8-sig", errors="replace")
    if content_format == "txt":
        return [line.strip().split()[0] for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if content_format == "json":
        return _walk_json(json.loads(text))
    if content_format == "csv":
        rows = csv.DictReader(io.StringIO(text))
        values: list[str] = []
        for row in rows:
            values.extend(_walk_json(row))
        return values
    raise ValueError(f"Formato no soportado: {content_format}")
