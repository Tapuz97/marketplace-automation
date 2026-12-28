---
name: marketplace-images
description: Prepare or refine original product photos from chat attachments for Facebook Marketplace and Yad2. Use for professional studio backgrounds, dust and glare cleanup, isolated edits, serial privacy, matching OEM photos, or review of an existing gallery.
---

# Product photography for Facebook Marketplace and Yad2

Produce one reviewed gallery for both platforms. An image-only request ends with the files and review results. Do not draft, publish, or show photos, contact sheets or edits in chat. Return text and a link to the saved gallery directory.

## Inventory and plan

1. Follow [chat attachment intake](../../references/inputs.md) or reuse its session artifacts. Preserve `base img`. Never ingest generated results as fresh originals. Reuse accepted work in `gpt img` only after matching source, treatment and final hashes.
2. Run [inspect_product_photos](../../references/tools.md) on staged originals. Reconcile every attachment, including unreadable files, rear views and labels. View each preview privately and inspect full-resolution originals for small details. Record SHA-256, orientation, visible defects, accessories, item count, model and variant. Keep serials out of searches, prompts and reports.
3. For a listing gallery, look for three distinct, verified manufacturer images. Search headlessly using `google_search` with model and brand, then `read_oem_page`. If blocked, use a known OEM URL or record a headless host search fallback. Check exact model columns, region, chassis, controls, port layout, color and included items against the unit. Use `download_product_images(product_id, images=[{url, source_url}])` with the manufacturer page as provenance. Inspect downloaded files. Reject wrong variants, repeated angles, misleading bundles and duplicates. Never generate an OEM image. Keep OEM photos unchanged except for serial privacy. Report any shortfall, even if the internal package stays `needs_input`. Skip OEM sourcing for a targeted retouch alone.
4. Plan unique, numbered filenames and the source-to-final mapping **before editing**. Place verified OEM shots first, then the strongest actual product view, other angles and details, with model-label views last. Cover **every supplied photo** in a new gallery. Keep previously accepted files and user edits, choosing unused revision names if needed. Use the explicit reviewed order for uploads, never a directory glob.

## Studio and spot edits

Read [the studio procedure and reusable prompts](references/studio.md) before editing. Use the host's built-in image generator for the empty setting and requested retouching. Inspect local edit targets first with the host image viewer. Use one target per edit. Never purchase or switch to another model service. If generation, masking or verification is unavailable, continue independent work and list the affected photos and missing capability.

- For a new gallery, place each original foreground into a consistent, product-appropriate professional setting. Preserve geometry and condition. Use a full-resolution mask and verify protected pixels with the bundled helper.
- For studio cleanup, remove confidently identifiable loose dust and reduce distracting lighting reflections locally. Protect all real wear and uncertain marks. Respect explicit background-only requests by leaving the product intact.
- For an isolated request, change only the specified area. Keep that frame's background, crop, exposure, and all other content unchanged. If serial privacy would require an additional edit outside the requested area, keep that candidate internal and flag the privacy conflict before gallery use.
- On all gallery images retain the first four visible serial-number characters and obscure the suffix until unreadable. Keep model and part numbers, printing, QR and barcode patterns exact. Never reconstruct hidden characters. Codes may encode a serial, so do not promise full anonymization.

## Delivery and handoff

Save accepted finals **only** in the product's `gpt img` directory, preserving actual encoding and extension. Keep plates, masks, upload derivatives, rejected images, prompts and review records in private internal storage. Preserve existing files. For a second platform reuse the same reviewed files.

For listing workflows return both ordered package entries and the image portion of [preflight state](../../references/publication.md). Use absolute `path`, role `oem`, `actual` or `label`, OEM `source_url`, and for accepted edits `original_path`, `edited=true` and `edit_verified=true`. Never promote a failed comparison, unedited copy or blur-only result to a completed studio shot.

- For a new studio gallery set `cleanup_requested=true` and `background_mode="masked"`. Record one `image_review` row per original in actual gallery order, with `source` relative to `base img`, `final` relative to `gpt img`, lowercase `source_sha256` and `final_sha256`, observed `visual_verified`, `serial_privacy_verified`, `cleanup_completed`, `background_verified`, and measured `foreground_pixels`, `changed_foreground_pixels`, `exception_pixels`. List applied `exceptions` using `serial_suffix`, `dust`, `glare`, or `localized_edit`. Keep mask paths, hashes, placement and decisions internally. Distinguish localized-only reviews from studio galleries.
- For each OEM entry record `final`, `final_sha256`, `source_url` and `visual_verified` in `oem_review`. Verify serial privacy here too. Reopen saved files, reconcile counts and hashes, and report coverage, order, paths, exceptions and outstanding issues. Neither file counts nor matching hashes establish visual accuracy.
