# Pricing, host checkpoints and authorized publication

Default scope is preparation. A direct user request to post authorizes publication on the named platforms, superseding preparation-only defaults. Do not ask for the same authorization again. It does not supply an asking price, pickup address, legal agreement, paid upgrade or new destination. No automatic monitors, bulk posting, buyer messaging or second paid AI service.

## Checkpoints (host hooks, invoked on demand)

1. **After identification:** verify the actual unit, including confirmation that a box belongs to it. A setup screen is not proof that Find My/Activation Lock is removed. Record seller confirmation separately from independent testing. Apple's pre-sale guidance recommends attempting pairing: https://support.apple.com/en-us/102542 . Do not submit serials to third-party checkers without an explicitly authorized reason.
2. **Before preparation is called complete:** research pricing and present a concrete asking-price recommendation and negotiation range. Use dated exact-model/local-market comparables, preferring Apify for Marketplace full details; compare like sizes, GPS/Cellular, condition, accessories, warranty and known battery health. Exclude mismatched generations and cracked units from ordinary working-unit comparisons. Mark asking prices as asking prices, not completed sales. Separate recommendation from the seller's selected price; do not silently promote a recommendation into consent. If research is unavailable, explicitly report that gap instead of silently skipping pricing.
3. **After photo edits** follow [professional backgrounds and pixel masks](../skills/marketplace-images/references/studio.md). Inventory every source and preserve hashes. For new default galleries set `background_mode` to `masked` and record measured pixel counts plus visual review. Verify every final in `gpt img`, strongest actual shot first and label last, with matching verified OEM images first when available. Inspect label printing, code patterns and serial blurring (first four characters visible). Record the reviewed final hash. Keep images out of chat.
4. **Before each platform submission:** confirm the chosen price and primary pickup city, observe the filled fields, and verify the actual uploaded image identities/count/order. Ensure title/body are in separate fields and all three text versions are available. Preserve user-edited files. Do not infer upload success from `setFiles` returning. A platform requesting required private address/contact data needs the user's specific data and destination authorization; do not invent it. Reuse already supplied information within that authorized destination.
5. **After submitting:** verify a resulting item URL/ID and observed platform status. Save a receipt internally with platform, URL, selected price, photo count/order, status and timestamp. `submitted`, `pending_review` and `published` are different; a Publish click alone proves none of them. If interrupted or outcome is ambiguous, inspect the existing submission before any retry. Never create a duplicate to recover an uncertain response. Resume only the remaining platform.

Use `scripts/preflight-listing.py` as the read-only local checkpoint after preparation and immediately before each platform submission. It does not run browsers, accept agreements, inspect image content, publish, or make host permissions decisions. It verifies host-supplied review evidence and current file hashes; booleans must reflect actual observations, never be set merely to make it pass. Pricing JSON, upload copies and receipts stay in ignored internal storage, not product roots. No global Codex hooks or automatic runs are needed.

Optional `oem_review` rows contain `final`, `final_sha256`, `source_url` and `visual_verified`; their order precedes actual photos. Document an OEM shortfall separately rather than filling it with inaccurate images. `uploaded_images` uses the corresponding final filenames as identities, even when JPEG upload copies have short internal names. Verify that mapping from the actual previews. The checker cannot discover platform changes or replace visual inspection.

```powershell
uv run --project runtime --frozen --no-dev --no-editable python -X utf8 scripts/preflight-listing.py 'ABSOLUTE_PRODUCT_FOLDER' --state 'INTERNAL_STATE_JSON'
uv run --project runtime --frozen --no-dev --no-editable python -X utf8 scripts/preflight-listing.py 'ABSOLUTE_PRODUCT_FOLDER' --state 'INTERNAL_STATE_JSON' --stage publish --platform yad2
```

Run from the plugin root. Replace the example values with observed evidence. State example (repeat `image_review` for every source, in gallery order):

```json
{
  "identification_verified": true,
  "facts_verified": true,
  "cleanup_requested": true,
  "background_mode": "masked",
  "image_review": [{"source": "photo.jpg", "final": "Studio Shot.png", "source_sha256": "ACTUAL_HASH", "final_sha256": "ACTUAL_HASH", "visual_verified": true, "serial_privacy_verified": true, "cleanup_completed": true, "background_verified": true, "foreground_pixels": 123456, "changed_foreground_pixels": 0}],
  "pricing": {"status": "researched", "checked_on": "YYYY-MM-DD", "comparables": [{"url": "VERIFIED_ITEM_URL", "asking_price": 650}], "recommended_asking_price": 600, "recommendation_presented": true},
  "seller_confirmed_price": 650,
  "pickup_city": "SELLER_CONFIRMED_CITY",
  "platforms": {"yad2": {"publication_authorized": true, "status": "prepared", "uploaded_images": ["Studio Shot.png"], "form_verified": true, "paid_options_off": true, "legal_consent_required": true, "legal_consent_confirmed": false}}
}
```

