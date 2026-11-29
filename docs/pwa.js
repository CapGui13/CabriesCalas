// Installation facultative, sans dépendance, sans collecte ni notifications.
if (BCC_CONFIG.mode === 'github' && window.isSecureContext && 'serviceWorker' in navigator) {
 window.addEventListener('load', () => {
  navigator.serviceWorker.register('./sw.js', {scope:'./', updateViaCache:'none'})
   .catch(error => console.warn('Installation web indisponible :', error.message));
 });
}
