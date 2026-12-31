const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox']});try{
for(const [width,height] of [[1920,920],[1440,900],[1280,720],[375,667],[320,568]]){
 const p=await b.newPage({viewport:{width,height},reducedMotion:'no-preference'});const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('http://127.0.0.1:18797/');await p.waitForTimeout(600);
 let g=await p.evaluate(()=>{let r=s=>document.querySelector(s).getBoundingClientRect().toJSON();return {section:r('.home-contact'),heading:r('#home-contact-title'),email:r('.home-contact-links a:first-child'),tel:r('.home-contact-links a:last-child'),note:r('.home-contact .note'),addr:r('.home-contact [data-edit=adresse]'),map:r('.home-contact .maplink'),hero:r('.hero-copy'),wide:document.documentElement.scrollWidth>innerWidth}});
 console.log(width,height,g);
 assert(g.email.bottom<=g.tel.top);assert(Math.abs((g.email.left+g.email.right-g.tel.left-g.tel.right)/2)<1);
 assert(g.addr.top-g.note.bottom>=10);assert(g.email.right<=g.section.right+1);assert(g.note.right<=g.section.right+1);assert.equal(g.wide,false);
 if(width>=1200){assert(g.heading.right<=g.email.left);assert(Math.abs(g.heading.top-g.email.top)<5);assert(g.map.bottom<=g.hero.bottom+1)}
 if(width===1920||width===375)await p.screenshot({path:'contact-v6-'+width+'.png',fullPage:true});
 await p.locator('[data-tab=club]').click();await p.waitForTimeout(400);const drawer=p.locator('#archive-dialog');
 for(const method of ['button','escape','outside']){
 await p.locator('#archive-open').click();await p.waitForTimeout(230);const initial=await drawer.boundingBox();assert(initial);
 if(method==='button')await p.locator('#archive-close').click();else if(method==='escape')await p.keyboard.press('Escape');else await p.mouse.click(5,height/2);
 assert(await drawer.evaluate(e=>e.open&&e.classList.contains('archive-closing')));
 await p.waitForTimeout(70);let during=await drawer.boundingBox();assert(during&&during.x>initial.x);
 await drawer.waitFor({state:'hidden',timeout:1500});assert.equal(await p.evaluate(()=>document.activeElement.id),'archive-open');
 }
 assert.deepEqual(errors,[]);await p.close();
}
console.log('5 tailles, 15 fermetures animées vérifiées.');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
