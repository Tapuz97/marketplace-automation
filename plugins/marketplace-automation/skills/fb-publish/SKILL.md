---
name: fb-publish
description: Publish a Facebook Marketplace item prepared from chat photos through the signed-in browser on explicit request, or reconcile an interrupted submission using its actual item link and review status.
---

# Facebook Marketplace submission

Read [the shared publication checks](../../references/publication.md). Use platform key marketplace. The browser form is the write path. Local marketplace-lister tools and Apify are read-only toward Facebook.

## Resume or start

- Check internal receipts, current state and any open form for this item first. Resume an existing unsent form. For submitting, uncertain, submitted, pending_review or published, inspect the existing result instead of creating another listing. If a likely duplicate is found, reconcile item ID, price and photos before proceeding. Do not delete, repost, renew, change availability or message buyers as recovery.
- Reuse the [session artifacts](../../references/inputs.md). If only attachments are available, prepare them before uploading.
- Require an explicit request to post this item to Facebook Marketplace, a seller-selected price in ILS, and confirmed pickup details. Reuse valid prior authorization. A pricing estimate, group draft, Yad2 approval or request to prepare is insufficient. Resolve missing evidence via [fb-workflow](../fb-workflow/SKILL.md) in preparation mode only.
- Check the signed-in seller and current category eligibility. Follow the live site's rules, including any restrictions on regulated products. Stop on a restriction or account challenge. Do not disguise a product or choose a false category. Opening the form does not authorize visible seller discovery.

## Fill and inspect

1. Use Marketplace → Create new listing → Item for sale for ordinary goods. Reinspect labels and validation in the live locale. Avoid fixed selectors. Preserve unrelated drafts.
2. Split the approved UTF-8 desc.txt at its first blank line. Set title, separate numeric price, category, accurate condition, description and pickup location. Use the body alone in description. Never paste group-post.txt or yad2.txt. Commit autocomplete suggestions and inspect selected values. Fill applicable brand/model and category fields only from evidence. If validation rejects text, retain model, faults, test scope and included items while adapting to the observed limit. Review the resulting preview for truncation and RTL order.
3. Upload from the reviewed gpt img manifest through the host's supported file chooser. Confirm settled thumbnails individually against reviewed finals, including cover, count, sequence, duplicates and last label. The upload call alone proves nothing. Follow shared recovery guidance for dropped files or a reconnected browser. If a live cap conflicts with the plan, preserve the full local gallery and resolve the upload selection before declaring a match.
4. Inspect every Next or review screen. Verify Marketplace is the intended audience. Keep paid boosts, extra groups, shipping, special meetup settings and hide-from-friends changes off unless specifically directed. Check for autofill or retained defaults after navigation. Avoid accidental opt-ins and handle any required agreement under current host rules.
5. Record observed uploaded_images in final filename order and set form_verified, paid_options_off and publication_authorized only from actual evidence. With status prepared, run [preflight-listing.py](../../scripts/preflight-listing.py) using the session product root, --state INTERNAL_JSON --stage publish --platform marketplace. Resolve errors before submitting. If the form or files change, verify and run it again.

## Submit once and verify

Persist status submitting immediately before one Publish action. Decline any promotion. Wait for the actual result, then inspect Your Listing or the corresponding management entry. Capture the genuine /marketplace/item/ link and ID, timestamp, price, photo count/order, selected destinations, promotion state and exact status internally. Record submitted for acknowledged submission, pending_review for “This listing is in review” and published only on clear evidence of publication. Report public visibility only when verified.

If interrupted or the confirmation is blank, retain uncertain state, inspect the existing tab or known item and report missing evidence. Never infer failure from delay or submit again blindly. For two platforms continue only outstanding authorized work.
