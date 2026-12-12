"""Browser regression: python test-mobile-nav.py (requires Playwright and Chromium)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parent / 'public'
with ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(root))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            executable = os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE')
            browser = playwright.chromium.launch(**({'executable_path': executable} if executable else {}))
            page = browser.new_page(viewport={'width': 390, 'height': 844})
            page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(f'http://127.0.0.1:{server.server_port}/') and '/api/' not in route.request.url else route.abort())
            for path in ['/', '/reward.html']:
                page.goto(f'http://127.0.0.1:{server.server_port}' + path)
                menu = page.get_by_role('button', name='导航菜单')
                links = page.locator('#mainNavbar')
                expect(menu).to_have_attribute('aria-controls', 'mainNavbar', timeout=1000)
                expect(links).to_be_hidden()
                page.keyboard.press('Tab')  # Brand.
                page.keyboard.press('Tab')  # Toggle.
                expect(menu).to_be_focused()
                page.keyboard.press('Enter')
                expect(menu).to_have_attribute('aria-expanded', 'true')
                expect(links).to_be_visible()
                page.keyboard.press('Tab')
                expect(links.get_by_role('link', name='首页')).to_be_focused()
                page.keyboard.press('Escape')
                expect(menu).to_have_attribute('aria-expanded', 'false')
                expect(links).to_be_hidden()
                expect(menu).to_be_focused()
                page.keyboard.press('Space')
                expect(links).to_be_visible()
                page.set_viewport_size({'width': 1280, 'height': 840})
                expect(menu).to_be_hidden()
                expect(links).to_be_visible()
                page.set_viewport_size({'width': 390, 'height': 844})
                expect(links).to_be_hidden()
            print('PASS: mobile keyboard menu on index and reward')
    finally:
        server.shutdown()
