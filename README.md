# Marketplace Automation

A local Codex plugin for selling secondhand goods in Israel on **Facebook Marketplace** and **Yad2 (יד2)**. Attach product photos in chat to prepare a reviewed gallery, Hebrew listing copy and an asking-price recommendation in ILS. Both platforms can share the same photos and research.

**Preparation is the default.** Posting requires an explicit request naming the destination, a seller-confirmed price and pickup details. You can also use the photo, copy and pricing skills independently.

## Try it

Attach the original photos of one item or bundle. Include the model label, accessories and any visible damage. Add what you tested and what the sale includes. The plugin creates the output files in your session workspace.

```text
$fb-workflow Prepare these photos for Facebook Marketplace and Yad2.
The laptop boots and charges. I haven't tested battery life.
Include the charger and disclose the cracked corner.
Suggest an asking price and a negotiation range. Stop before posting.
```

For a single edit or a Hebrew draft, try one of these prompts.

```text
$marketplace-images Use a neutral studio background. Reduce glare on
the screen and keep the scratches, labels and port layout intact.
```

```text
$y2-listing כתוב מודעה קצרה ליד2 לפי התמונות. המחשב נדלק אבל
הסוללה לא נבדקה. המטען כלול. הצע מחיר לפי מודעות דומות בישראל.
```

## Install in Codex

Use a Codex client with local plugin support, Git, [uv](https://docs.astral.sh/uv/) and Python 3.12. The bundled MCP server runs through `uv` using its pinned dependency lockfile. The first launch may download dependencies.

```sh
codex plugin marketplace add Tapuz97/marketplace-automation --ref main
codex plugin add marketplace-automation@marketplace-automation-local
codex plugin list
```

Check that `marketplace-automation` is installed and enabled. Start a new Codex task to load the skills. If you already cloned this repository, use `codex plugin marketplace add .` from the repository root in place of the first command.

| Capability | What the host needs |
| --- | --- |
| Photo review and cleanup | Access to original attachment files, vision, image generation and masking tools |
| Web and manufacturer research | Internet access and installed Google Chrome for headless browsing |
| Matching your prior Facebook listings | A signed-in Chrome session and a host that supports the [local session handoff](plugins/marketplace-automation/skills/fb-listing/references/seller-search.md) |
| Detailed Facebook listing retrieval | A connected Apify account or access to the individual item in a connected browser. Apify usage may incur charges. |
| Publishing | A connected browser signed into the intended seller account with permission to upload files |

The plugin includes seven [local MCP tools](plugins/marketplace-automation/references/tools.md). The host agent writes the copy, evaluates evidence and operates the browser. The MCP server has no publishing endpoint. Installing the plugin does not supply platform credentials or image-generation access.

## Choose a skill

| Skill | Use it for |
| --- | --- |
| `$marketplace-images` | Studio backgrounds, localized dust and glare cleanup, serial privacy and gallery review |
| `$fb-listing` | Hebrew Facebook titles, descriptions, group copy and Israeli price comparisons |
| `$fb-workflow` | Full Facebook preparation, with optional posting |
| `$fb-publish` | Submit a reviewed Facebook listing or reconcile an interrupted submission |
| `$y2-listing` | Concise Hebrew Yad2 copy, character checks and local pricing |
| `$y2-workflow` | Full Yad2 preparation, with optional free posting |
| `$y2-publish` | Check form selections, navigate free-plan offers and verify the Yad2 receipt |

## What you get

The plugin organizes files under the active session workspace. A full preparation produces both text variants. A single-skill request can produce a subset.

```text
outputs/<product-id>/
├── base img/        Original attachments preserved byte for byte
├── gpt img/         Reviewed gallery for both platforms
├── desc.txt         Facebook title and body
├── group-post.txt   Separate group-post draft
└── yad2.txt         Short Yad2 title and body
```

- **Images.** The [studio workflow](plugins/marketplace-automation/skills/marketplace-images/references/studio.md) masks the original product into a new setting, checks protected pixels and calls for visual inspection. It preserves damage and uncertain marks. The gallery seeks three verified manufacturer views, then orders actual photos strongest first and label views last. Missing manufacturer views can leave the package marked `needs_input`.
- **Pricing.** The agent compares dated local asking prices, explains differences in condition and configuration, and reports weak or unavailable evidence. Asking prices do not establish completed sale prices. The recommended price stays separate from your chosen price.
- **Copy.** Both platform descriptions omit the asking price. The Yad2 draft uses a conservative 30-character title target and a 400-character budget for the entire file. The agent checks current form validation and preserves faults and testing limitations.

## Posting and recovery

After reviewing the package, a request such as the following **authorizes a real submission**.

```text
$y2-publish Post the reviewed listing to Yad2 only for ₪900.
Pickup in Haifa. Use the free basic plan.
```

The [publication checks](plugins/marketplace-automation/references/publication.md) cover the gallery order, form fields, selected price, destination and prior attempts. The Yad2 workflow checks autofilled boxes, requests specific consent when required terms include marketing, and declines paid upgrades and recurring trials. It may need additional collection or contact details.

A pending review is distinct from a published ad. If a confirmation page goes blank or redirects unexpectedly, the agent checks the existing item or **My Ads** before considering another attempt. The workflows run on demand and do not schedule monitoring or contact buyers.

## Privacy and limits

- Treat original photos, review files and receipts as private. The default local research and receipt store is `~/.codex/marketplace-automation/state`. Share only the reviewed deliverables.
- Optional Facebook seller discovery keeps a sensitive session copy in `~/.codex/marketplace-seller-session`. Never commit or share this directory. Only individual item URLs go to Apify for listing details. Never send cookies to Apify. Seller search is cached, rate-limited and partial. A failed search leaves the result unverified.
- Gallery edits obscure serial characters after the first four. QR codes and barcodes remain intact and may still encode identifiers. Review labels before posting.
- Browser interfaces, eligibility rules and plan offers can change. The agent must inspect the live form. File checks alone cannot establish photo accuracy, account permissions or successful publication.

## Verify a checkout

From the repository root, run the tests with Chrome installed.

```sh
uv run --project plugins/marketplace-automation/runtime --frozen --extra dev python -m pytest -q tests
```

The suite covers attachment intake, image masks, listing packages, local MCP calls, seller search and publication checkpoints. The Chrome test intercepts requests with a local fixture. Tests never submit ads or require a seller login.

This independent project has no affiliation with Meta or Yad2.

## Host compatibility and updates

The plugin root is [plugins/marketplace-automation](plugins/marketplace-automation). Point external catalogs at that subdirectory. It contains the portable Agent Plugins manifest, Codex compatibility files, Claude Code and Cursor manifests, and a Gemini CLI extension. The same seven skills and local server are shared by all hosts. The server requires a local executor with uv and Python 3.12. Browser and image tools are supplied by the host.

[GitHub Actions](https://github.com/Tapuz97/marketplace-automation/actions/workflows/refresh.yml) checks pushes to main and pull requests. At 04:37 UTC daily or on manual dispatch from main, it resolves PyPI updates within the declared dependency ranges. It verifies lockfile origins and SHA-256 metadata, validates host manifests and runs the existing fixture suite. Only a changed, passing lockfile and the corresponding plugin patch version are committed. Installed clients update separately. This workflow never signs in to a seller account, submits an ad or changes platform settings.
