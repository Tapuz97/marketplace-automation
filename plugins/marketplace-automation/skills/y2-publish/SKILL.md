---
name: y2-publish
description: Submit an explicitly authorized Yad2 (יד2) product ad prepared from chat photos through the signed-in browser on the free plan, handle checkbox and upgrade screens, or verify and resume an uncertain submission without duplicating it.
---

# Publish a Yad2 product ad

Read [publication checkpoints](../../references/publication.md). Use the connected browser for platform writes. A request to prepare, price, validate or install a skill does not authorize posting. A direct posting request covers the named item and destination. Reuse that approval. Do not purchase, modify prior listings, change extension rules, contact buyers or schedule monitoring.

## Resume before creating

Check internal state, existing tabs, receipts and the signed-in seller's **המודעות שלי** (My Ads). Match by ad ID when available, then product, photos, price, location and time. For an existing pending or active ad, report its status and stop. For a possible prior submission reconcile it before any new attempt. If unresolved, retain the current tab and mark the outcome uncertain. Never recover by creating a second ad.

Reuse the [session artifacts](../../references/inputs.md). If only attachments are available, prepare them before uploading.

Ensure a reviewed gallery, verified copy, seller-selected price and pickup city are ready. If incomplete, return to the missing [preparation step](../y2-workflow/SKILL.md) in preparation mode only. Read the [official guide](https://magazine.yad2.co.il/goods/how-to-publish-regular-ad/27303) if navigation has changed. The following form details reflect 2026 project observations. Reinspect the live controls after each transition.

## Fill and verify

1. Open [publish](https://www.yad2.co.il/publish) and choose secondhand products, then פרטי for a private seller. Confirm the account and seller type. Never classify a business as private to avoid fees.
2. Split `yad2.txt` on the first blank line. Paste the short title and body separately. Check [text rules](../y2-listing/SKILL.md), counters and field errors after blur. Choose the real category, subtype, brand, attributes and condition. Check automatic category guesses. Put the seller-confirmed amount in the separate price field.
3. Upload only the reviewed gallery. Wait for completion and match the actual thumbnails, main image, count, sequence and identities against the manifest. Remove accidental duplicates from this draft only. For silent PNG drops use internal RGB JPEG upload copies per [upload recovery](../../references/publication.md), retaining a map to reviewed finals. Never count a file-picker success as an uploaded photo. If a limit prevents the reviewed order, resolve the selection and reverify before proceeding.
4. Use only authorized Yad2 collection and contact details. Select actual city, street and house number suggestions and verify committed values after blur. The site has required the full address even when displaying only the city publicly. A phone number may be visible to buyers. Check current visibility and ask only for missing details or changed disclosure scope. Keep street, number and contact details out of receipts and research.
5. Inspect every checkbox and selected option after autofill settles and again before submission. Lightning Autofill can leave selections in place. Read both label and checked state, avoid blind toggles and turn off optional promotions. Leave separate marketing offers off by default. A prechecked box does not establish consent.
6. The required checkbox has combined terms, privacy and marketing by Yad2 and third parties. Read its actual wording. Once all other fields are ready, obtain the specific action-time consent required for this listing before accepting. Explain the combined effect. A general request to publish or consent for another ad is insufficient. If already confirmed for this action and unchanged, reuse it. Otherwise preserve the tab while waiting. If declined, leave the ad unsubmitted. Recheck wording and state on resume.
7. In `platforms.yad2` use `status="prepared"`, the observed gallery and form evidence, explicit booleans for `legal_consent_required` and `legal_consent_confirmed`, and `paid_options_off=true` only after inspecting current controls. Run [preflight-listing.py](../../scripts/preflight-listing.py) with the session product root, `--state` pointing to private state and `--stage publish --platform yad2`. Resolve failures before any submission. Persist `status="submitting"` immediately before the first action that can create an ad. Submit once.

## Navigate upgrades and verify

- A plan selector may appear before or after the initial submission. Inspect the entire page including less prominent basic options. Choose only the **free basic plan** (בייסיק or חינם, **0 ILS**). Verify the selected plan and total before continuing. A zero introductory price with later billing is unacceptable.
- At the plan confirmation, record the observed `selected_plan="Free"`, `total_ils=0`, `recurring=false` and `paid_options_off=true` under `platforms.yad2`. With the attempt marked `submitting`, run the same checkpoint using `--stage plan --platform yad2` before confirming. If plan confirmation is itself the first submission action, run both checks in sequence before clicking. Never infer these values from an earlier screen.
- Decline each distinct promotion, boost, highlighting offer, VIP service, subscription or add-on. Look for `אולי בפעם הבאה`, skip or continue-without-upgrade controls. Read their effect, including small links below the prominent paid button. Check the total and plan again after each transition. If a step repeats without progress, payment details are required, or a free route cannot be verified, stop and check My Ads. Never click through a charge to finish.
- A blank final page or an error after declining an upsell can coexist with a successful submission. Wait briefly for rendering, inspect the current confirmation URL for `id` and `adType=Free`, verify the rendered message and cross-check My Ads. In a prior run My Ads showed `מודעה בייסיק פעילה` even after a create-page error. A URL alone cannot establish public visibility.
- Store the observed ID, confirmation URL or public link, plan, price, photo identities/order, timestamp and exact status privately. Distinguish `submitted`, `pending_review` and `published`. Report only the strongest verified outcome. Never claim a review-pending receipt is a public ad. Preserve ambiguous attempts for reconciliation without resubmitting.
