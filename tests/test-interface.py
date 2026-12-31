from playwright.sync_api import sync_playwright
from pathlib import Path
import json,subprocess
import os
root=Path(__file__).resolve().parents[1]/'docs'; default=json.loads(subprocess.check_output(['node','-e',f'console.log(JSON.stringify(require({json.dumps(str(root/"model.js"))}).ADMIN_DEFAULT))']))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']); errs=[]; results=[]
 for w,h in [(1920,920),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(360,640),(320,568),(844,390),(568,320),(320,900)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce');page.on('pageerror',lambda e:errs.append(str(e)))
  html=(root/'index.html').read_text().replace("script-src 'self';", "script-src 'self' 'unsafe-inline';").replace('<link rel="stylesheet" href="./style.css?v=6313edb8">','<style>'+ (root/'style.css').read_text()+'</style>'); html=html.replace('</head>','<script>window.fetch=async (path)=>({ok:true,json:async()=>path.includes("session")?{authenticated:false}:{revision:1,data:'+json.dumps(default)+'}})</script></head>');
  for name in ['model','config','github-store','store','navigation','admin']:
   html=html.replace(('<script src="./config.js?v=abe0ecbe"></script>' if name=='config' else '<script defer src="./'+name+'.js"></script>'),'<script>'+ ("const BCC_CONFIG={mode:'local'};" if name=='config' else (root/(name+'.js')).read_text())+'</script>')
  page.set_content(html);page.wait_for_function("() => (!document.querySelector('#admin-open').disabled)");assert not page.locator('#server-warning').is_visible();assert page.locator('.header-logos .committee-brand').count()==1;assert page.locator('.header-logos .brand img').get_attribute('src')=='./logo-hd.png';assert page.locator('.committee-brand img').get_attribute('src')=='./logo-comite-provence.png';assert page.locator('.header-logos .brand').evaluate("el=>!el.closest('a') && !el.querySelector('a') && el.tabIndex===-1");assert page.locator('.committee-brand').get_attribute('href')=='https://www.bridgecomitedeprovence.com/';assert page.locator('.committee-brand').evaluate("""el=>{const r=el.getBoundingClientRect(),s=getComputedStyle(el);const m=new DOMMatrixReadOnly(s.transform);const [x,y]=s.transformOrigin.split(' ').map(parseFloat);return Math.abs(m.e+24-(parseFloat(s.getPropertyValue('--club-logo-delta'))||0))<.001 && Math.abs(m.a-.75)<.001 && Math.abs(m.d-.75)<.001 && Math.abs(x-el.offsetWidth)<1 && Math.abs(y)<1 && Math.abs(r.width-el.offsetWidth*.75)<1}""")
  assert page.evaluate("""()=>{const group=document.querySelector('.header-logos'),club=group.querySelector('.brand img'),ffb=group.querySelector('.committee-brand'),header=document.querySelector('.top'),nav=header.querySelector('nav'),main=document.querySelector('main');const rect=e=>e.getBoundingClientRect();const current=[club,ffb,header,nav,main].map(rect);const scale=group.style.getPropertyValue('--club-logo-scale'),delta=group.style.getPropertyValue('--club-logo-delta');group.style.setProperty('--club-logo-scale','1');group.style.setProperty('--club-logo-delta','0px');const before=[club,ffb,header,nav,main].map(rect);group.style.setProperty('--club-logo-scale',scale);group.style.setProperty('--club-logo-delta',delta);const eq=(a,b)=>Math.abs(a-b)<.1;return current[0].width>=before[0].width-.1 && eq(current[0].width/current[0].height,before[0].width/before[0].height) && eq(current[1].left-current[0].right,before[1].left-before[0].right) && eq(current[1].top,before[1].top) && eq(current[1].width,before[1].width) && current.slice(2).every((r,i)=>['x','y','width','height'].every(k=>eq(r[k],before[i+2][k]))) && (innerWidth!==1440 || current[0].width>before[0].width)}"""),(w,h,'logo geometry')
  assert page.evaluate("""()=>{const nav=document.querySelector('.top>nav'),header=document.querySelector('.top'),ffb=document.querySelector('.committee-brand'),main=document.querySelector('main');const rect=e=>e.getBoundingClientRect();const before=[nav,header,main,ffb].map(rect),scale=nav.style.getPropertyValue('--header-nav-scale');nav.style.setProperty('--header-nav-scale','1');const base=[nav,header,main,ffb].map(rect);nav.style.setProperty('--header-nav-scale',scale);const eq=(a,b)=>Math.abs(a-b)<.1;const factor=before[0].width/base[0].width;return factor>=.999 && factor<=1.301 && eq(before[0].height/base[0].height,factor) && eq(before[0].right,base[0].right) && before.slice(1).every((r,i)=>['x','y','width','height'].every(k=>eq(r[k],base[i+1][k]))) && (factor<=1.001 || before[0].left>=before[3].right+23.8) && (innerWidth!==1440 || factor>1.01)}"""),(w,h,'menu geometry')
  assert page.evaluate("""()=>{const nav=document.querySelector('.top>nav'),header=document.querySelector('.top'),main=document.querySelector('main'),club=document.querySelector('.brand img'),ffb=document.querySelector('.committee-brand');const rect=e=>e.getBoundingClientRect();const before=[nav,header,main,club,ffb].map(rect),offset=nav.style.getPropertyValue('--header-nav-offset');nav.style.setProperty('--header-nav-offset','0px');const base=[nav,header,main,club,ffb].map(rect);nav.style.setProperty('--header-nav-offset',offset);const eq=(a,b)=>Math.abs(a-b)<.1;const dy=before[0].top-base[0].top;return eq(dy,parseFloat(offset)||0) && dy>=-.1 && dy<=24.1 && eq(before[0].width,base[0].width) && eq(before[0].height,base[0].height) && eq(before[0].left,base[0].left) && before.slice(1).every((r,i)=>['x','y','width','height'].every(k=>eq(r[k],base[i+1][k]))) && (dy<.1 || before[0].bottom<=before[1].bottom-5.8) && (innerWidth!==1440 || dy>0)}"""),(w,h,'menu vertical offset')
  for key in ['accueil','club','vie','calendrier','rejoindre','accueil/contact','club/bureau','club/lieu','vie/cours','vie/speciaux','calendrier/mensuel','calendrier/regulier','calendrier/vendredi','decouvrir','rejoindre/adhesion','rejoindre/tarifs','contact']:
   page.evaluate('(k)=>location.hash=k',key);page.wait_for_timeout(30)
   d=page.evaluate('''()=>({page:document.querySelector('[data-page]:not([hidden])').dataset.page,wide:document.documentElement.scrollWidth>innerWidth,scroll:[...document.querySelectorAll('.page:not([hidden]),.page:not([hidden]) .richbody,.page:not([hidden]) .hero-copy,.page:not([hidden]) .hero')].some(e=>e.scrollHeight>e.clientHeight+2&&['auto','scroll'].includes(getComputedStyle(e).overflowY))})''')
   expected={'decouvrir':'vie','contact':'accueil'}.get(key,key.split('/')[0]);assert d['page']==expected,(key,d);assert page.title()=='Bridge Club de Cabriès-Calas',(key,page.title());
   if expected!='accueil':
    assert page.locator('[data-page]:not([hidden]) .pagehead > .eyebrow, [data-page]:not([hidden]) .pagehead > p').count()==0
    assert page.locator('[data-page]:not([hidden]) .pagehead > .watermark').inner_text()=={'club':'♠','vie':'♥','calendrier':'♦','rejoindre':'♣'}[expected]
    assert page.locator('[data-page]:not([hidden]) .pagehead > h1').inner_text()=={'club':'Le club','vie':'La vie du club','calendrier':'Calendrier','rejoindre':'Tarifs'}[expected]
   if expected=='club':
    assert page.locator('[data-page=club] .flat-content > .panel').count()==2
    assert page.locator('.club-administration .club-section-divider').count()==1
    assert page.locator('.club-administration [data-edit=president]').count()==1
    assert page.locator('.club-administration #club-documents-title').count()==1
    assert page.locator('.club-venue [data-edit=lieu]').inner_text()==default['lieu']
    assert page.locator('.club-venue [data-edit=histoire]').inner_text()==default['histoire']
    assert page.locator('.club-gallery img').count()==2
    if w>=1440 and h>=850:
     assert page.locator('[data-page=club]').evaluate("""el=>[el,el.querySelector('.richbody'),el.querySelector('.flat-content')].every(e=>e.scrollHeight<=e.clientHeight+2) && [...el.querySelectorAll('.club-gallery-item,.club-administration .club-block')].every(e=>e.getBoundingClientRect().bottom<=el.getBoundingClientRect().bottom+2)"""),(w,h,'club sans défilement')
    assert page.locator('.club-gallery img').evaluate_all("els=>els.map(e=>e.getAttribute('src'))")==['./plan-trebillane.png','./photo-trebillane.png']
    if key=='club':
     for image_link in page.locator('.club-gallery-item').all():
      image_link.click()
      assert page.locator('#club-image-dialog').is_visible()
      assert page.locator('#club-image-title').inner_text()==image_link.get_attribute('data-gallery-title')
      page.keyboard.press('Escape')
      assert not page.locator('#club-image-dialog').is_visible()
   assert page.locator('[data-sub], [data-subpage]').count()==0
   assert not d['wide'],(w,h,key,d);
   if w<=700 or (w<=950 and h<=500):
    assert page.evaluate("""()=>[...document.querySelectorAll('.top nav a,.top nav button')].every(e=>e.getBoundingClientRect().height>=44)"""),(w,h,key,'touch navigation')
    assert page.evaluate("""()=>[...document.querySelectorAll('.page:not([hidden]),.page:not([hidden]) .richbody,.page:not([hidden]) .flat-content,.page:not([hidden]) .hero,.page:not([hidden]) .hero-copy')].every(e=>!['auto','scroll'].includes(getComputedStyle(e).overflowY)||e.scrollHeight<=e.clientHeight+2)"""),(w,h,key,'nested scrolling')
    if expected=='calendrier':
     assert page.locator('.cal-day').evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=44)"),(w,h,key,'calendar touch')
    if expected=='accueil':
     assert page.locator('.home-contact-details').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)>=16")
   results.append((w,h,key,d['scroll']))
  if w==1440:
   page.locator('[data-tab=club]').click();page.locator('[data-page=club]').wait_for(state='visible');page.locator('[data-tab=accueil]').focus();page.keyboard.press('Enter');page.wait_for_function("() => (document.activeElement.tagName==='H1' && document.activeElement.closest('[data-page=accueil]')!==null)");page.evaluate('document.activeElement.blur()');
   if os.environ.get('BCC_SCREENSHOTS'): page.screenshot(path=str(Path(os.environ['BCC_SCREENSHOTS'])/'cabries-v9-accueil.png'))
   page.locator('#skip-content').focus();page.keyboard.press('Enter');assert page.evaluate('document.activeElement.id')=='main'
   page.locator('[data-tab=calendrier]').click();page.wait_for_timeout(40);first=page.locator('.cal-day').first;first.focus();page.keyboard.press('ArrowRight');assert page.evaluate('document.activeElement.dataset.date')!=first.get_attribute('data-date');page.keyboard.press('Enter');assert page.locator('.cal-day[aria-pressed=true]').count()==1
   page.evaluate("state=upcoming(); if(state.next){selected=end;month=dateOf(end);month.setUTCDate(1);renderMonth()}");page.locator('[data-tab=accueil]').click();page.wait_for_timeout(40);page.locator('#home-next').click();page.wait_for_timeout(40);assert page.evaluate("!(state.special||state.next)||selected===(state.special||state.next).k")
   assert page.locator('#legal-open').count()==0;assert page.locator('.home h1 em').inner_text()=="Le club organise des tournois les lundis, mardis et jeudis à 14 h 15.";page.evaluate("location.hash='mentions-legales'");page.locator('#legal-dialog').wait_for(state='visible');page.keyboard.press('Escape');assert not page.locator('#legal-dialog').is_visible()
  if w==390:
   page.locator('[data-tab=accueil]').click();page.wait_for_timeout(40);page.screenshot(path=str(Path(os.environ['BCC_SCREENSHOTS'])/'cabries-v9-mobile.png')) if os.environ.get('BCC_SCREENSHOTS') else None
  page.close()
 assert not errs,errs
 print('Configurations:',len(results),'défilement interne détecté:',sum(x[3] for x in results),'erreurs JS:',len(errs));print('Avec défilement:',[x[:3] for x in results if x[3]])
 b.close()
