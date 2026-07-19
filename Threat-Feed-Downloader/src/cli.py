"""Interfaz de línea de comandos de Threat-Feed-Downloader."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .downloader import DownloadError, Downloader
from .exporter import export_csv, export_json
from .feeds import FEEDS, get_feed
from .normalizer import Indicator, deduplicate, normalize
from .parser import detect_format, parse


def build_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos del programa."""
    parser = argparse.ArgumentParser(prog="threat-feed", description="Descarga y normaliza feeds públicos de amenazas.")
    parser.add_argument("--output-dir", type=Path, default=Path("feeds"), help="Directorio de resultados")
    parser.add_argument("--verbose", action="store_true", help="Activa logging detallado")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("update", help="Descarga todos los feeds conocidos")
    download = commands.add_parser("download", help="Descarga un feed conocido")
    download.add_argument("feed", choices=sorted(FEEDS))
    export = commands.add_parser("export", help="Exporta el último resultado almacenado")
    export.add_argument("file", type=Path)
    commands.add_parser("stats", help="Muestra estadísticas del último resultado")
    return parser


def _result_path(directory: Path) -> Path:
    return directory / "normalized.json"


def _collect(names: list[str]) -> tuple[list[Indicator], int]:
    downloader = Downloader()
    raw: list[Indicator] = []
    for name in names:
        feed = get_feed(name)
        content = downloader.fetch(feed.url)
        candidates = parse(content, detect_format(content, feed.url))
        raw.extend(item for value in candidates if (item := normalize(value, feed.name)))
    return deduplicate(raw)


def _statistics(indicators: list[Indicator], duplicates: int) -> dict[str, object]:
    by_type: dict[str, int] = {}
    sources: dict[str, int] = {}
    for item in indicators:
        by_type[item.ioc_type] = by_type.get(item.ioc_type, 0) + 1
        sources[item.source] = sources.get(item.source, 0) + 1
    return {"total_iocs": len(indicators), "by_type": by_type, "duplicates_removed": duplicates, "by_source": sources}


def run(argv: list[str] | None = None) -> int:
    """Ejecuta la CLI y devuelve un código de salida."""
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    result_file = _result_path(args.output_dir)
    try:
        if args.command in {"download", "update"}:
            names = [args.feed] if args.command == "download" else list(FEEDS)
            indicators, duplicates = _collect(names)
            export_json(indicators, result_file)
            print(f"Guardados {len(indicators)} IOCs en {result_file}. Duplicados eliminados: {duplicates}.")
            return 0
        if not result_file.exists():
            print("No hay resultados previos. Ejecute 'download' o 'update' primero.", file=sys.stderr)
            return 1
        import json
        records = json.loads(result_file.read_text(encoding="utf-8"))
        indicators = [Indicator(**record) for record in records]
        if args.command == "export":
            exporter = export_csv if args.file.suffix.lower() == ".csv" else export_json
            exporter(indicators, args.file)
            print(f"Exportados {len(indicators)} IOCs a {args.file}.")
        else:
            print(json.dumps(_statistics(indicators, 0), indent=2))
        return 0
    except (DownloadError, OSError, ValueError) as exc:
        logging.error("%s", exc)
        return 2
