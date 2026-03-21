import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.files.base import ContentFile


def buscar_urls_imagenes_producto(query):
    """Obtiene URLs de imagen pequeña y grande desde la API externa."""
    api_key = settings.IMAGE_API_KEY
    if not api_key:
        raise RuntimeError("La API de imágenes no está configurada: falta IMAGE_API_KEY.")

    base_url = settings.IMAGE_API_BASE_URL.rstrip("/")
    endpoint = f"{base_url}/search?query={quote_plus(query)}&per_page=1"
    request = Request(
        endpoint,
        headers={"Authorization": api_key, "Accept": "application/json"},
    )

    try:
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"La API de imágenes respondió con error HTTP {exc.code}.") from exc
    except URLError as exc:
        raise RuntimeError("No fue posible conectar con la API de imágenes.") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("La API de imágenes devolvió una respuesta no válida (JSON).") from exc

    try:
        primera_foto = payload["photos"][0]
        src = primera_foto["src"]
        return src["medium"], src["large"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("La respuesta de la API de imágenes no tiene el formato esperado.") from exc


def descargar_imagen_como_contentfile(image_url):
    """Descarga bytes de imagen y los retorna como ContentFile."""
    request = Request(image_url, headers={"User-Agent": "DjangoProductoBot/1.0"})
    try:
        with urlopen(request, timeout=15) as response:
            contenido = response.read()
    except HTTPError as exc:
        raise RuntimeError(f"No se pudo descargar la imagen (HTTP {exc.code}).") from exc
    except URLError as exc:
        raise RuntimeError("No se pudo descargar la imagen por un error de conexión.") from exc

    if not contenido:
        raise RuntimeError("La descarga de la imagen devolvió contenido vacío.")

    return ContentFile(contenido)
