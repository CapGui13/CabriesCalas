const pages=[...document.querySelectorAll('[data-page]')],tabs=[...document.querySelectorAll('[data-tab]')];const names=Object.fromEntries(tabs.map(a=>[a.dataset.tab,a.textContent]));let active=pages[0],timer=0,version=0;const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const skip=document.getElementById('skip-content');skip.addEventListener('click',e=>{e.preventDefault();document.getElementById('main').focus();});
const legal=document.getElementById('legal-dialog');document.getElementById('legal-close').addEventListener('click',()=>legal.close());legal.addEventListener('close',()=>{if(location.hash==='#mentions-legales')history.replaceState(null,'','#accueil');});
function route(initial=false){if(location.hash==='#mentions-legales'){if(!legal.open)legal.showModal();return;}const [key,sub]=(location.hash.slice(1)||'accueil').split('/');const next=pages.find(p=>p.dataset.page===(key==='decouvrir'?'vie':key))||pages[0];if(next.dataset.page==='club')prepareClubGallery();clearTimeout(timer);const token=++version;pages.forEach(p=>{p.classList.remove('fade-in','fade-out');if(p!==active){p.hidden=true;p.inert=true}});tabs.forEach(a=>a.dataset.tab===next.dataset.page?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));document.title='Bridge Club de Cabriès-Calas';function show(){if(token!==version)return;const same=active===next;const moveFocus=!initial&&!same&&(active.contains(document.activeElement)||document.activeElement?.closest('[data-tab]'));pages.forEach(p=>{p.hidden=p!==next;p.inert=p!==next;p.classList.remove('fade-in','fade-out')});active=next;next.scrollTop=0;if(!initial&&!same&&matchMedia('(max-width:700px), (max-width:950px) and (max-height:500px)').matches)window.scrollTo(0,0);if(!initial&&!same&&!reduce.matches)next.classList.add('fade-in');if(next.dataset.page==='accueil'&&(key==='contact'||sub==='contact')){const contact=document.getElementById('home-contact');contact.focus({preventScroll:true});contact.scrollIntoView({block:'nearest'});}else if(moveFocus){const heading=next.querySelector('h1');heading.tabIndex=-1;heading.focus({preventScroll:true});}}if(next===active||initial||reduce.matches){show();return;}active.classList.add('fade-out');timer=setTimeout(show,170)}window.addEventListener('hashchange',()=>route());route(true);
let start=clubData.start,end=clubData.end;const parisParts=()=>Object.fromEntries(new Intl.DateTimeFormat('fr-FR',{timeZone:'Europe/Paris',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).filter(x=>x.type!=='literal').map(x=>[x.type,x.value]));const iso=d=>d.toISOString().slice(0,10);const dateOf=s=>new Date(s+'T12:00:00Z');const dateLabel=(d,opts)=>new Intl.DateTimeFormat('fr-FR',{timeZone:'UTC',...opts}).format(d);const cap=s=>s.charAt(0).toUpperCase()+s.slice(1);const longDate=d=>cap(dateLabel(d,{weekday:'long',day:'numeric',month:'long'}));function eventFor(s){if(s<start||s>end||closureFor(clubData,s))return null;const item=clubData.events.find(x=>x.date===s);if(item)return item.cancel?null:{name:item.name,time:formatTime(item.time),minutes:toMinutes(item.time),special:true,kind:'special'};const d=dateOf(s),w=d.getUTCDay(),first=d.getUTCDate()<=7;const index=w===1?(first?0:1):w===2?2:w===4?(first?3:4):-1;const name=index>=0?clubData['reg'+index]:null;return name?{name,time:formatTime(clubData.regtime),minutes:toMinutes(clubData.regtime),special:false,kind:({0:'voyage',1:'octopus',2:'regular',3:'roy',4:'regular'})[index]}:null;}function upcoming(){const p=parisParts(),today=p.year+'-'+p.month+'-'+p.day,mins=Number(p.hour)*60+Number(p.minute);let d=dateOf(today<start?start:today),next=null;for(;iso(d)<=end;d.setUTCDate(d.getUTCDate()+1)){const k=iso(d),e=eventFor(k);if(!e||(k===today&&mins>e.minutes))continue;next={k,e};break;}const specials=clubData.events.map(item=>({k:item.date,e:eventFor(item.date)})).filter(({k,e})=>e?.special&&k>=today&&(k!==today||mins<=e.minutes)).sort((a,b)=>a.k.localeCompare(b.k));return {today,next,special:specials[0]||null,specials};}let state=upcoming(),selected=state.next?.k||end,month=dateOf(selected);month.setUTCDate(1);const by=id=>document.getElementById(id);function specialName(name){return name==='Tournoi du vendredi'?'':name==='Tournoi de la Chandeleur'?'Chandeleur':name;}function renderSpecials(){const items=state.specials,home=by('home-next');home.replaceChildren();if(!items.length){home.textContent='Prochaines dates à venir.';}else{for(const {k,e} of items.slice(0,3)){const row=document.createElement('span'),label=specialName(e.name);row.className='special-date-row';for(const [className,value] of [['special-date',dateLabel(dateOf(k),{day:'numeric',month:'long'})],['special-dot',' · '],['special-time',e.time],['special-label',label?' · '+label:'']]){const cell=document.createElement('span');cell.className=className;cell.textContent=value;if(className==='special-dot')cell.setAttribute('aria-hidden','true');row.append(cell);}home.append(row);}if(items.length>3){const more=document.createElement('span');more.className='special-more';more.textContent='+'+(items.length-3)+' autre'+(items.length>4?'s':'')+' date'+(items.length>4?'s':'');home.append(more);}}const label=items.length===1?'1 rendez-vous à venir.':items.length+' rendez-vous à venir.';by('special-count').textContent=items.length?label:'Aucun tournoi spécial annoncé.';document.querySelectorAll('[data-event-list]').forEach(list=>{list.replaceChildren();if(!items.length){const row=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent='Programme à venir.';dd.textContent='';row.append(dt,dd);list.append(row);}for(const {k,e} of items){const row=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=dateLabel(dateOf(k),{day:'numeric',month:list.dataset.eventList==='short'?'short':'long',year:'numeric'});if(e.name!=='Tournoi du vendredi')dt.textContent+=' · '+e.name;dd.textContent=e.time;row.append(dt,dd);list.append(row);}});}
function homeUpdate(){state=upcoming();renderSpecials();by('home-special').textContent=activeNews(clubData,state.today)||'Cours, animations et moments de jeu.';by('return-today').disabled=!state.next;document.querySelectorAll('.cal-day').forEach(b=>{if(b.dataset.date===state.today)b.setAttribute('aria-current','date');else b.removeAttribute('aria-current');});}homeUpdate();setInterval(homeUpdate,60000);window.addEventListener('focus',homeUpdate);
function cancelledEvent(s){return s>=start&&s<=end&&!closureFor(clubData,s)?clubData.events.find(e=>e.date===s&&e.cancel)||null:null;}
function renderDay(){const ev=eventFor(selected);by('day-title').textContent=longDate(dateOf(selected));const box=by('day-event');box.replaceChildren();const name=document.createElement('div');name.className='day-event-name';const closed=closureFor(clubData,selected),cancelled=cancelledEvent(selected);name.textContent=ev?ev.name:closed?'Club fermé — '+closed.reason:cancelled?'Tournoi annulé — '+cancelled.name:selected<start||selected>end?'Hors période du programme':'Aucun tournoi annoncé';box.append(name);if(ev){const time=document.createElement('div');time.className='day-event-time';time.textContent=ev.time;box.append(time)}document.querySelectorAll('.cal-day').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.date===selected)));}
function renderLegend(){const items=[['regular',clubData.reg2],['voyage',clubData.reg0],['octopus',clubData.reg1],['roy',clubData.reg3],['special','Tournois spéciaux']];if(clubData.reg4!==clubData.reg2)items.splice(1,0,['regular',clubData.reg4]);const legend=by('cal-legend');legend.replaceChildren();for(const [kind,label] of items){const span=document.createElement('span'),dot=document.createElement('i');span.className='kind-'+kind;dot.setAttribute('aria-hidden','true');span.append(dot,document.createTextNode(' '+label));legend.append(span);}const kinds={reg0:'voyage',reg1:'octopus',reg2:'regular',reg3:'roy',reg4:'regular'};for(const [key,kind] of Object.entries(kinds)){document.querySelectorAll('[data-edit="'+key+'"]').forEach(el=>el.classList.add('kind-'+kind,'tournament-label'));}}function renderMonth(){renderLegend();const key=iso(month).slice(0,7);by('month-title').textContent=dateLabel(month,{month:'long',year:'numeric'});by('prev-month').disabled=key===start.slice(0,7);by('next-month').disabled=key===end.slice(0,7);const grid=by('month-grid');grid.replaceChildren();for(const n of ['Lun','Mar','Mer','Jeu','Ven','Sam','Dim']){const el=document.createElement('span');el.className='weekday';el.textContent=n;grid.append(el)}const offset=(month.getUTCDay()+6)%7,days=new Date(Date.UTC(month.getUTCFullYear(),month.getUTCMonth()+1,0)).getUTCDate();const weeks=Math.ceil((offset+days)/7);grid.style.setProperty("--weeks",weeks);for(let i=0;i<weeks*7;i++){const day=i-offset+1;if(day<1||day>days){grid.append(document.createElement('span'));continue;}const d=new Date(Date.UTC(month.getUTCFullYear(),month.getUTCMonth(),day,12)),k=iso(d),ev=eventFor(k),b=document.createElement('button');b.type='button';const closed=closureFor(clubData,k),cancelled=cancelledEvent(k);b.className='cal-day'+(ev?(ev.special?' special':' event')+' kind-'+ev.kind:closed||cancelled?' closed':'');b.dataset.date=k;b.textContent=day;b.setAttribute('aria-label',longDate(d)+(ev?', '+ev.name+' à '+ev.time:closed?', fermé : '+closed.reason:cancelled?', tournoi annulé : '+cancelled.name:k<start||k>end?', hors période du programme':', aucun tournoi annoncé'));if(k===state.today)b.setAttribute('aria-current','date');if(ev){const dot=document.createElement('span');dot.className='dot';dot.setAttribute('aria-hidden','true');b.append(dot);}b.addEventListener('click',()=>{selected=k;renderDay()});b.addEventListener('keydown',e=>{const delta={ArrowLeft:-1,ArrowRight:1,ArrowUp:-7,ArrowDown:7}[e.key];if(delta===undefined)return;const target=dateOf(k);target.setUTCDate(target.getUTCDate()+delta);const other=grid.querySelector('[data-date="'+iso(target)+'"]');if(other){e.preventDefault();other.focus();}});grid.append(b)}renderDay();}
function stepMonth(n){month.setUTCMonth(month.getUTCMonth()+n);const k=iso(month).slice(0,7);if(k<start.slice(0,7)||k>end.slice(0,7)){month.setUTCMonth(month.getUTCMonth()-n);return;}selected=iso(month)<start?start:iso(month);renderMonth();}by('prev-month').addEventListener('click',()=>stepMonth(-1));by('next-month').addEventListener('click',()=>stepMonth(1));function showNextTournament(){state=upcoming();if(!state.next)return;selected=state.next.k;month=dateOf(selected);month.setUTCDate(1);renderMonth();}by('return-today').addEventListener('click',showNextTournament);by('home-next').closest('a').addEventListener('click',()=>{state=upcoming();const target=state.special||state.next;if(!target)return;selected=target.k;month=dateOf(selected);month.setUTCDate(1);renderMonth();});renderMonth();

