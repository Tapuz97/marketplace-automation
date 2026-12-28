from contextlib import contextmanager
from types import SimpleNamespace
import json

import pytest
from playwright.sync_api import sync_playwright
from marketplace_lister import core, seller_search as seller


@pytest.fixture
def session(tmp_path, monkeypatch):
    monkeypatch.setenv('MARKETPLACE_SELLER_STATE_DIR', str(tmp_path))
    (tmp_path / 'chrome-session.json').write_text('{}')
    monkeypatch.setattr(seller.time, 'sleep', lambda _: None)
    return tmp_path


def fake_browser(monkeypatch, *, empty=False, challenge=False, loading=False, wrong=False, missing_link=False, status=200):
    calls = {'navigate': 0, 'open': 0, 'reads': 0}
    current = {'panel': False, 'url': ''}
    class Locator:
        def __init__(self, name): self.name = name
        @property
        def last(self): return self
        def click(self):
            current['panel'] = self.name != 'Close'
            if current['panel']: calls['open'] += 1
    class Page:
        def goto(self, url, **kwargs):
            calls['navigate'] += 1
            current['url'] = url
            return SimpleNamespace(status=status)
        def get_by_role(self, _, name, **kwargs): return Locator(name)
    def inspect(page):
        calls['reads'] += 1
        return {'url': 'https://www.facebook.com/marketplace/' if wrong else current['url'],
                'query': 'מקרן', 'seller_search': not current['panel'] and not loading,
                'blocked': challenge, 'login': False,
                'cards': [] if empty else [{'title': 'Projector', 'status': 'Sold'}],
                'explicit_empty': empty, 'listing_panel': current['panel'],
                'item_links': ['https://www.facebook.com/marketplace/item/123/'] if current['panel'] and not missing_link else []}
    @contextmanager
    def browser(root): yield Page()
    monkeypatch.setattr(seller, 'chrome_profile', browser)
    monkeypatch.setattr(seller, 'inspect_page', inspect)
    return calls


def test_cache_and_cross_query_limits(session, monkeypatch):
    calls = fake_browser(monkeypatch)
    result = seller.search_owned_listings('מקרן')
    assert result['items'][0]['id'] == '123' and result['headless'] and result['partial']
    assert seller.search_owned_listings('מקרן')['cached']
    assert seller.search_owned_listings('other')['reason'] == 'search_cooldown'
    assert calls['navigate'] == calls['open'] == 1
    assert seller.budget_reason({'attempts': [200000-120]*6}, 200000) == 'hourly_limit'
    assert seller.budget_reason({'attempts': [200000-7200]*12}, 200000) == 'daily_limit'


def test_missing_session_never_launches_browser(session, monkeypatch):
    (session / 'chrome-session.json').unlink()
    calls = fake_browser(monkeypatch)
    assert seller.search_owned_listings('מקרן')['status'] == 'session_required'
    assert calls['navigate'] == 0


@pytest.mark.parametrize('options', [{'challenge': True}, {'status': 429}, {'status': 403}, {'status': 401}])
def test_challenge_stops_future_requests(session, monkeypatch, options):
    calls = fake_browser(monkeypatch, **options)
    assert seller.search_owned_listings('מקרן')['status'] == 'blocked'
    assert seller.search_owned_listings('other')['reason'] == 'challenge_cooldown'
    assert calls['navigate'] == 1


@pytest.mark.parametrize('options', [{'loading': True}, {'wrong': True}, {'missing_link': True}])
def test_failures_never_mean_no_match(session, monkeypatch, options):
    calls = fake_browser(monkeypatch, **options)
    assert seller.search_owned_listings('מקרן')['status'] == 'unverified'
    assert calls['reads'] <= 4


def test_empty_busy_corruption_and_invalid_inputs(session, monkeypatch):
    calls = fake_browser(monkeypatch, empty=True)
    assert seller.search_owned_listings('מקרן')['status'] == 'no_match'
    (session / 'operation.lock').mkdir()
    assert seller.search_owned_listings('other')['status'] == 'busy'
    (session / 'operation.lock').rmdir()
    (session / 'search-state.json').write_text('broken')
    with pytest.raises(json.JSONDecodeError): seller.search_owned_listings('other')
    with pytest.raises(core.ToolFailure): seller.search_owned_listings('')
    with pytest.raises(core.ToolFailure): seller.search_owned_listings('מקרן', 4)
    assert calls['navigate'] == 1
    assert seller.item_link(['https://www.facebook.com/ad_center/?target_id=999']) is None


def test_real_headless_chrome_with_network_isolated_fixture(session, monkeypatch):
    """Exercise actual DOM selectors and panels; no request reaches Facebook."""
    html = '''<div id="root"></div><script>
    const root=document.getElementById('root');
    function show(){root.innerHTML='<input aria-label="Search your listings" value="מקרן">'+
      '<div role="button" aria-label="Projector" onclick="panel()">Projector<br>₪100<br>Sold<br>Listed on Marketplace</div>';}
    function panel(){root.innerHTML='<h2>Your Listing</h2><a href="https://www.facebook.com/marketplace/item/123/">Projector</a><button onclick="show()">Close</button>';}
    show();</script>'''
    @contextmanager
    def browser(root):
        with sync_playwright() as pw:
            instance = pw.chromium.launch(channel='chrome', headless=True)
            try:
                page = instance.new_page()
                page.route('**/*', lambda route: route.fulfill(status=200, body=html, content_type='text/html; charset=utf-8'))
                yield page
            finally: instance.close()
    monkeypatch.setattr(seller, 'chrome_profile', browser)
    result = seller.search_owned_listings('מקרן')
    assert result['ok'], result
    assert result['items'] == [{'title': 'Projector', 'status': 'Sold', 'price_text': '₪100',
                                'id': '123', 'item_url': 'https://www.facebook.com/marketplace/item/123/'}]
