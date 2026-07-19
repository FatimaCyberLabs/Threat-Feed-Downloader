# Threat-Feed-Downloader

CLI profesional para descargar, validar, normalizar y exportar feeds públicos de inteligencia de amenazas. Diseñado como proyecto de portfolio para SOC, Blue Team, Threat Intelligence y DFIR Junior.

## Capacidades

- Descarga HTTP(S) con reintentos y backoff exponencial.
- Fuentes públicas extensibles: URLhaus y Feodo Tracker.
- Detección y parsing de TXT, CSV y JSON.
- Normalización de IPv4, dominios, URLs y hashes.
- Eliminación de duplicados, exportación JSON/CSV y estadísticas.
- Logging, excepciones controladas y pruebas pytest.

## Instalación

Requiere Python 3.10 o superior. Clone el repositorio y ejecute `python -m pip install -e .`. Para desarrollo: `python -m pip install -e ".[dev]"`.

## Uso

`threat-feed download urlhaus` descarga una fuente concreta.

`threat-feed update` procesa todas las fuentes conocidas.

`threat-feed stats` muestra los datos del último resultado.

`threat-feed export feeds.json` o `threat-feed export feeds.csv` exporta el resultado.

Use `threat-feed --output-dir data --verbose update` para elegir ubicación y activar logs detallados. Los resultados normalizados se guardan en `feeds/normalized.json` por defecto.

## Seguridad y uso responsable

Las fuentes públicas pueden contener falsos positivos, datos obsoletos o condiciones de uso específicas. Valide el contexto y las políticas de la organización antes de bloquear o distribuir indicadores. La herramienta no ejecuta acciones de respuesta ni envía datos a terceros.

## Pruebas

Ejecute `python -m pytest`.

## Licencia

MIT © 2026 FatimaCyberLabs. Consulte [LICENSE](LICENSE).
