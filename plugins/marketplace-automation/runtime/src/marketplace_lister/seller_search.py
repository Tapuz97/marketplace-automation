"""Bounded headless seller discovery reusing a local copy of current Chrome cookies."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import quote, urlparse, parse_qs

from playwright.sync_api import sync_playwright

from . import core

DAY = 86400
DEFAULT_ROOT = Path.home() / '.codex' / 'marketplace-seller-session'


def session_root() -> Path:
    return Path(os.environ.get('MARKETPLACE_SELLER_STATE_DIR', DEFAULT_ROOT)).resolve()


@contextmanager
def operation_lock(root: Path):
    lock = root / 'operation.lock'
    lock.mkdir()
    try:
        yield
    finally:
        lock.rmdir()


@contextmanager
def chrome_profile(root: Path):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True)
        try:
            context = browser.new_context(storage_state=str(root / 'chrome-session.json'),
                locale='en-US', viewport={'width': 1440, 'height': 1000})
            context.set_default_timeout(12000)
            context.set_default_navigation_timeout(35000)
            yield context.pages[0] if context.pages else context.new_page()
        finally:
            browser.close()


def budget_reason(state: dict, now: float) -> str | None:
    if state.get('blocked_until', 0) > now:
        return 'challenge_cooldown'
    attempts = state.get('attempts', [])
    if any(now - t < 60 for t in attempts):
        return 'search_cooldown'
    if sum(now - t < 3600 for t in attempts) >= 6:
        return 'hourly_limit'
    if sum(now - t < DAY for t in attempts) >= 12:
        return 'daily_limit'
    return None


def inspect_page(page) -> dict:
    return page.evaluate(Path(__file__).with_name('seller_dom.js').read_text(encoding='utf-8'))


def item_link(links: list[str]) -> dict | None:
    for link in links:
        parsed = urlparse(link)
        match = re.fullmatch(r'/marketplace/item/(\d+)/?', parsed.path)
        if parsed.scheme == 'https' and parsed.hostname == 'www.facebook.com' and match:
            return {'id': match[1], 'item_url': f'https://www.facebook.com/marketplace/item/{match[1]}/'}
    return None


def search_owned_listings(query: str, max_items: int = 3) -> dict:
    if not isinstance(query, str) or not query.strip() or len(query) > 120:
        raise core.ToolFailure('invalid_query', 'Use a specific search query of 1–120 characters.')
    if isinstance(max_items, bool) or not isinstance(max_items, int) or not 1 <= max_items <= 3:
        raise core.ToolFailure('invalid_limit', 'Use max_items between 1 and 3.')
    query = query.strip()
    root = session_root()
    root.mkdir(parents=True, exist_ok=True)
    (root / '.gitignore').write_text('*\n', encoding='utf-8')
    try:
        with operation_lock(root):
            return _search(root, query, max_items)
    except FileExistsError:
        return {'ok': False, 'status': 'busy', 'reason': 'Another session operation is running.'}


def _search(root: Path, query: str, max_items: int) -> dict:
    state_path = root / 'search-state.json'
    state = core.read_json(state_path, {'attempts': [], 'cache': {}})
    now = time.time()
    key = json.dumps([query, max_items], ensure_ascii=False)
    reason = budget_reason(state, now)
    if reason == 'challenge_cooldown':
        return {'ok': False, 'status': 'blocked', 'reason': reason, 'retry_after': state['blocked_until']}
    cached = state['cache'].get(key)
    if cached and now - cached['fetched_at_seconds'] < DAY:
        return {**cached, 'cached': True}
    if reason:
        return {'ok': False, 'status': 'throttled', 'reason': reason}
    if not (root / 'chrome-session.json').is_file():
        return {'ok': False, 'status': 'session_required',
                'reason': 'Capture the existing signed-in Chrome session locally through the connected browser first. No new sign-in is needed.'}
    state['attempts'] = [t for t in state['attempts'] if now - t < DAY] + [now]
    core.write_json(state_path, state)  # Reserve before browser launch, including failures.
    url = 'https://www.facebook.com/marketplace/you/selling?title_search=' + quote(query, safe='')

    def read(page, predicate):
        for attempt in range(3):
            data = inspect_page(page)
            if data['blocked'] or data['login']:
                state['blocked_until'] = time.time() + DAY
                core.write_json(state_path, state)
                raise core.ToolFailure('session_challenge', 'Session needs manual review; automatic searches stopped for 24 hours.')
            if predicate(data):
                return data
            if attempt < 2:
                time.sleep(2)
        raise core.ToolFailure('page_unverified', 'Search or listing panel did not reach a verified state.')

    try:
        with chrome_profile(root) as page:
            response = page.goto(url, wait_until='domcontentloaded')
            if response and response.status in (401, 403, 429):
                state['blocked_until'] = time.time() + DAY
                core.write_json(state_path, state)
                raise core.ToolFailure('session_challenge', 'Facebook returned an access or rate-limit response.')
            data = read(page, lambda d: d['seller_search'] and d['query'] == query and (d['cards'] or d['explicit_empty']))
            actual = urlparse(data['url'])
            if (actual.scheme != 'https' or actual.netloc != 'www.facebook.com'
                    or actual.path.rstrip('/') != '/marketplace/you/selling'
                    or parse_qs(actual.query).get('title_search') != [query]):
                raise core.ToolFailure('wrong_page', 'The requested seller-search page was not verified.')
            items = []
            for card in data['cards'][:max_items]:
                if card['title'] in data.get('ambiguous_titles', []):
                    raise core.ToolFailure('ambiguous_card', 'Multiple cards share this title; use a more specific query or browser review.')
                time.sleep(2)
                page.get_by_role('button', name=card['title'], exact=True).last.click()
                panel = read(page, lambda d: d['listing_panel'] and d['item_links'])
                item = item_link(panel['item_links'])
                if not item:
                    raise core.ToolFailure('item_link_unverified', 'No verified item link was found.')
                items.append({**card, **item})
                page.get_by_role('button', name='Close', exact=True).click()
                read(page, lambda d: d['seller_search'] and not d['listing_panel'])
            result = {'ok': True, 'status': 'matched' if items else 'no_match', 'query': query,
                      'search_url': url, 'fetched_at': core.now(), 'fetched_at_seconds': now,
                      'cached': False, 'partial': bool(items), 'visible_cards': len(data['cards']),
                      'coverage': 'Initial rendered cards only; no scrolling or exhaustive inventory claim.',
                      'items': items, 'descriptions_verified': False, 'headless': True}
            state['cache'][key] = result
            core.write_json(state_path, state)
            return result
    except Exception as exc:
        return {'ok': False, 'status': 'blocked' if isinstance(exc, core.ToolFailure) and exc.code == 'session_challenge' else 'unverified',
                'reason': exc.code if isinstance(exc, core.ToolFailure) else 'browser_operation_failed',
                'query': query, 'search_url': url, 'headless': True}


def main():
    parser = argparse.ArgumentParser(description='Headless, bounded Facebook seller search.')
    sub = parser.add_subparsers(dest='command', required=True)
    search = sub.add_parser('search')
    search.add_argument('query')
    search.add_argument('--max-items', type=int, default=3)
    args = parser.parse_args()
    try:
        result = search_owned_listings(args.query, args.max_items)
    except Exception as exc:
        result = core.result_error(exc)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
