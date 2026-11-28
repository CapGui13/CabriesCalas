// Adaptateur GitHub Pages : mémoire par défaut, stockage navigateur uniquement sur consentement.
function createGitHubStore(config, fetcher=globalThis.fetch.bind(globalThis), storage){
 if(storage===undefined){try{storage=globalThis.localStorage;}catch{storage=null;}}
 const storageKey='bcc:github:remember:'+config.owner+'/'+config.repo+':'+config.branch;
 function remembered(){try{return storage?.getItem(storageKey)||'';}catch{return '';}}
 function forget(){try{if(storage)storage.removeItem(storageKey);return true;}catch{return false;}}
 function remember(value){try{if(!storage)return false;storage.setItem(storageKey,value);return true;}catch{return false;}}
 let token='', generation=0;
 const isSHA=s=>typeof s==='string'&&/^[a-f0-9]{40}$/i.test(s);
 function base(){if(!/^[A-Za-z0-9-]+$/.test(config.owner)||!/^[A-Za-z0-9_.-]+$/.test(config.repo)||['.','..'].includes(config.repo)||config.path!=='docs/data.json'||config.branch!=='main')throw Error('Dépôt GitHub non configuré. Utilisez le mode local pour les essais.');return 'https://api.github.com/repos/'+encodeURIComponent(config.owner)+'/'+encodeURIComponent(config.repo);}
 const target=(ref)=>'/contents/'+config.path.split('/').map(encodeURIComponent).join('/')+'?ref='+encodeURIComponent(ref);
 function end(){token='';generation++;}
 function uncertain(){const e=Error('GitHub a peut-être enregistré la modification. Exportez votre brouillon, puis fermez et rouvrez l’administration pour vérifier les contenus avant de republier.');e.code='PUBLICATION_UNCERTAIN';return e;}
 async function request(path,{method='GET',body,credential=token}={}){
  if(!credential)throw Error('Connexion GitHub requise.');
  const url=base()+path, requestGeneration=generation;let res;
  try{res=await fetcher(url,{method,signal:typeof AbortSignal!=='undefined'&&typeof AbortSignal.timeout==='function'?AbortSignal.timeout(20000):undefined,cache:'no-store',redirect:'error',credentials:'omit',headers:{Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',Authorization:'Bearer '+credential,...(body===undefined?{}:{'Content-Type':'application/json'})},...(body===undefined?{}:{body:JSON.stringify(body)})});}catch(e){if(method==='PUT')throw uncertain();throw Error('Connexion à GitHub interrompue ou trop lente. Réessayez.');}
  if(!res.ok){if(res.status===401&&token===credential&&generation===requestGeneration){end();forget();}if(method==='PUT'&&res.status>=500)throw uncertain();const messages={401:'Jeton invalide ou expiré. Reconnectez-vous.',403:'Accès refusé, limite API ou branche protégée. Vérifiez les permissions GitHub.',404:'Dépôt, fichier ou version introuvable, ou accès non autorisé.',409:'Conflit de modifications : exportez votre brouillon, puis rechargez l’administration.',422:'GitHub a refusé la modification. Vérifiez les permissions et la branche.',429:'Limite de requêtes GitHub atteinte.'};const error=Error(messages[res.status]||'GitHub indisponible (HTTP '+res.status+').');error.httpStatus=res.status;throw error;}
  try{return await res.json();}catch(e){if(method==='PUT')throw uncertain();throw Error('Réponse GitHub illisible. Réessayez.');}
 }
 function parse(record){if(record?.version!==1)throw Error('Format de contenus inconnu.');return validateData(record.data);}
 function decode(item){if(item?.size>1000000||item?.type!=='file'||item.encoding!=='base64'||!isSHA(item.sha)||typeof item.content!=='string'||item.content.length>1400000)throw Error('Fichier GitHub invalide.');const bytes=Uint8Array.from(atob(item.content.replace(/\s/g,'')),c=>c.charCodeAt(0));return {data:parse(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes))),revision:item.sha};}
 function encode(data){const bytes=new TextEncoder().encode(JSON.stringify({version:1,data},null,2)+'\n');let s='';for(const b of bytes)s+=String.fromCharCode(b);return btoa(s);}
 async function authenticate(value){base();end();const candidate=String(value).trim();if(!candidate||candidate.length>256)throw Error('Jeton GitHub requis.');const g=generation;const repo=await request('',{credential:candidate});if(repo.permissions?.push!==true)throw Error('Ce compte ne dispose pas des droits d’écriture sur le dépôt.');decode(await request(target(config.branch),{credential:candidate}));if(g!==generation)throw Error('Connexion annulée.');token=candidate;return {authenticated:true};}
 return {
  async load(){if(token)return decode(await request(target(config.branch)));const res=await fetcher('./data.json',{cache:'no-store',credentials:'omit'});if(!res.ok)throw Error('Contenus publiés indisponibles.');return {data:parse(await res.json()),revision:null};},
  async session(){return {authenticated:!!token};},
  async login(value,keep=false){await authenticate(value);const persisted=keep?remember(token):forget();return {authenticated:true,persistenceWarning:persisted?'':keep?'Connexion réussie, mais le navigateur bloque la mémorisation du jeton.':'Connexion réussie, mais la suppression du jeton enregistré a échoué.'};},
  async restore(){if(token)return {authenticated:true};const saved=remembered();if(!saved)return {authenticated:false};try{return await authenticate(saved);}catch(e){if(e.httpStatus===401||/droits d’écriture|Jeton GitHub requis/.test(e.message))forget();return {authenticated:false,message:e.message};}},
  async logout(){end();return {authenticated:false,persistenceWarning:forget()?'':'Le jeton enregistré n’a pas pu être effacé. Supprimez les données de ce site dans le navigateur.'};},
  async save(data,revision){if(!token||!isSHA(revision))throw Error('Reconnectez-vous et rechargez les contenus avant de publier.');const checked=validateData(data),credential=token,g=generation;const current=decode(await request(target(config.branch),{credential}));if(g!==generation)throw Error('Session modifiée : reconnectez-vous avant de publier.');if(current.revision!==revision)throw Error('Conflit : le fichier a changé. Exportez votre brouillon puis rechargez l’administration.');const result=await request('/contents/'+config.path,{method:'PUT',credential,body:{message:'Site du club : mise à jour des contenus',content:encode(checked),sha:revision,branch:config.branch}});if(!isSHA(result?.content?.sha)||!isSHA(result?.commit?.sha))throw uncertain();return {data:checked,revision:result.content.sha,commit:result.commit.sha};},
  async history(){const list=await request('/commits?sha='+encodeURIComponent(config.branch)+'&path='+encodeURIComponent(config.path)+'&per_page=30');if(!Array.isArray(list))throw Error('Historique illisible.');return {revisions:list.filter(c=>isSHA(c.sha)).map((c,i)=>({revision:c.sha,updatedAt:c.commit?.committer?.date||c.commit?.author?.date,current:i===0}))};},
  async historical(id){if(!isSHA(id))throw Error('Révision invalide.');return decode(await request(target(id)));}
 };
}
if(typeof module!=='undefined')module.exports={createGitHubStore};
