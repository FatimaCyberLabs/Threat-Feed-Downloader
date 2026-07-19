# Arquitectura

El flujo es modular: `feeds.py` mantiene las fuentes; `downloader.py` obtiene contenido con timeout y reintentos; `parser.py` detecta formatos y extrae candidatos; `normalizer.py` valida, clasifica y deduplica; `exporter.py` genera JSON o CSV; y `cli.py` orquesta la operación.

La implementación usa exclusivamente `urllib` de la biblioteca estándar para descargas. Cada petición establece un User-Agent, timeout y backoff exponencial. Los errores generan códigos de salida no nulos y logs explícitos.
