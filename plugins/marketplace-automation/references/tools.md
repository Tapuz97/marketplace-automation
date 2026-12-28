# Local tool contract

Use the registered `marketplace-lister` MCP server. Tools do not call a model API; the host agent supplies reasoning and composition.

| Tool | Inputs | Result |
|---|---|---|
| inspect_product_photos | folder, product_id | Original paths/hashes, dimensions, preview paths |
| search_owned_listings | query, max_items: 1–3 | Cached/rate-limited headless owned-listing discovery using current Chrome session copied locally; partial cards and actual item URLs |
| google_search | query, kind: web or images, limit | Source links/candidates, or explicit blocked result |
| read_oem_page | url | Rendered text, table HTML, candidate image URLs |
| download_product_images | product_id, images: [{url, source_url}] | Verified image files and provenance |
| build_listing_package | product_id, draft, images | Revision folder, ready_for_review or needs_input |
| stage_product_images | workspace, images[], optional product_id | [Session intake](inputs.md), preserved originals and product_folder |

Use the session product root returned by intake. Preserve originals and cover all supplied photos, including labels.

Product IDs use lowercase letters/digits/hyphens/underscores (1–80 characters). They are independent of display titles and language.

Draft fields: title, description, model, asking_price (number or null), currency (default ILS), condition, confirmed_facts[], unresolved_questions[], sources[{url,title,supports}], template_search_status (matched/no_match/unverified), template_listing_url, identification_verified, facts_verified.

Image fields: path, role (oem/actual/label), source_url for OEM, caption, edited, original_path and edit_verified for edits. The agent supplies the order; the tool validates it.

## External retrieval and recovery

The Python [seller-search tool](../skills/fb-listing/references/seller-search.md) automates bounded discovery headlessly. Its session-capture helper copies current-Chrome Facebook cookies locally once, without printing them or transmitting them to Apify. Routine searches use no visible tabs. There are seven local MCP tools.

The local headless seller-search tool uses the exact seller-search URL in the discovery reference. The host uses the Apify plugin for individual item details. Connected Chrome supplies initial session capture and explicitly requested browser fallbacks; routine searches open no visible tabs and need no additional sign-in.

Failed discovery is unverified, not no_match. A match requires its item URL and full description. For search_blocked use available headless host search or a known OEM URL. For source_unavailable try another authoritative source and leave missing facts unknown. Preserve retrieval dates; asking prices are not transaction prices.

Three distinct OEM images are required. Missing or byte-identical duplicate OEM images keep the package needs_input; visual model/provenance verification remains the agent's responsibility. Report any shortfall before delivery.

## Local runtime

Use the plugin's marketplace-lister tools. If the legacy server is also registered, use one connection for the whole job. Both share seller limits. Do not repeat discovery through another connection. Chrome, host vision and image generation, browser control and Apify are external capabilities. Report missing access and continue independent work.

The plugin uses uv with Python 3.12 and a frozen lockfile. Research defaults to ~/.codex/marketplace-automation/state. Store private workflow evidence and receipts under ~/.codex/marketplace-automation/state/work/products/PRODUCT_ID/ for both workflows. Inspect existing project and legacy records before starting a new attempt. Keep authorization scoped to this item and task. For CLI fallback from the plugin root, point MARKETPLACE_ROOT to that same state directory and supply a private UTF-8 argument file. Do not switch tools to evade a challenge or restriction.

```powershell
$env:MARKETPLACE_ROOT = Join-Path $HOME '.codex/marketplace-automation/state'
uv run --project runtime --frozen --no-dev --no-editable python -X utf8 -m marketplace_lister.cli call stage_product_images --input ABSOLUTE_JSON_PATH
```

For the [masked compositor](../skills/marketplace-images/references/studio.md) use the same uv command through python and resolve the helper from its skill folder.
