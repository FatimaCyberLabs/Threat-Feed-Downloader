"""Cliente HTTP estándar con reintentos y errores explícitos."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


LOGGER = logging.getLogger(__name__)


class DownloadError(RuntimeError):
    """No se pudo recuperar un feed tras los reintentos configurados."""


@dataclass(slots=True)
class Downloader:
    """Descarga contenidos HTTP(S) sin dependencias de terceros."""

    timeout: float = 20.0
    retries: int = 3
    backoff: float = 1.0

    def fetch(self, url: str) -> bytes:
        """Descarga ``url`` aplicando backoff exponencial ante fallos temporales."""
        request = Request(url, headers={"User-Agent": "Threat-Feed-Downloader/1.0 (FatimaCyberLabs)"})
        last_error: Exception | None = None
        for attempt in range(1, self.retries + 1):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    if response.status != 200:
                        raise DownloadError(f"Respuesta HTTP inesperada: {response.status}")
                    return response.read()
            except (HTTPError, URLError, TimeoutError, DownloadError) as exc:
                last_error = exc
                LOGGER.warning("Intento %s/%s fallido para %s: %s", attempt, self.retries, url, exc)
                if attempt < self.retries:
                    time.sleep(self.backoff * (2 ** (attempt - 1)))
        raise DownloadError(f"No se pudo descargar {url}: {last_error}")
