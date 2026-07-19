"""Exportación de indicadores normalizados a formatos portables."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .normalizer import Indicator


def export_json(indicators: list[Indicator], path: Path) -> None:
    """Escribe indicadores en JSON con codificación UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([item.to_dict() for item in indicators], indent=2) + "\n", encoding="utf-8")


def export_csv(indicators: list[Indicator], path: Path) -> None:
    """Escribe indicadores en CSV con columnas estables."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["value", "ioc_type", "source"])
        writer.writeheader()
        writer.writerows(item.to_dict() for item in indicators)
