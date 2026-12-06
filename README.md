# Giky API Catalog Pricing for ComfyUI

Compare current published price rows for [Giky API](https://gikyapi.com/) image and video models while planning a ComfyUI workflow. If you leave the optional catalog input blank, the node does one HTTPS GET to the [public catalog](https://gikyapi.com/api/catalog) each time it runs. Paste a previously saved catalog response into the optional input to work offline. The graph inputs stay local. The node needs no key or third-party dependencies and never sends prompts, uploads files, creates tasks, or spends generation credits.

## Install and use

From your ComfyUI directory, run:

```sh
git clone https://github.com/shisan12323/giky-api-comfyui-catalog.git custom_nodes/giky-api-comfyui-catalog
```

Restart ComfyUI. Add **Giky API Catalog Pricing** from the **Giky API** category. Connect `catalog_json` to a compatible text preview or another node that consumes a string.

For example, choose `text-to-video`, leave the model slug and resolution blank, and set duration to zero to compare published video prices without duration filtering. A nonzero duration matches the catalog's exact duration field. An empty slug or resolution leaves that filter off. The second output is the count of matching models.

The JSON contains currency and operation plus each model's slug, name, availability, and matching price rows. The price rows preserve the original decimal amounts, billing units and conditions. They are published metadata, not a final invoice or a normalized total. Empty matches are valid. Network, HTTP and malformed catalog responses stop the node with a readable error.

See the [Giky API documentation](https://gikyapi.com/docs/) for separately authenticated generation and task monitoring.

## Verification

ComfyUI v0.47.0 loaded the node on a CPU-only loopback host and executed a graph with two Preview as Text nodes. The synthetic input produced one 720p price row with the original USD amount. See the [native run](https://github.com/shisan12323/giky-api-claude-code/actions/runs/47598424016). No model weights, generation credits, or API keys were used.

The production catalog returned HTTP 403 in the direct check from this runner's development environment. The graph test used a synthetic catalog supplied through the optional input. If your live request fails, use a saved catalog response. This source release supports manual installation. Comfy Registry submission requires a publisher account and publishing key.

Run `python3 -B -m unittest discover -s tests -v` from this directory for the offline checks.
