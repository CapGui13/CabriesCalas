// Configuration publique : aucun secret ici. Renseigner le dépôt dédié avant publication.
const BCC_CONFIG = Object.freeze({mode:'github',owner:'CapGui13',repo:'CabriesCalas',branch:'main',path:'docs/data.json'});

// Avant le premier rendu, préparer uniquement l'arrivée directe sur l'accueil.
// Un unique voile blanc purement visuel ; aucune interaction interceptée.
(function(){
 if ((location.hash && location.hash!=='#accueil') || document.hidden
     || matchMedia('(prefers-reduced-motion: reduce), (prefers-contrast: more), (forced-colors: active)').matches
     || typeof CSS==='undefined' || typeof CSS.registerProperty!=='function'
     || !CSS.supports('background-image','linear-gradient(to top right,transparent,#fff)')) return;
 const root=document.documentElement;
 const events=['hashchange','pagehide','pointerdown','keydown','focusin','wheel','touchstart'];
 const finish=()=>{
  root.classList.remove('home-intro');
  for(const name of events)window.removeEventListener(name,finish,true);
 };
 root.classList.add('home-intro');
 for(const name of events)window.addEventListener(name,finish,{capture:true,passive:true,once:true});
 // Expiration indépendante des éventuelles requêtes de calendrier.
 requestAnimationFrame(()=>setTimeout(finish,3150));
})();