/* Utiliser les marges existantes du bandeau sans modifier le flux de mise en page. */
function clubLogoGeometry(brand,group,header,nav){
 const below=nav.top>=group.bottom-.5;
 const bottom=below?Math.min(header.bottom-6,nav.top-5):header.bottom-6;
 const vertical=Math.max(0,Math.min(brand.top-header.top-4,bottom-brand.bottom));
 const right=below?header.right-5:nav.left-10;
 const horizontal=Math.max(0,right-(group.right-24));
 const delta=brand.height>0?Math.max(0,Math.min(vertical*2*brand.width/brand.height,horizontal)):0;
 return {scale:brand.width>0?1+delta/brand.width:1,delta};
}
function headerNavScale(nav,header,committeeRight,enabled){
 if(!enabled||nav.width<=0||nav.height<=0)return 1;
 const horizontal=(nav.right-committeeRight-24)/nav.width;
 const vertical=2*Math.min((nav.top+nav.bottom)/2-header.top-5,header.bottom-6-(nav.top+nav.bottom)/2)/nav.height;
 return Math.max(1,Math.min(1.30,horizontal,vertical));
}
function headerNavOffset(nav,header,scale,enabled){
 if(!enabled)return 0;
 return Math.max(0,Math.min(24,header.bottom-6-(nav.top+nav.bottom)/2-nav.height*scale/2));
}
function fitClubLogo(){
 const group=document.querySelector('.header-logos'),brand=group.querySelector('.brand'),header=group.closest('.top'),nav=header.querySelector('nav');
 nav.style.setProperty('--header-nav-scale','1');
 nav.style.setProperty('--header-nav-offset','0px');
 const navRect=nav.getBoundingClientRect(),headerRect=header.getBoundingClientRect(),groupRect=group.getBoundingClientRect();
 const {scale,delta}=clubLogoGeometry(brand.getBoundingClientRect(),groupRect,headerRect,navRect);
 group.style.setProperty('--club-logo-scale',String(scale));
 group.style.setProperty('--club-logo-delta',delta+'px');
 const committeeRight=group.querySelector('.committee-brand').getBoundingClientRect().right;
 const enabled=matchMedia('(min-width:1181px) and (min-height:501px)').matches;
 const navScale=headerNavScale(navRect,headerRect,committeeRight,enabled);
 nav.style.setProperty('--header-nav-scale',String(navScale));
 nav.style.setProperty('--header-nav-offset',headerNavOffset(navRect,headerRect,navScale,enabled)+'px');
}
fitClubLogo();
window.addEventListener('resize',fitClubLogo);
if(typeof ResizeObserver==='function'){
 const logoObserver=new ResizeObserver(fitClubLogo);
 for(const element of document.querySelectorAll('.top,.header-logos,.top nav,.header-logos .brand'))logoObserver.observe(element);
}
document.fonts?.ready.then(fitClubLogo);

