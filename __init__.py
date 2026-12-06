"""Read-only ComfyUI node for comparing Giky API model pricing."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

CATALOG_URL = "https://gikyapi.com/api/catalog"
OPERATIONS = ("text-to-image", "image-to-image", "text-to-video", "image-to-video")
MAX_RESPONSE_BYTES = 2_000_000


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_catalog():
    request = Request(CATALOG_URL, headers={"Accept": "application/json"})
    try:
        with build_opener(_NoRedirect()).open(request, timeout=12) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        raise RuntimeError(f"Giky API catalog returned HTTP {error.code}.") from None
    except (URLError, TimeoutError, OSError):
        raise RuntimeError("Could not reach the Giky API public catalog.") from None
    return parse_catalog(body)


def parse_catalog(body):
    if len(body) > MAX_RESPONSE_BYTES:
        raise RuntimeError("Giky API catalog exceeded the response size limit.")
    try:
        catalog = json.loads(body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RuntimeError("Giky API catalog did not return valid JSON.") from None
    if not isinstance(catalog, dict) or not isinstance(catalog.get("models"), list):
        raise RuntimeError("Giky API catalog is missing its models list.")
    if not isinstance(catalog.get("currency"), str):
        raise RuntimeError("Giky API catalog is missing its currency.")
    return catalog


def filter_catalog(catalog, operation, model_slug, resolution, duration_seconds):
    matches = []
    for model in catalog["models"]:
        if model_slug and model["slug"] != model_slug:
            continue
        rows = [
            row for row in model["prices"]
            if row.get("operation") == operation
            and (not resolution or str(row.get("resolution", "")).lower() == resolution)
            and (not duration_seconds or row.get("duration") == duration_seconds)
        ]
        if rows:
            matches.append({
                "slug": model["slug"],
                "name": model["name"],
                "generationAvailable": model["generationAvailable"],
                "priceRows": rows,
            })
    return {"currency": catalog["currency"], "operation": operation, "matches": matches}


class GikyCatalogPricing:
    CATEGORY = "Giky API"
    FUNCTION = "run"
    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("catalog_json", "matching_models")
    DESCRIPTION = "Find published Giky API price rows before starting a media job."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "operation": (list(OPERATIONS),),
            "model_slug": ("STRING", {"default": ""}),
            "resolution": ("STRING", {"default": ""}),
            "duration_seconds": ("INT", {"default": 0, "min": 0, "max": 3600}),
        }, "optional": {"catalog_json": ("STRING", {"default": "", "multiline": True})}}

    @classmethod
    def IS_CHANGED(cls, **inputs):
        return float("NaN")

    def run(self, operation, model_slug, resolution, duration_seconds, catalog_json=""):
        if operation not in OPERATIONS:
            raise ValueError("Choose a supported Giky API operation.")
        try:
            catalog = parse_catalog(catalog_json.encode("utf-8")) if catalog_json.strip() else fetch_catalog()
            result = filter_catalog(
                catalog, operation, model_slug.strip().lower(),
                resolution.strip().lower(), duration_seconds,
            )
        except (KeyError, TypeError, AttributeError):
            raise RuntimeError("Giky API catalog contains an unexpected model or price shape.") from None
        return json.dumps(result, indent=2, ensure_ascii=False), len(result["matches"])


NODE_CLASS_MAPPINGS = {"GikyCatalogPricing": GikyCatalogPricing}
NODE_DISPLAY_NAME_MAPPINGS = {"GikyCatalogPricing": "Giky API Catalog Pricing"}
