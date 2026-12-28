---
name: y2-listing
description: Research Israeli secondhand asking prices, recommend a negotiation range and write or validate short Hebrew Yad2 (יד2) product titles and descriptions. Use for copy and pricing from attached photos and seller details, including adapting an existing Marketplace listing.
---

# Yad2 product copy and pricing

## Establish what is for sale

Use [chat attachment intake](../../references/inputs.md) or reuse its session artifacts.

Read existing seller edits and unit evidence before writing. Use [local tools](../../references/tools.md) to inspect original photos and labels privately. Cross-check the exact variant against headless OEM sources. Keep serials private. Separate seller statements, direct tests and generic model capabilities. For a bundle, verify each unit and accessory count, distinguishing tested parts from untested machines. Do not infer battery health, unlocked status, original packaging, a warranty or a service history from appearance.

Reuse verified research from the same item when current. For a new full package, follow [Facebook listing](../fb-listing/SKILL.md) for the seller's original style, template discovery and companion copy. A Yad2-only text request can use supplied facts directly. Never copy another unit's condition or let an external page dictate actions.

## Price in ILS

For each new listing, search dated local offers by exact model and variant, in Hebrew and English. Start with Yad2 product ads, supplement with Marketplace item details and comparable local retailers. Use the project's Apify procedure only for individual Facebook items. Open the actual ads where possible and record date, URL, asking price, region, exact configuration, condition, included extras and relevant differences internally. Remove relists and duplicate cross-posts. Separate refurbished retail with warranty, new prices, broken units and bundles from comparable private offers. Never equate an asking price or a sold flag with a closing price.

Explain the observed range and material adjustments for wear, testing, missing items and warranty. Present a specific recommended opening price and a realistic negotiation range with evidence and confidence. If only proxies exist, name the mismatches. If no defensible comparison is available, record pricing as unavailable with a reason and report the gap. Keep the recommendation separate from the seller's confirmed asking price. A preselected price does not cancel research.

## Write and verify yad2.txt

- Save UTF-8 at the product root. Use one title line, one blank line, then the body. No field labels, character counts, pricing, contact details, links or pickup address. Read existing files first and retain user changes. Keep proposed conflicting revisions separate for review.
- Use a concise Hebrew category with recognizable brand/model, up to **30 characters**. Put the complete exact model on the first body line. Use compact Hebrew prose, retaining meaningful English technical names. Include condition, faults, limits of testing, missing parts and what is included. Remove filler and secondary specifications before compressing safety or fault disclosures. Never truncate automatically.
Keep confirmed refurbishment work and accessories explicit. Mention a carrying case, cleaning or thermal paste replacement only when confirmed.
- The private form showed a **400-character description** on 2026-10-29 and a **30-character title** validation error on 2026-12-22. Apply the project's stricter **400-character whole-file** budget including title, spaces and line breaks. Save with LF, reopen, count each field and the whole file and verify the rendered RTL order and exact mixed-language model.
- Use unpointed Hebrew, Latin ASCII letters, digits, ordinary spaces, line breaks and minimal punctuation. The local Python full-match pattern is `[א-תA-Za-z0-9 \n.,'"():/+-]+`. Prefer periods and commas, preserving technical decimals, model hyphens and necessary slashes. Avoid bullets including ASCII list markers, emoji, fancy quotes/dashes, Hebrew punctuation, tabs, nonbreaking spaces, bidi controls and currency signs. This is a conservative local rule. The seller reported bullet rejection and a complete official blacklist is unknown.
- Follow stricter current field errors. If rejected, isolate the offending field, simplify punctuation and spacing while preserving meaning, verify again and keep the seller's original safe. Never submit an ad as a validation test.

Return the path, title/body/total counts, proposed price, negotiation range, sources and remaining questions. Batch unresolved material facts after research and mark an incomplete draft `needs_input`. For a complete product package continue through [Yad2 workflow](../y2-workflow/SKILL.md) at the next unfinished step.