/* Galerie du club : lancer le chargement dès la navigation, avant le fondu.
   Réutiliser ensuite l'image optimisée déjà affichée, plutôt que télécharger
   le PNG original à l'ouverture du dialogue. */
function prepareClubGallery(){for(const img of document.querySelectorAll('.club-gallery-item img')){if(img.loading==='lazy'){img.loading='eager';img.decode?.().catch(()=>{});}}}

const clubImageDialog=document.getElementById('club-image-dialog');
const clubImageFull=document.getElementById('club-image-full');
const clubImageTitle=document.getElementById('club-image-title');
for(const link of document.querySelectorAll('.club-gallery-item')){
 link.addEventListener('click',e=>{
  if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||typeof clubImageDialog.showModal!=='function')return;
  e.preventDefault();
  clubImageTitle.textContent=link.dataset.galleryTitle;
  clubImageFull.alt=link.querySelector('img').alt;
  const thumb=link.querySelector('img');
  const source=thumb.currentSrc||thumb.src;
  if(clubImageFull.src!==source)clubImageFull.src=source;
  clubImageDialog.showModal();
 });
}
document.getElementById('club-image-close').addEventListener('click',()=>clubImageDialog.close());
clubImageDialog.addEventListener('click',e=>{if(e.target!==clubImageDialog)return;const r=clubImageDialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)clubImageDialog.close();});

