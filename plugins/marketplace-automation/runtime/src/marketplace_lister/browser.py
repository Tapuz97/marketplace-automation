from __future__ import annotations

from contextlib import contextmanager
import os
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

from . import core


def public_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
        raise core.ToolFailure('invalid_url', 'Supply a public HTTP(S) URL without embedded credentials.')
    host = parsed.hostname.lower()
    import ipaddress
    import socket
    if host == 'localhost' or host.endswith(('.localhost', '.local')):
        raise core.ToolFailure('invalid_url', 'Local/private network URLs are not supported.')
    try:
        addresses = socket.getaddrinfo(host, None)
        if any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
            raise core.ToolFailure('invalid_url', 'Local/private network URLs are not supported.')
    except socket.gaierror:
        raise core.ToolFailure('source_unavailable', 'The source hostname could not be resolved.')
    return url


@contextmanager
def page_context():
    with sync_playwright() as pw:
        # Installed Chrome avoids downloading a separate browser on this Windows host.
        # Use MARKETPLACE_BROWSER=chromium to use a Playwright-installed build instead.
        channel = os.environ.get('MARKETPLACE_BROWSER', 'chrome')
        browser = pw.chromium.launch(headless=True, channel=None if channel == 'chromium' else channel)
        context = browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='en-US')
        page = context.new_page()
        page.set_default_timeout(12000)
        page.set_default_navigation_timeout(35000)
        try:
            yield page
        finally:
            context.close()
            browser.close()
