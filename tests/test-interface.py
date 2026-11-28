from playwright.sync_api import sync_playwright
from pathlib import Path
import json,subprocess
import os
root=Path(__file__).resolve().parents[1]/'docs'; default=json.loads(subprocess.check_output(['node','-e',f'console.log(JSON.stringify(require({json.dumps(str(root/"model.js"))}).ADMIN_DEFAULT))']))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']); errs=[]; results=[]
 for w,h in [(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(360,640),(320,568),(844,390),(568,320),(320,900)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce');page.on('pageerror',lambda e:errs.append(str(e)))
  html=(root/'index.html').read_text().replace("script-src 'self';", "script-src 'self' 'unsafe-inline';").replace('<link rel="stylesheet" href="./style.css?v=20261128-logo-club-grand">','<style>'+ (root/'style.css').read_text()+'</style>'); html=html.replace('</head>','<script>window.fetch=async (path)=>({ok:true,json:async()=>path.includes("session")?{authenticated:false}:{revision:1,data:'+json.dumps(default)+'}})</script></head>');
  for name in ['model','config','github-store','store','navigation','admin']:
   html=html.replace('<script defer src="./'+name+'.js"></script>','<script>'+ ("const BCC_CONFIG={mode:'local'};" if name=='config' else (root/(name+'.js')).read_text())+'</script>')
  page.set_content(html);page.wait_for_function("!document.querySelector('#admin-open').disabled");assert not page.locator('#server-warning').is_visible();assert page.locator('.header-logos .committee-brand').count()==1;assert page.locator('.header-logos .brand').evaluate("el=>!el.closest('a') && !el.querySelector('a') && el.tabIndex===-1");assert page.locator('.committee-brand').get_attribute('href')=='https://www.bridgecomitedeprovence.com/';assert page.locator('.committee-brand').evaluate("""el=>{const r=el.getBoundingClientRect(),s=getComputedStyle(el);const m=new DOMMatrixReadOnly(s.transform);const [x,y]=s.transformOrigin.split(' ').map(parseFloat);return Math.abs(m.e+24-(parseFloat(s.getPropertyValue('--club-logo-delta'))||0))<.001 && Math.abs(m.a-.75)<.001 && Math.abs(m.d-.75)<.001 && Math.abs(x-el.offsetWidth)<1 && Math.abs(y)<1 && Math.abs(r.width-el.offsetWidth*.75)<1}""")
  assert page.evaluate("""()=>{const group=document.querySelector('.header-logos'),club=group.querySelector('.brand img'),ffb=group.querySelector('.committee-brand'),header=document.querySelector('.top'),nav=header.querySelector('nav'),main=document.querySelector('main');const rect=e=>e.getBoundingClientRect();const current=[club,ffb,header,nav,main].map(rect);const scale=group.style.getPropertyValue('--club-logo-scale'),delta=group.style.getPropertyValue('--club-logo-delta');group.style.setProperty('--club-logo-scale','1');group.style.setProperty('--club-logo-delta','0px');const before=[club,ffb,header,nav,main].map(rect);group.style.setProperty('--club-logo-scale',scale);group.style.setProperty('--club-logo-delta',delta);const eq=(a,b)=>Math.abs(a-b)<.1;return current[0].width>=before[0].width-.1 && eq(current[0].width/current[0].height,before[0].width/before[0].height) && eq(current[1].left-current[0].right,before[1].left-before[0].right) && eq(current[1].top,before[1].top) && eq(current[1].width,before[1].width) && current.slice(2).every((r,i)=>['x','y','width','height'].every(k=>eq(r[k],before[i+2][k]))) && (innerWidth!==1440 || current[0].width>before[0].width)}"""),(w,h,'logo geometry')
  for key in ['accueil','club','vie','calendrier','rejoindre','accueil/contact','club/bureau','club/lieu','vie/cours','vie/speciaux','calendrier/mensuel','calendrier/regulier','calendrier/vendredi','decouvrir','rejoindre/adhesion','rejoindre/tarifs','contact']:
   page.evaluate('(k)=>location.hash=k',key);page.wait_for_timeout(30)
   d=page.evaluate('''()=>({page:document.querySelector('[data-page]:not([hidden])').dataset.page,wide:document.documentElement.scrollWidth>innerWidth,scroll:[...document.querySelectorAll('.page:not([hidden]),.page:not([hidden]) .richbody,.page:not([hidden]) .hero-copy,.page:not([hidden]) .hero')].some(e=>e.scrollHeight>e.clientHeight+2&&['auto','scroll'].includes(getComputedStyle(e).overflowY))})''')
   expected={'decouvrir':'vie','contact':'accueil'}.get(key,key.split('/')[0]);assert d['page']==expected,(key,d);
   assert page.locator('[data-sub], [data-subpage]').count()==0
   assert not d['wide'],(w,h,key,d);results.append((w,h,key,d['scroll']))
  if w==1440:
   page.locator('[data-tab=accueil]').focus();page.keyboard.press('Enter');page.wait_for_timeout(40);assert page.evaluate("document.activeElement.tagName")=='H1';page.evaluate('document.activeElement.blur()');
   if os.environ.get('BCC_SCREENSHOTS'): page.screenshot(path=str(Path(os.environ['BCC_SCREENSHOTS'])/'cabries-v9-accueil.png'))
   page.locator('#skip-content').focus();page.keyboard.press('Enter');assert page.evaluate('document.activeElement.id')=='main'
   page.locator('[data-tab=calendrier]').click();page.wait_for_timeout(40);first=page.locator('.cal-day').first;first.focus();page.keyboard.press('ArrowRight');assert page.evaluate('document.activeElement.dataset.date')!=first.get_attribute('data-date');page.keyboard.press('Enter');assert page.locator('.cal-day[aria-pressed=true]').count()==1
   page.evaluate("state=upcoming(); if(state.next){selected=end;month=dateOf(end);month.setUTCDate(1);renderMonth()}");page.locator('[data-tab=accueil]').click();page.wait_for_timeout(40);page.locator('#home-next').click();page.wait_for_timeout(40);assert page.evaluate("!state.next||selected===state.next.k")
   assert page.locator('#legal-open').count()==0;assert page.locator('.home h1 em').inner_text()=="Le club organise des tournois les lundis, mardis et jeudis à 14 h 15.";page.evaluate("location.hash='mentions-legales'");page.locator('#legal-dialog').wait_for(state='visible');page.keyboard.press('Escape');assert not page.locator('#legal-dialog').is_visible()
  if w==390:
   page.locator('[data-tab=accueil]').click();page.wait_for_timeout(40);page.screenshot(path=str(Path(os.environ['BCC_SCREENSHOTS'])/'cabries-v9-mobile.png')) if os.environ.get('BCC_SCREENSHOTS') else None
  page.close()
 assert not errs,errs
 print('Configurations:',len(results),'défilement interne détecté:',sum(x[3] for x in results),'erreurs JS:',len(errs));print('Avec défilement:',[x[:3] for x in results if x[3]])
 b.close()