/* Archives : un panneau latéral indépendant de la grille du club. */
const archiveDialog=document.getElementById('archive-dialog'),archiveOpen=document.getElementById('archive-open');
let archiveCloseTimer;
function closeArchive(){
 if(!archiveDialog.open||archiveDialog.classList.contains('archive-closing'))return;
 if(reduce.matches){archiveDialog.close();return;}
 archiveDialog.classList.add('archive-closing');
 archiveCloseTimer=setTimeout(()=>archiveDialog.close(),200);
}
archiveOpen.addEventListener('click',()=>{if(!archiveDialog.open){clearTimeout(archiveCloseTimer);archiveDialog.classList.remove('archive-closing');archiveDialog.showModal();}});
document.getElementById('archive-close').addEventListener('click',closeArchive);
archiveDialog.addEventListener('cancel',e=>{e.preventDefault();closeArchive();});
archiveDialog.addEventListener('click',e=>{if(e.target!==archiveDialog)return;const r=archiveDialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeArchive();});
archiveDialog.addEventListener('animationend',e=>{if(e.target===archiveDialog&&e.animationName==='archive-slide-out'&&archiveDialog.classList.contains('archive-closing'))archiveDialog.close();});
archiveDialog.addEventListener('close',()=>{clearTimeout(archiveCloseTimer);archiveDialog.classList.remove('archive-closing');archiveOpen.focus({preventScroll:true});});

