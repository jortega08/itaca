import json
from decimal import Decimal

from django.utils.html import strip_tags
from django.utils.text import Truncator


SITE_NAME = "Ítaca"
SITE_SLOGAN = "El viaje empieza aquí"
DEFAULT_SEO_TITLE = "Ítaca — El viaje empieza aquí"
DEFAULT_SEO_DESCRIPTION = (
    "Descubre destinos, lugares, eventos, rutas y experiencias locales en Colombia "
    "con Ítaca."
)


def clean_text(value):
    if not value:
        return ""

    return " ".join(strip_tags(str(value)).split())


def truncate_description(value, length=155):
    clean_value = clean_text(value)
    if not clean_value:
        return ""

    return Truncator(clean_value).chars(length, truncate="...")


def absolute_url(request, path=None):
    if path and str(path).startswith(("http://", "https://")):
        return str(path)

    return request.build_absolute_uri(path or request.path)


def image_absolute_url(request, image_field):
    if not image_field:
        return None

    try:
        image_url = image_field.url
    except (AttributeError, ValueError):
        return None

    return absolute_url(request, image_url)


def schema_to_json(data):
    return json.dumps(
        _prune_empty(data),
        ensure_ascii=False,
        separators=(",", ":"),
        default=_json_default,
    )


def build_seo_context(
    request,
    *,
    title=None,
    description=None,
    path=None,
    image_field=None,
    image_url=None,
    seo_type="website",
    schema=None,
):
    seo_title = clean_text(title) or DEFAULT_SEO_TITLE
    seo_description = truncate_description(description) or DEFAULT_SEO_DESCRIPTION

    return {
        "seo_title": seo_title,
        "seo_description": seo_description,
        "seo_canonical_url": absolute_url(request, path),
        "seo_image_url": image_url or image_absolute_url(request, image_field),
        "seo_type": seo_type or "website",
        "schema_json": schema_to_json(schema) if schema else "",
        "meta_description": seo_description,
    }


def website_reference(request):
    return {
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": absolute_url(request, "/"),
    }


def _json_default(value):
    if isinstance(value, Decimal):
        return float(value)

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return str(value)


def _prune_empty(value):
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            pruned_item = _prune_empty(item)
            if not _is_empty(pruned_item):
                cleaned[key] = pruned_item
        return cleaned

    if isinstance(value, (list, tuple)):
        cleaned = [_prune_empty(item) for item in value]
        return [item for item in cleaned if not _is_empty(item)]

    return value


def _is_empty(value):
    return value is None or value == "" or value == [] or value == {}
