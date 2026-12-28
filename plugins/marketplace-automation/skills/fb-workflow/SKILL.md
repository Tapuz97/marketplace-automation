---
name: fb-workflow
description: Prepare a Facebook Marketplace package end to end from attached photos, combining studio photos, Hebrew text, seller history, Israeli pricing and validation. Continue to Facebook publication only on explicit request.
---

# Facebook Marketplace workflow

For an isolated edit or price check use just the requested component. For a complete package follow these steps. Preparation is the default. A direct request to publish carries through the checks to the named destination without repeating approval.

Follow [chat attachment intake](../../references/inputs.md) once. Share the resulting session artifacts across both platforms.

1. Inspect the session product root, current text, seller corrections, evidence, hashes and any submission receipts. Reuse current verified work. If already submitted or interrupted, reconcile via [fb-publish](../fb-publish/SKILL.md) before opening another form. Keep one product ID and one internal state per item, including separate platform statuses.
2. Use [fb-listing](../fb-listing/SKILL.md) to identify the exact unit, check owned templates headlessly and research specifications and Israeli comparable prices. Present the ask and negotiation range with evidence, or disclose unavailability. Distinguish the seller's chosen price. Consolidate remaining questions.
3. Use [marketplace-images](../marketplace-images/SKILL.md) for one reviewed gallery. Preserve base img. Plan verified OEM images first when available, actual views strongest first and labels last. Cover every source, retain defects and check serial privacy. Keep final images only in gpt img and out of chat. Pass hashes, measurements and visual reviews into the shared state.
4. Finish price-free desc.txt and the separate group copy in the product root. Use [y2-listing](../y2-listing/SKILL.md) in text-only mode with the same verified facts and research for companion yad2.txt. Never initiate another workflow merely to create a companion file. Protect user edits and reconcile inconsistent facts across variants.
5. Use [build_listing_package](../../references/tools.md) with the Facebook draft and ordered image manifest. Keep internal review files, evidence and receipts outside the deliverables. Do not export a second gallery. Report missing OEM views, unverified history or other needs_input flags accurately. Do not fabricate missing evidence to satisfy packaging.
6. Read [publication.md](../../references/publication.md) and run [preflight-listing.py](../../scripts/preflight-listing.py) with the session product root and --state INTERNAL_JSON for preparation. Check the actual text and photos as well. Resolve errors or report incomplete work. Link the saved text files and gallery directory. Report gallery count, pricing, remaining questions and validation outcome. Preparation alone ends here.
7. For explicitly authorized posting use [fb-publish](../fb-publish/SKILL.md). If both platforms were requested, share verified assets and invoke [y2-publish](../y2-publish/SKILL.md) separately, with its own live checks and consent. Preserve each receipt and report each status independently. Never infer group posting, buyer contact, promotion or monitoring permission.