/* Les documents de référence et les comptes rendus restent accessibles via le lien autonome.
   Le lecteur reprend exclusivement le texte et les quelques styles typographiques autorisés. */
const documentDialog=by('document-dialog'),documentReader=by('document-reader'),documentArticle=by('document-modal-original'),documentStatus=by('document-status');
let documentTrigger=null,documentLoad=null;
const documentCache=new Map(),documentTags=new Set(['P','SPAN','BR','SUP','SUB','B','STRONG','I','EM']);
function copyDocumentNode(source){
 if(source.nodeType===Node.TEXT_NODE)return document.createTextNode(source.textContent);
 if(source.nodeType!==Node.ELEMENT_NODE)return document.createDocumentFragment();
 if(!documentTags.has(source.tagName))throw Error('Structure du document inattendue.');
 const node=document.createElement(source.tagName);
 for(const [prop,allowed] of [['fontWeight',['bold']],['fontStyle',['italic']],['textDecoration',['underline']],['textAlign',['center']]])if(allowed.includes(source.style[prop]))node.style[prop]=source.style[prop];
 for(const child of source.childNodes)node.append(copyDocumentNode(child));
 return node;
}
for(const link of document.querySelectorAll('[data-document-reader]'))link.addEventListener('click',async e=>{
 if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||typeof documentDialog.showModal!=='function')return;
 e.preventDefault();if(documentDialog.open)return;
 documentTrigger=link;const url=link.href;
 by('document-dialog-title').textContent=link.dataset.documentReader||link.textContent.trim();
 by('document-standalone').href=url;documentArticle.replaceChildren();documentArticle.hidden=true;documentStatus.textContent='Chargement du document…';
 documentDialog.showModal();documentReader.scrollTop=0;
 const controller=new AbortController();documentLoad=controller;
 try{
  let original=documentCache.get(url);
  if(!original){
   const response=await fetch(url,{signal:controller.signal,credentials:'same-origin'});
   if(!response.ok)throw Error('Document indisponible.');
   const parsed=new DOMParser().parseFromString(await response.text(),'text/html'),source=parsed.querySelector('#document-original');
   if(!source||!source.querySelector('p'))throw Error('Document indisponible.');
   original=document.createDocumentFragment();for(const child of source.childNodes)original.append(copyDocumentNode(child));
   documentCache.set(url,original);
  }
  if(documentLoad!==controller||!documentDialog.open)return;
  documentArticle.replaceChildren(original.cloneNode(true));documentArticle.hidden=false;documentStatus.textContent='';documentReader.scrollTop=0;
 }catch(error){if(documentLoad===controller&&documentDialog.open)documentStatus.textContent='Le document n’a pas pu être chargé. Utilisez le lien ci-dessous pour l’ouvrir.';}
});
by('document-close').addEventListener('click',()=>documentDialog.close());
documentDialog.addEventListener('click',e=>{if(e.target!==documentDialog)return;const r=documentDialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)documentDialog.close();});
documentDialog.addEventListener('close',()=>{documentLoad?.abort();documentLoad=null;documentArticle.replaceChildren();documentArticle.hidden=true;documentTrigger?.focus({preventScroll:true});});
