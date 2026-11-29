"""Recette indépendante sur les ressources HTTP réelles. Aucun appel GitHub authentifié."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import json
import os

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
out = root / 'audit-output'
out.mkdir(exist_ok=True)
axe = root / 'node_modules' / 'axe-core' / 'axe.min.js'
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(docs)))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'
tabs = ('accueil','club','vie','calendrier','rejoindre')
sizes = [(1920,1080),(1440,900),(1280,720),(768,1024),(640,450),(390,844),(320,568),(844,390)]
report = {'pages': [], 'issues': [], 'links': [], 'stress': [], 'assets': []}
def check(ok, issue):
    if not ok:
        report['issues'].append(issue)
def activate(page, tab):
    page.locator(f'[data-tab={tab}]').click()
    page.locator(f'[data-page={tab}]').wait_for(state='visible')
def inspect_layout(page):
    return page.evaluate("""() => {
      const current=document.querySelector('[data-page]:not([hidden])');
      const visible=e=>e.getClientRects().length && getComputedStyle(e).visibility!=='hidden';
      return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,
      images:[...document.querySelectorAll('.header-logos img, [data-page]:not([hidden]) img')].filter(visible).map(e=>({src:e.currentSrc,ok:e.complete&&e.naturalWidth>0})),
      controls:[...current.querySelectorAll('button,a')].filter(visible).length,
      clipped:[...current.querySelectorAll('[data-edit],.tile p,.day-event-name')].filter(visible).filter(e=>e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflowX==='hidden').map(e=>e.dataset.edit||e.id||e.className)};
    }""")
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w,h in sizes:
            context = browser.new_context(viewport={'width':w,'height':h}, reduced_motion='reduce')
            context.add_init_script(path=str(axe))
            page = context.new_page()
            errors, failed = [], []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('response', lambda r: failed.append((r.status,r.url)) if r.url.startswith(url) and r.status>=400 else None)
            assert page.goto(url).ok
            page.wait_for_function("() => !document.querySelector('#admin-open').disabled")
            for tab in tabs:
                activate(page, tab)
                page.evaluate("""async () => {for(const image of document.querySelectorAll('.header-logos img, [data-page]:not([hidden]) img')){image.loading='eager';try{await image.decode()}catch{}}await document.fonts.ready}""")
                layout = inspect_layout(page)
                tag = f'{w}x{h}/{tab}'
                check(layout['scrollWidth']<=w+1, f'{tag}: débordement horizontal')
                check(all(i['ok'] for i in layout['images']), f'{tag}: image cassée')
                check(not layout['clipped'], f'{tag}: texte tronqué {layout["clipped"]}')
                if (w,h) in [(1440,900),(390,844),(640,450)]:
                    a = page.evaluate("""async () => {const result=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return result.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}))}""")
                    for v in a:
                        report['issues'].append({'page':tag,'axe':v})
                page.screenshot(path=str(out/f'{w}x{h}-{tab}.png'),full_page=True,animations='disabled')
                report['pages'].append({'page':tag,**layout})
            if w==1440:
                for a in page.locator('a[href]').evaluate_all('els=>els.map(e=>e.getAttribute("href"))'):
                    if a.startswith('./'):
                        check(page.request.get(url+a[2:]).ok, f'Lien local absent : {a}')
                    elif a.startswith('#'):
                        check(a[1:] in tabs or a in ('#main','#accueil/contact','#mentions-legales'), f'Fragment inconnu : {a}')
                    else:
                        check(urlparse(a).scheme in ('https','mailto','tel'), f'Schéma non autorisé : {a}')
                    report['links'].append(a)
                activate(page,'club')
                for link in page.locator('.club-gallery-item').all():
                    link.click()
                    page.locator('#club-image-dialog').wait_for(state='visible')
                    check(page.locator('#club-image-full').evaluate('async e=>{try{await e.decode();return e.naturalWidth>0}catch{return false}}'), 'Image agrandie non chargée')
                    page.keyboard.press('Escape')
                    check(not page.locator('#club-image-dialog').is_visible(), 'Échap ne ferme pas la galerie')
            # Le zoom navigateur 200 % réduit approximativement la largeur CSS de moitié.
            # 640x450 est un test de reflow, pas un test de zoom natif.
            if w in (1440,390,320):
                page.evaluate("""() => {
                  clubData.news='Annonce exceptionnelle : '+('Informations importantes concernant le prochain tournoi. '.repeat(15));
                  clubData.newsStart='';clubData.newsEnd='';
                  clubData.lieu='Présentation du club : '+('Texte long avec des informations pratiques. '.repeat(15));
                  clubData.rate0_1='Tarif à confirmer lors de la prochaine réunion du bureau';
                  updatePublic();
                }""")
                for tab in ('accueil','club','rejoindre'):
                    activate(page,tab)
                    layout=inspect_layout(page)
                    check(layout['scrollWidth']<=w+1 and not layout['clipped'], f'Stress {w}/{tab}: débordement ou texte coupé')
                    report['stress'].append({'width':w,'tab':tab,**layout})
                    page.screenshot(path=str(out/f'stress-{w}-{tab}.png'),full_page=True,animations='disabled')
            check(not errors, f'{w}x{h}: erreurs JS {errors}')
            check(not failed, f'{w}x{h}: ressources HTTP {failed}')
            context.close()
        browser.close()
    for name in ('logo-hd','logo-comite-provence','plan-trebillane','photo-trebillane'):
        original=(docs/(name+'.png')).stat().st_size
        optimized=(docs/(name+'-optimized.webp')).stat().st_size
        report['assets'].append({'name':name,'original':original,'optimized':optimized})
        check(optimized<original, f'Image non optimisée: {name}')
finally:
    server.shutdown()
    (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:len(report[k]) for k in ('pages','issues','links','stress','assets')},ensure_ascii=False))
    for issue in report['issues']:
        print(json.dumps(issue,ensure_ascii=False))
assert not report['issues'], 'Anomalies à corriger : consulter audit-output/rapport.json'
