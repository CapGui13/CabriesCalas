from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os
root=Path(__file__).resolve().parents[1]/'docs'
initial=json.loads((root/'data.json').read_text())
mock=r'''
const TEST_INITIAL=__INITIAL__;
window.testState={record:structuredClone(TEST_INITIAL),sha:'a'.repeat(40),writes:0,expired:false};
window.fetch=async (url,o={})=>{
 const s=window.testState;const response=(value,status=200)=>({ok:status<300,status,json:async()=>value});
 const file=(data,sha)=>({type:'file',encoding:'base64',sha,content:btoa(Array.from(new TextEncoder().encode(JSON.stringify(data)),b=>String.fromCharCode(b)).join(''))});
 if(url==='./data.json')return response(TEST_INITIAL);
 if(!url.startsWith('https://api.github.com/repos/test-owner/test-club'))throw Error('URL inattendue');
 if(o.headers.Authorization!=='Bearer fake-valid'||s.expired)return response({},401);
 if(url.endsWith('/test-club'))return response({permissions:{push:true}});
 if(url.includes('/commits?'))return response([{sha:'c'.repeat(40),commit:{committer:{date:'2026-11-27T00:00:00Z'}}},{sha:'d'.repeat(40),commit:{committer:{date:'2026-11-26T00:00:00Z'}}}]);
 if(o.method==='PUT'){const req=JSON.parse(o.body);if(req.sha!==s.sha)return response({},409);s.record=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(req.content),c=>c.charCodeAt(0))));s.sha='b'.repeat(40);s.writes++;return response({content:{sha:s.sha},commit:{sha:'c'.repeat(40)}});}
 return response(url.endsWith('d'.repeat(40))?file(TEST_INITIAL,'a'.repeat(40)):file(s.record,s.sha));
};
'''.replace('__INITIAL__',json.dumps(initial,ensure_ascii=False))
html=(root/'index.html').read_text().replace("script-src 'self';", "script-src 'self' 'unsafe-inline';").replace('<link rel="stylesheet" href="./style.css?v=cd98eeda">','<style>'+(root/'style.css').read_text()+'</style>').replace('</head>','<script>'+mock+'</script></head>')
for name in ['model','config','github-store','store','navigation','admin']:
 source="const BCC_CONFIG={mode:'github',owner:'test-owner',repo:'test-club',branch:'main',path:'docs/data.json'};" if name=='config' else (root/(name+'.js')).read_text()
 html=html.replace(('<script src="./config.js?v=f2a6431b"></script>' if name=='config' else '<script defer src="./'+name+'.js"></script>'),'<script>'+source+'</script>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_default_timeout(5000);errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html);page.wait_for_function("() => (!document.querySelector('#admin-open').disabled)")
 assert not page.locator('#admin-dialog').is_visible();page.locator('#admin-open').click();assert page.locator('#login-dialog').is_visible();assert page.locator('#login-label').inner_text()=='Jeton GitHub'
 def login(token):
  page.locator('#admin-password').fill(token);page.locator('#login-submit').click()
 login('wrong');page.wait_for_function("() => (document.querySelector('#login-status').textContent.includes('invalide'))");assert page.locator('#login-dialog').is_visible();login('fake-valid');page.locator('#admin-dialog').wait_for(state='visible');assert 'GitHub Pages' in page.locator('#admin-mode').inner_text()
 assert page.locator('#admin-nav button').all_text_contents()==['Accueil','Le club','Vie du club','Calendrier','Tarifs','Historique']
 assert page.locator('#admin-fields input[type=email]').count()==1
 assert page.locator('#admin-fields input[type=tel]').count()==1
 assert page.locator('[data-page=rejoindre] .watermark').text_content()=='♣'
 # Vérifier les règles des rendez-vous à partir du programme connu, indépendamment de la date système.
 assert page.evaluate("eventFor('2026-12-07').name")=='Trophée du Voyage'
 assert page.evaluate("eventFor('2026-12-14').name")=='Octopus'
 assert page.evaluate("eventFor('2026-12-03').name")=='Roy René'
 assert page.evaluate("eventFor('2026-12-08').name")=='Ronde de France'
 assert page.evaluate("eventFor('2026-12-11').time")=='16h30'
 assert page.evaluate("eventFor('2027-05-01')") is None
 page.evaluate("clubData.events.find(e=>e.date==='2026-12-11').cancel=true;selected='2026-12-11';month=dateOf('2026-12-01');renderMonth()")
 assert 'Tournoi annulé' in page.locator('#day-event').text_content()
 assert 'tournoi annulé' in page.locator('[data-date="2026-12-11"]').get_attribute('aria-label')
 page.evaluate("clubData.events.find(e=>e.date==='2026-12-11').cancel=false;selected='2027-05-01';renderDay()")
 assert 'Hors période' in page.locator('#day-event').text_content()
 page.evaluate("selected='2026-12-11';renderMonth()")
 page.locator('[data-group="Calendrier"]').click()
 page.locator('#admin-events').get_by_role('button',name='+ Ajouter',exact=True).click()
 assert page.evaluate("document.activeElement.closest('.event-edit')!==null")
 page.locator('.event-edit').last.get_by_role('button',name='Retirer').click()
 page.get_by_role('button',name='+ Ajouter',exact=True).first.click()
 assert page.evaluate("document.activeElement.closest('.closure-edit')!==null")
 closure=page.locator('.closure-edit').first
 closure.locator('input[type=date]').nth(0).fill('2026-12-07');closure.locator('input[type=date]').nth(1).fill('2026-12-11')
 page.locator('#admin-preview').click()
 assert page.evaluate("eventFor('2026-12-07')") is None and page.evaluate("eventFor('2026-12-11')") is None
 assert '3 rendez-vous' in page.locator('#special-count').text_content()
 assert page.evaluate('testState.writes')==0
 page.locator('#preview-return').click();page.locator('.closure-edit button').click();page.locator('[data-group="Accueil"]').click()
 def edit(text):
  page.locator('#admin-fields textarea').nth(1).fill(text)
  assert page.locator('#admin-status').get_attribute('data-tone')=='warning'
 def publish():page.locator('#admin-save').click();page.wait_for_function("() => (!document.querySelector('#admin-save').disabled)")
 edit('Annonce V11 <img src=x onerror=alert(1)>');page.locator('#admin-preview').click();assert page.locator('#preview-bar').is_visible();assert 'Annonce V11' in page.locator('#home-special').inner_text();assert page.locator('#home-special img').count()==0;assert page.evaluate('testState.writes')==0;page.locator('#preview-return').click();publish();assert page.evaluate('testState.writes')==1;assert 'Commit enregistré' in page.locator('#admin-status').inner_text();assert page.locator('#admin-status').get_attribute('data-tone')=='success';assert page.locator('#admin-status').is_visible()
 edit('Brouillon après expiration');page.evaluate('testState.expired=true');publish();assert page.locator('#admin-reconnect').is_visible();assert page.evaluate('testState.writes')==1;page.locator('#admin-reconnect').click();page.evaluate('testState.expired=false');login('fake-valid');page.wait_for_function("() => (!document.querySelector('#login-dialog').open)");assert page.locator('#admin-fields textarea').nth(1).input_value()=='Brouillon après expiration';publish();assert page.evaluate('testState.writes')==2
 page.locator('[data-group="Historique"]').click();page.get_by_role('button',name='Charger',exact=True).last.click();page.wait_for_function("() => (document.querySelector('#admin-group-title').textContent==='Accueil')");assert page.locator('#admin-fields textarea').nth(1).input_value()==initial['data']['news'];assert page.evaluate('testState.writes')==2;publish();assert page.evaluate('testState.writes')==3
 edit('Conflit à conserver');page.evaluate("testState.sha='e'.repeat(40)");publish();assert 'Conflit' in page.locator('#admin-status').inner_text();assert page.locator('#admin-status').get_attribute('data-tone')=='error';assert page.locator('#admin-fields textarea').nth(1).input_value()=='Conflit à conserver';assert page.evaluate('testState.writes')==3
 for width,height in [(390,844),(320,568),(844,390)]:
  page.set_viewport_size({'width':width,'height':height})
  assert page.locator('#admin-status').is_visible() and page.locator('#admin-save').is_visible()
  assert page.evaluate("document.querySelector('#admin-dialog').scrollWidth<=document.querySelector('#admin-dialog').clientWidth+1")
 page.set_viewport_size({'width':1440,'height':900})
 page.locator('#admin-logout').click();assert not page.locator('#admin-dialog').is_visible();assert page.evaluate('store.session().then(x=>x.authenticated)')==False;page.locator('#admin-open').click();assert page.locator('#login-dialog').is_visible();assert not errs,errs;print('Parcours navigateur GitHub simulé réussi : mauvais jeton, connexion, édition, aperçu sans écriture, publication, expiration/reconnexion, restauration, conflit, déconnexion.');b.close()
