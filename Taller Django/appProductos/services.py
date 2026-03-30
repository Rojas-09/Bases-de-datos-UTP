import json
import hashlib
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.files.base import ContentFile


UNIT_PATTERN = re.compile(
    r"\b(\d+[.,]?\d*\s?(kg|g|gr|ml|l|lt|oz|lb|cm|mm|x\d+)?)\b",
    flags=re.IGNORECASE,
)


def _normalizar_query(query):
    texto = (query or "").lower()
    texto = UNIT_PATTERN.sub(" ", texto)
    texto = re.sub(r"[^a-záéíóúñ\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    stopwords = {
        "de",
        "del",
        "la",
        "el",
        "los",
        "las",
        "para",
        "con",
        "sin",
        "unidad",
        "unidades",
        "supermercado",
        "producto",
    }
    tokens = [tok for tok in texto.split() if tok not in stopwords and len(tok) > 2]
    return " ".join(tokens), set(tokens)


def _consultar_pixabay(endpoint, timeout=10):
    request = Request(endpoint, headers={"Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _escoger_mejor_hit_pixabay(hits, query_tokens):
    if not hits:
        raise RuntimeError("No se encontraron imágenes en Pixabay.")

    mejor_hit = hits[0]
    mejor_score = -1
    for hit in hits:
        tags = set((hit.get("tags") or "").lower().replace(",", " ").split())
        score = len(query_tokens & tags)
        if score > mejor_score:
            mejor_score = score
            mejor_hit = hit
    return mejor_hit


def buscar_urls_imagenes_producto(query):
    """
    Obtiene URLs de imagen pequeña y grande desde la API externa.
    
    Proveedores soportados:
    - pixabay: API con key, imágenes de alta calidad con licencia libre.
    - picsum: Sin key, imágenes aleatorias basadas en seed (desarrollo/demo).
    - pexels: API con key, header Authorization.
    """
    provider = getattr(settings, "IMAGE_API_PROVIDER", "pixabay").strip().lower()
    base_url = settings.IMAGE_API_BASE_URL.rstrip("/")

    if provider == "picsum":
        seed = hashlib.sha1(query.encode("utf-8")).hexdigest()[:16]
        return (
            f"{base_url}/seed/{seed}/640/480",
            f"{base_url}/seed/{seed}/1280/960",
        )

    api_key = settings.IMAGE_API_KEY
    if not api_key:
        raise RuntimeError("La API de imágenes no está configurada: falta IMAGE_API_KEY.")

    if provider == "pixabay":
        query_normalizada, tokens = _normalizar_query(query)
        consultas = [query, query_normalizada] if query_normalizada else [query]
        consultas = [q for q in consultas if q]
        payload = None

        for consulta in consultas:
            endpoint = (
                f"{base_url}/?key={api_key}"
                f"&q={quote_plus(consulta)}"
                "&image_type=photo&safesearch=true&per_page=10&order=popular&lang=es"
            )
            payload = _consultar_pixabay(endpoint)
            if payload.get("hits"):
                break

        if not payload or not payload.get("hits"):
            raise RuntimeError(f"No se encontraron imágenes para '{query}' en pixabay.")
    elif provider == "pexels":
        endpoint = f"{base_url}/search?query={quote_plus(query)}&per_page=1"
        headers = {"Authorization": api_key, "Accept": "application/json"}
    else:
        raise RuntimeError(
            "Proveedor de imágenes no soportado. Usa IMAGE_API_PROVIDER=pixabay, pexels o picsum."
        )

    try:
        if provider == "pexels":
            request = Request(endpoint, headers=headers)
            with urlopen(request, timeout=10) as response:
                payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code == 403:
            raise RuntimeError(
                "La API de imágenes rechazó la solicitud (HTTP 403). "
                "Verifica que IMAGE_API_KEY sea válida y esté activa."
            ) from exc
        if exc.code == 429:
            raise RuntimeError(
                "La API de imágenes alcanzó el límite de peticiones (HTTP 429). "
                "Intenta nuevamente en unos minutos."
            ) from exc
        raise RuntimeError(f"La API de imágenes respondió con error HTTP {exc.code}.") from exc
    except URLError as exc:
        raise RuntimeError("No fue posible conectar con la API de imágenes.") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("La API de imágenes devolvió una respuesta no válida (JSON).") from exc

    try:
        if provider == "pixabay":
            foto = _escoger_mejor_hit_pixabay(payload["hits"], tokens)
            return foto["webformatURL"], foto["largeImageURL"]
        else:
            # Pexels: photos[].src.medium, photos[].src.large
            primera_foto = payload["photos"][0]
            src = primera_foto["src"]
            return src["medium"], src["large"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(
            f"No se encontraron imágenes para '{query}' en {provider}."
        ) from exc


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
