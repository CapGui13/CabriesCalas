from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json
import os

root = Path(__file__).resolve().parents[1] / 'docs'
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(root)))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as p:
        engine = os.environ.get('BCC_BROWSER', 'chromium')
        browser = getattr(p, engine).launch()
        for width, height in ((1440, 900), (390, 844), (320, 568), (844, 390)):
            context = browser.new_context(viewport={'width': width, 'height': height}, reduced_motion='reduce')
            page = context.new_page()
            errors, failed = [], []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('response', lambda r: failed.append((r.status, r.url)) if r.url.startswith(url) and r.status >= 400 else None)
            assert page.goto(url).ok
            page.locator('#admin-open').wait_for()
            for tab in ('accueil','club','vie','calendrier','rejoindre'):
                page.locator(f'[data-tab={tab}]').click()
                page.locator(f'[data-page={tab}]').wait_for(state='visible')
                assert page.locator('[data-page]:not([hidden])').count() == 1
                assert page.locator('[data-page]:not([hidden]) h1').count() == 1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), (engine, width, tab)
                assert page.locator(f'[data-tab={tab}]').get_attribute('aria-current') == 'page'
            assert page.locator('html').get_attribute('lang') == 'fr'
            assert page.locator('meta[name=robots]').get_attribute('content') == 'noindex, nofollow'
            assert page.locator('link[rel=manifest]').count() == 1
            manifest = page.request.get(url + 'manifest.webmanifest').json()
            assert manifest['display'] == 'standalone' and manifest['scope'] == './'
            for icon in manifest['icons']:
                assert page.request.get(url + icon['src'].removeprefix('./')).ok
            for name in ('logo-hd','logo-comite-provence','plan-trebillane','photo-trebillane'):
                target = root / (name+'-optimized.webp')
                assert target.is_file() and target.stat().st_size < (root/(name+'.png')).stat().st_size
            assert not errors, (engine, errors)
            assert not failed, (engine, failed)
            if engine == 'chromium':
                page.wait_for_function('() => !!navigator.serviceWorker.controller')
                keys = page.evaluate('async () => (await (await caches.open("bcc-cabries-offline-v1")).keys()).map(x=>x.url)')
                assert keys == [url+'offline.html'], keys
                # Nouvelle navigation réelle, et non simple changement de fragment #rejoindre.
                context.set_offline(True)
                offline = context.new_page()
                response = offline.goto(url + '?offline-test=1', wait_until='domcontentloaded')
                assert response and response.ok and response.from_service_worker
                offline.get_by_role('heading', name='Vous êtes hors connexion').wait_for(state='visible')
                offline.close()
            context.close()
        browser.close()
        print(f'{engine}: 4 dimensions, 20 parcours publics HTTP réussis')
finally:
    server.shutdown()
