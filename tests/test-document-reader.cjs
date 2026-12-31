const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--no-sandbox']});try{
for(const [width,height] of [[320,568],[375,667],[1280,720]]){
const p=await b.newPage({viewport:{width,height},reducedMotion:'reduce'});let pending=false,requests=0;
await p.route('**/documents/statuts-2013.html',async r=>{requests++;if(pending){await new Promise(r=>setTimeout(r,350));await r.abort().catch(()=>{});}else if(requests===1)await r.fulfill({status:503,body:'test'});else await r.continue()});
await p.goto('http://127.0.0.1:18799/#club');await p.locator('[data-page=club]').waitFor({state:'visible'});
const a=p.locator('[data-document-reader]').first(),z=p.locator('[data-document-reader]').last(),d=p.locator('#document-dialog'),status=p.locator('#document-status'),article=p.locator('#document-modal-original');const url=p.url();
await a.click();await status.getByText('Le document n’a pas pu être chargé.',{exact:false}).waitFor();assert.equal(await p.locator('#document-standalone').getAttribute('href'),await a.evaluate(e=>e.href));await p.locator('#document-close').click();await d.waitFor({state:'hidden'});
pending=true;await a.click();await status.getByText('Chargement du document…',{exact:true}).waitFor();await p.locator('#document-close').click();await d.waitFor({state:'hidden'});await z.click();await article.waitFor({state:'visible'});await p.waitForTimeout(500);assert.match(await article.innerText(),/REGLEMENT INTERIEUR/);assert.equal(await status.innerText(),'');await p.mouse.click(1,1);await d.waitFor({state:'hidden'});assert(await z.evaluate(e=>document.activeElement===e));
pending=false;await a.click();await article.waitFor({state:'visible'});await p.locator('#document-reader').evaluate(e=>e.scrollTop=e.scrollHeight);assert(await p.locator('#document-reader').evaluate(e=>e.scrollTop>0));assert(await p.locator('#document-close').isVisible());await p.locator('#document-close').click();await d.waitFor({state:'hidden'});let n=requests;await a.click();await article.waitFor({state:'visible'});assert.equal(requests,n);assert.equal(await p.locator('#document-reader').evaluate(e=>e.scrollTop),0);assert.equal(p.url(),url);if(width===1280)await p.screenshot({path:'document-reader-final.png'});await p.close();
}
console.log('3 tailles : panne, relance, fermeture pendant chargement, ancien résultat ignoré, cache, défilement, fermeture extérieure.');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
