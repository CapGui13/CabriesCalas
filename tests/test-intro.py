"""Recette réelle HTTP de l'apparition, avec les fichiers publics non injectés."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json, os, base64

ROOT=Path(__file__).resolve().parents[1]/'docs'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
INIT="""(() => {
 window.introObservation = {started:0, ended:0, cls:0, lcp:0};
 let active=false;
 const watcher=new MutationObserver(()=>{
  const current=document.documentElement?.classList.contains('home-intro');
  if(current&&!active){
   window.introObservation.started=performance.now();
   window.introObservation.beforeBody=!document.body;
   window.introObservation.beforePaint=!performance.getEntriesByType('paint').length;
  }
  if(!current&&active)window.introObservation.ended=performance.now();
  active=current;
 });
 watcher.observe(document,{subtree:true,attributes:true,attributeFilter:['class']});
 try{new PerformanceObserver(list=>{for(const e of list.getEntries())if(!e.hadRecentInput)window.introObservation.cls+=e.value;}).observe({type:'layout-shift',buffered:true});}catch{}
 try{new PerformanceObserver(list=>{for(const e of list.getEntries())window.introObservation.lcp=e.startTime;}).observe({type:'largest-contentful-paint',buffered:true});}catch{}
})();"""
try:
    with sync_playwright() as p:
        exe=os.environ.get('CHROMIUM_PATH')
        b=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
        results=[]
        for w,h in [(1440,900),(390,844),(320,568),(844,390)]:
            c=b.new_context(viewport={'width':w,'height':h},reduced_motion='no-preference',service_workers='block');c.add_init_script(INIT)
            page=c.new_page();errors=[];failed=[];requests=[]
            page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:failed.append((r.status,r.url)) if r.url.startswith(url) and r.status>=400 else None)
            assert page.goto(url,wait_until='domcontentloaded').ok
            assert url+'style.css?v=0ad138a2' in requests and url+'config.js?v=abe0ecbe' in requests,requests
            assert page.locator('.home h1').is_visible();assert page.locator('.home-contact a[href^="mailto:"]').is_visible()
            assert page.locator('.home .hero').evaluate("el=>getComputedStyle(el).opacity==='1' && getComputedStyle(el).pointerEvents!=='none'")
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
            intro=page.evaluate("""()=>{const cs=getComputedStyle(document.documentElement,'::before');return {position:cs.position,pointer:cs.pointerEvents,background:cs.backgroundImage,duration:cs.animationDuration,name:cs.animationName,animations:document.getAnimations().map(a=>a.animationName).filter(Boolean)}}""")
            assert intro['position']=='fixed' and intro['pointer']=='none' and intro['duration']=='3s' and intro['name']=='welcome-diagonal',intro
            assert 'top' in intro['background'] and 'right' in intro['background'] and 'rgb(250, 245, 233)' in intro['background'] and intro['animations']==['welcome-diagonal'],intro
            assert page.locator('.home h1').evaluate("el=>getComputedStyle(el).animationName==='none' && getComputedStyle(el).maskImage==='none' && getComputedStyle(el).opacity==='1'")
            assert page.locator('.home .art').evaluate("el=>getComputedStyle(el).animationName==='none' && Number(getComputedStyle(el).opacity)===1")
            for _ in range(90):
                if page.evaluate("()=>introObservation.started>0 && introObservation.ended>0 && !document.documentElement.classList.contains('home-intro')"):break
                page.wait_for_timeout(50)
            else:raise AssertionError(('intro timeout',page.evaluate('introObservation')))
            obs=page.evaluate('introObservation');assert 2900<=obs['ended']-obs['started']<=3900,obs
            assert obs['beforeBody'] and obs['beforePaint'],obs
            assert page.locator('.home h1').evaluate("e=>getComputedStyle(e).maskImage==='none'")
            assert page.locator('.home h1').evaluate("e=>getComputedStyle(e).maskImage==='none' && getComputedStyle(e).opacity==='1'")
            for tab in ('club','vie','calendrier','rejoindre','accueil'):
                page.locator(f'[data-tab={tab}]').click();page.locator(f'[data-page={tab}]').wait_for(state='visible');assert not page.locator('html').evaluate("el=>el.classList.contains('home-intro')")
                assert page.locator('[data-page]:not([hidden])').count()==1
                assert page.locator(f'[data-tab={tab}]').get_attribute('aria-current')=='page'
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            # Navigation avant la fin de l'apparition : l'effet n'est pas une barrière.
            page.reload(wait_until='domcontentloaded');page.locator('[data-tab=club]').click();page.locator('[data-page=club]').wait_for(state='visible');assert not page.locator('html').evaluate("el=>el.classList.contains('home-intro')")
            assert not errors,errors;assert not failed,failed
            c.close();results.append({'viewport':[w,h],'intro_duration_ms':round(obs['ended']-obs['started']),'lcp_ms':obs['lcp'],'cls':obs['cls']})
        # Contrôle des vrais pixels : une seule diagonale crème, du bas gauche au haut droit.
        # Les bords peuvent déjà être crème sur le site révélé : comparer avec les vrais
        # pixels de la page finale, dans deux régions éloignées du front de la diagonale.
        def screenshot_bytes(page):
            return base64.b64encode(page.screenshot()).decode()
        def compare_frames(page,frames,logos):
            return page.evaluate("""async ({frames,logos})=>{
                const images=[];
                for(const raw of frames){
                    const bytes=Uint8Array.from(atob(raw),c=>c.charCodeAt(0));
                    const bitmap=await createImageBitmap(new Blob([bytes],{type:'image/png'}));
                    const canvas=document.createElement('canvas');canvas.width=bitmap.width;canvas.height=bitmap.height;
                    const ctx=canvas.getContext('2d');ctx.drawImage(bitmap,0,0);
                    images.push(ctx.getImageData(0,0,canvas.width,canvas.height));
                }
                const [first,middle,final,reference,referenceAgain]=images;
                const {width:w,height:h}=first;
                if(images.some(img=>img.width!==w||img.height!==h))throw Error('Screenshot dimensions changed');
                const cream=(d,i)=>d[i]===250&&d[i+1]===245&&d[i+2]===233;
                const eq=(a,b,i)=>a[i]===b[i]&&a[i+1]===b[i+1]&&a[i+2]===b[i+2]&&a[i+3]===b[i+3];
                if(logos.length!==2)throw Error('Expected exactly two header logos');
                const bounds=logos.map(logo=>({
                    x0:Math.floor(logo.x*w/logo.viewportWidth),x1:Math.ceil((logo.x+logo.width)*w/logo.viewportWidth),
                    y0:Math.floor(logo.y*h/logo.viewportHeight),y1:Math.ceil((logo.y+logo.height)*h/logo.viewportHeight)
                }));
                if(bounds.some(({x0,x1,y0,y1})=>x0<0||y0<0||x1>w||y1>h||x1<=x0||y1<=y0)||
                   bounds.reduce((area,{x0,x1,y0,y1})=>area+(x1-x0)*(y1-y0),0)>0.10*w*h)throw Error('Unexpected logo bounds');
                // Chromium can round the two composited raster logos by 1–2 RGB levels while
                // removing the transparent overlay layer. Keep exact pixels everywhere else.
                let initialCream=true,stableExact=true,lowerExact=true,upperCream=true,lowerContent=0,upperContent=0;
                let outsideDiffPixels=0,logoDiffPixels=0,maxLogoDelta=0,logoAlphaExact=true;
                for(let y=0;y<h;y++)for(let x=0;x<w;x++){
                    const i=(y*w+x)*4;
                    if(!cream(first.data,i))initialCream=false;
                    if(!eq(reference.data,referenceAgain.data,i))stableExact=false;
                    if(!eq(final.data,reference.data,i)){
                        if(bounds.some(({x0,x1,y0,y1})=>x>=x0&&x<x1&&y>=y0&&y<y1)){
                            logoDiffPixels++;
                            for(let c=0;c<3;c++)maxLogoDelta=Math.max(maxLogoDelta,Math.abs(final.data[i+c]-reference.data[i+c]));
                            if(final.data[i+3]!==reference.data[i+3])logoAlphaExact=false;
                        }else outsideDiffPixels++;
                    }
                    const t=(x/w+1-y/h)/2;
                    if(t<0.30){
                        if(!eq(middle.data,reference.data,i))lowerExact=false;
                        if(!cream(reference.data,i))lowerContent++;
                    }else if(t>0.70){
                        if(!cream(middle.data,i))upperCream=false;
                        if(!cream(reference.data,i))upperContent++;
                    }
                }
                return {initialCream,stableExact,outsideDiffPixels,logoDiffPixels,maxLogoDelta,logoAlphaExact,lowerExact,upperCream,lowerContent,upperContent};
            }""",{'frames':frames,'logos':logos})
        for w,h in [(1440,900),(390,844)]:
            c=b.new_context(viewport={'width':w,'height':h},reduced_motion='no-preference',service_workers='block');p1=c.new_page();p1.goto(url,wait_until='domcontentloaded');p1.evaluate("""()=>{window.diagonal=document.getAnimations().find(a=>a.animationName==='welcome-diagonal');diagonal.pause();diagonal.currentTime=0}""")
            p1.evaluate("async()=>{await document.fonts.ready; await Promise.all([...document.images].filter(i=>i.complete||i.loading!=='lazy').map(i=>i.decode().catch(()=>{})));}")
            first=screenshot_bytes(p1)
            p1.evaluate('()=>diagonal.currentTime=1500');middle=screenshot_bytes(p1)
            terminal=p1.evaluate("""()=>{
                diagonal.currentTime=3000;
                const timing=diagonal.effect.getComputedTiming(),cs=getComputedStyle(document.documentElement,'::before');
                const logos=[...document.querySelectorAll('.brand img, .committee-brand img')].map(img=>{
                    const r=img.getBoundingClientRect(),style=getComputedStyle(img),parent=getComputedStyle(img.parentElement);
                    return {x:r.x,y:r.y,width:r.width,height:r.height,viewportWidth:innerWidth,viewportHeight:innerHeight,opacity:style.opacity,transform:style.transform,parentOpacity:parent.opacity,parentTransform:parent.transform,src:img.currentSrc};
                });
                return {time:diagonal.currentTime,progress:timing.progress,front:cs.getPropertyValue('--welcome-front').trim(),content:cs.content,logos};
            }""")
            assert terminal['time']==3000 and terminal['progress']==1 and terminal['front']=='100%' and terminal['content']!='none',terminal
            final=screenshot_bytes(p1)
            p1.evaluate("async()=>{document.documentElement.classList.remove('home-intro');await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}")
            unanimated=p1.evaluate("""()=>{
                const logos=[...document.querySelectorAll('.brand img, .committee-brand img')].map(img=>{
                    const r=img.getBoundingClientRect(),style=getComputedStyle(img),parent=getComputedStyle(img.parentElement);
                    return {x:r.x,y:r.y,width:r.width,height:r.height,viewportWidth:innerWidth,viewportHeight:innerHeight,opacity:style.opacity,transform:style.transform,parentOpacity:parent.opacity,parentTransform:parent.transform,src:img.currentSrc};
                });
                return {content:getComputedStyle(document.documentElement,'::before').content,logos};
            }""")
            assert unanimated['content']=='none' and unanimated['logos']==terminal['logos'] and len(terminal['logos'])==2,(terminal,unanimated)
            reference=screenshot_bytes(p1);referenceAgain=screenshot_bytes(p1)
            check=compare_frames(p1,[first,middle,final,reference,referenceAgain],terminal['logos'])
            assert check['initialCream'] and check['lowerExact'] and check['upperCream'],check
            assert check['stableExact'] and check['outsideDiffPixels']==0 and check['logoAlphaExact'] and check['maxLogoDelta']<=2,check
            assert check['lowerContent']>100 and check['upperContent']>100,check
            c.close()
        # Un geste au clavier pendant le fondu l'annule et restitue le contraste.
        c=b.new_context(reduced_motion='no-preference',service_workers='block');c.add_init_script(INIT);p1=c.new_page();p1.goto(url,wait_until='domcontentloaded');p1.keyboard.press('Tab');assert not p1.locator('html').evaluate("el=>el.classList.contains('home-intro')");assert p1.locator('#skip-content').evaluate('e=>e===document.activeElement');assert p1.locator('.home h1').evaluate("e=>getComputedStyle(e).maskImage==='none' && getComputedStyle(e).opacity==='1'") and p1.evaluate("getComputedStyle(document.documentElement,'::before').content==='none'");c.close()
        # Un geste de lecture/défilement pendant le fondu l'annule également.
        c=b.new_context(viewport={'width':390,'height':844},reduced_motion='no-preference',service_workers='block');c.add_init_script(INIT);p1=c.new_page();p1.goto(url,wait_until='domcontentloaded');p1.mouse.wheel(0,120);p1.wait_for_timeout(40);assert not p1.locator('html').evaluate("el=>el.classList.contains('home-intro')");assert p1.locator('.home-contact-details').evaluate("e=>getComputedStyle(e).maskImage==='none' && getComputedStyle(e).opacity==='1'") and p1.evaluate("getComputedStyle(document.documentElement,'::before').content==='none'");c.close()
        # L'arrivée directe et le rechargement rejouent le même voile sur chaque page.
        # Les liens profonds sélectionnent toujours leur vraie section avant le premier rendu.
        for w,h in [(1440,900),(390,844)]:
            c=b.new_context(viewport={'width':w,'height':h},reduced_motion='no-preference',service_workers='block');c.add_init_script(INIT)
            for key in ['accueil','club','vie','calendrier','rejoindre']:
                p1=c.new_page();errors=[];p1.on('pageerror',lambda e:errors.append(str(e)))
                for action in ('direct','reload'):
                    p1.goto(url+'#'+key,wait_until='domcontentloaded') if action=='direct' else p1.reload(wait_until='domcontentloaded')
                    assert p1.locator(f'[data-page={key}]').is_visible(),(w,h,key,action)
                    assert p1.locator('[data-page]:not([hidden])').count()==1
                    assert p1.locator(f'[data-tab={key}]').get_attribute('aria-current')=='page'
                    assert p1.evaluate("introObservation.started>0 && introObservation.beforeBody && introObservation.beforePaint"),(key,action,p1.evaluate('introObservation'))
                    assert p1.evaluate("document.getAnimations().filter(a=>a.animationName==='welcome-diagonal').length===1"),(key,action)
                    assert p1.evaluate("getComputedStyle(document.documentElement,'::before').animationDuration==='3s'")
                    assert p1.evaluate("getComputedStyle(document.documentElement,'::before').pointerEvents==='none'")
                    p1.keyboard.press('Tab')
                    assert p1.evaluate("!document.documentElement.classList.contains('home-intro')")
                assert not errors,errors;p1.close()
            c.close()
        # Les ancres qui déplacent volontairement le foyer et la modale juridique restent accessibles.
        c=b.new_context(reduced_motion='no-preference',service_workers='block');c.add_init_script(INIT)
        p1=c.new_page();p1.goto(url+'#accueil/contact');assert p1.locator('#home-contact').evaluate('e=>e===document.activeElement');assert not p1.evaluate("document.documentElement.classList.contains('home-intro')");p1.close()
        p1=c.new_page();p1.goto(url+'#mentions-legales');assert p1.locator('#legal-dialog').is_visible();assert p1.evaluate('introObservation.started')==0;c.close()
        for w,h in [(1440,900),(390,844)]:
            c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce',service_workers='block');c.add_init_script(INIT);p1=c.new_page();p1.goto(url);assert p1.evaluate('introObservation.started')==0
            assert p1.locator('.home .art').evaluate("e=>getComputedStyle(e).animationName==='none' && getComputedStyle(e).maskImage==='none'")
            p1.keyboard.press('Tab');assert p1.locator('#skip-content').evaluate('e=>e===document.activeElement');p1.keyboard.press('Enter');assert p1.locator('#main').evaluate('e=>e===document.activeElement');c.close()
        c=b.new_context(forced_colors='active',service_workers='block');c.add_init_script(INIT);p1=c.new_page();p1.goto(url);assert p1.evaluate('introObservation.started')==0;c.close()
        c=b.new_context(java_script_enabled=False,service_workers='block');p1=c.new_page();p1.goto(url);assert p1.locator('.home h1').is_visible();assert p1.locator('.noscript-note').is_visible();c.close()
        print(json.dumps(results,indent=2));print('4 tailles, 20 routes, navigation précoce, 20 arrivées/rechargements, ancres, réduction de mouvement, clavier et sans JS : OK.')
        b.close()
finally:
    server.shutdown()
