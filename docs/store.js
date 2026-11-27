let loadWarning='', clubData=copyData(ADMIN_DEFAULT), revision=0;
const localStore={
 async request(path,method='GET',body){
  const res=await fetch('/api/'+path,{method,cache:'no-store',credentials:'same-origin',headers:method==='GET'?{}:{'Content-Type':'application/json','X-BCC-Request':'1'},...(body===undefined?{}:{body:JSON.stringify(body)})});
  let result;try{result=await res.json();}catch{throw Error('Réponse serveur illisible.');}
  if(!res.ok)throw Error(result.error||'Erreur serveur.');return result;
 },load(){return this.request('content');},session(){return this.request('session');},login(password){return this.request('login','POST',{password});},logout(){return this.request('logout','POST',{});},save(data,revision){return this.request('content','PUT',{data,revision});},history(){return this.request('history');},historical(revision){return this.request('history/'+revision);}
};
const store=BCC_CONFIG.mode==='local'?localStore:createGitHubStore(BCC_CONFIG);