## Submission sequence

Use one private record per product, with a separate platforms entry for each destination. Check previous receipts even when switching clients. Use top-level seller_confirmed_price only for a shared price. If prices differ, omit that field at the top level and supply seller_confirmed_price inside each authorized platform entry. Use marketplace for Facebook and yad2 for Yad2. Set status to prepared only for a fresh verified form. Set paid_options_off to true only after inspecting visible selections including autofill. For Yad2 explicitly record legal_consent_required from the current form. Never infer consent from an autofilled checkmark. Record legal_consent_confirmed only for specific current authorization. Recheck every changed field after validation errors. Compare both saved files with the actual intended copy, including any seller edits. Apply the local 30-character Yad2 title target and 400-character whole-file budget.

After the publish checkpoint passes, persist status submitting immediately before clicking once. If Yad2 presents plan selection after that action, keep submitting and record selected_plan as Free, total_ils as numeric 0 and recurring as false only from verified terms. Rerun the same command with --stage plan --platform yad2 before choosing that free option. If plans appear earlier, check those same terms before selection and run publish before submission. Decline each paid prompt. Stop on payment, trials, unknown costs or ambiguous choices. A plan checkpoint never authorizes another submission. Preserve unresolved outcomes as unknown, inspect the existing item or My Ads, and never reset status just to pass a check.

## Browser uploads and recovery

Use the connected host browser for explicitly authorized creation; the local MCP and Apify scraper remain read-only. This does not authorize a visible owned-listing search fallback when headless discovery fails. Follow the browser's upload documentation and file chooser API.

- Check the extension's file-URL permission before proceeding with uploads; if blocked, explain the exact setting once and continue independent form work. Do not change access permissions silently. Changing the permission may reconnect the extension under a new browser ID: inspect the current inventory, reclaim the existing forms by actual tab IDs, and preserve their state. Do not restart the forms or reselect a vanished ID repeatedly.
- After upload completion, inspect the actual thumbnails, identities, number and order. Count alone misses duplicates. Dimensions/aspect ratios can help distinguish already known pictures; never claim visual verification from dimensions alone. Avoid rapid repeated uploads while previous ones are pending.
- If a site silently drops generated PNGs, use standard RGB JPEG **upload copies** of the reviewed finals in ignored internal storage. No retouching or replacement of final PNGs is needed for encoding conversion. Upload sequentially or in a bounded batch, verify the result after completion, remove accidental duplicate form photos and confirm the main photo/label order. Report a concrete failure instead of looping indefinitely. This workaround was observed on Yad2 on November 4, 2026, not a universal ban on PNGs.
- Selection fields can require an actual suggestion click after typing: verify the selected category, city, street and house number instead of relying on visible typed text alone. A blur/error state can mean the choice was never committed.

## Platform behavior observed November 4, 2026

**Marketplace:** title, separate price, category, condition, description and location; three-photo gallery accepted. Use accurate used condition. Keep promotion off. Do not check unrelated groups, hide-from-friends or meetup options without direction. After Publish, the observed Your Listing panel supplied the real item URL and stated review pending. Preserve that distinction in the receipt and final report.

**Yad2:** use title/body from `yad2.txt` separately, price in its field, and a matching product type (observed: wrist watches -> smartwatch -> unisex). The description counter was 400; the local whole-file budget remains conservative. City/street/number suggestions had to be selected. The form required street and house number even though it said only the city would be public. Do not store or repeat the full address in general research or receipts.

The final Yad2 checkbox combined terms/privacy acceptance **and marketing consent from Yad2/third parties**. Finish all other work before requesting the specific action-time consent required by the host's browser rules. Explain the combined effect, do not silently opt in, and do not treat a general instruction to post as that separate consent. Keep the prepared tab available for the user's answer; their request to refine scripts is not consent. Reinspect current wording when resuming; do not assume it stays identical. If consent is withheld, preserve the prepared form and report Yad2 as not submitted.

After authorized submission, this run presented plan selection: choose the basic **Free / 0 ILS** plan, then decline the paid upsell (`אולי בפעם הבאה`). No upgrade purchase is authorized by a request to post. The final page URL contained the ad ID and `adType=Free`; its rendered success message supplied the same ad ID and said the listing still needed review before publication. A temporarily blank final page is not a failed submission: wait for the confirmation to render, retain its ID, and never restart the create flow as a retry.
