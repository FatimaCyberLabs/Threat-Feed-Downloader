"""Punto de entrada del paquete instalable."""

from .cli import run


def main() -> None:
    """Lanza el comando threat-feed."""
    raise SystemExit(run())


if __name__ == "__main__":
    main()
