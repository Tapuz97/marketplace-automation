# Owned Facebook templates

## Discovery

Call search_owned_listings(query, max_items=3) with one discriminating model, brand or category term. The local tool opens https://www.facebook.com/marketplace/you/selling?title_search=<URL-encoded query> headlessly with a local copy of the current Chrome session. No routine visible tabs, scrolling, alternate accounts or second login. Only use connected-browser discovery if explicitly requested, on this same route using the matching Your Listing panel's View Listing link. Never substitute profile menus, global results or promotion target IDs.

Share the existing lock, cache and budget across clients. Cache lasts 24 hours, uncached searches require 60 seconds apart with six/hour and twelve/day maximum. The tool opens at most three panels sequentially. Never reset state, retry automatically or work around a stop. Login, checkpoint, challenge, restriction or HTTP 401/403/429 stops searches for 24 hours. Leave throttled, busy, corrupt or ambiguous results unverified. Report the returned reason and any retry time. Continue offline work.

Consider all visible states including sold, active, pending, out of stock and unknown. Coverage is limited to initial cards. Keep query, retrieval time, cache flag, status and actual item links. Only an explicit empty result on a verified relevant search supports no_match for that query. A matching card alone does not establish a usable template.

## Individual detail

1. Check the connected Apify schema for apify/facebook-marketplace-scraper. For a single known listing use startUrls with one object containing url equal to the individual item URL, resultsLimit 1 and includeListingDetails true. Bound time and charges within authorized limits. Never provide cookies, private search URLs or profile links. Public pricing searches cannot establish ownership.
2. Check the returned id and itemUrl against the requested item ID. Inspect listingTitle, description.text (possibly a literal projected key) and isSold. Confirm the ending is present. Actor success alone is insufficient. Keep the URL, retrieval date, actor, run and dataset IDs internally.
3. If full detail retrieval fails, inspect only that same known item in connected Chrome and expand See more. Reject snippets. Use matched with template_listing_url only for a verified relevant complete item. If current discovery failed, a dated previously verified copy can inform style while the current search remains unverified.

## Session setup and refresh

On session_required, check the host permits the initial local handoff or the user has authorized a refresh. Use only an existing connected Facebook-origin Chrome tab and a host runtime that documents and permits the helper's session access. If unavailable, report the limitation. Never open tabs automatically, inspect browser profile files, read legacy work/auth/facebook.json, print credentials or transfer them to external services.

Resolve [the bundled helper](../../../scripts/capture-chrome-session.mjs) from the plugin root in the authorized host Node runtime. Use only its status/count.

```javascript
const capture = await import('file:///ABSOLUTE-PLUGIN-PATH/scripts/capture-chrome-session.mjs');
const result = await capture.captureChromeSession({tab});
```

The helper stores state locally under ~/.codex/marketplace-seller-session and rejects account changes. Never change the state directory or refresh to evade restrictions. Return to normal discovery only when the session is valid and no stop is active.
