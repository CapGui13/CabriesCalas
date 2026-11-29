// Réseau prioritaire : ne jamais mettre en cache le calendrier, le site dynamique,
// les jetons ni les requêtes GitHub. Seule la page statique hors connexion est stockée.
const CACHE = 'bcc-cabries-offline-v1';
const OFFLINE = new URL('./offline.html', self.registration.scope).href;
self.addEventListener('install', event => {
 event.waitUntil(caches.open(CACHE).then(cache => cache.add(new Request(OFFLINE, {cache:'reload'}))));
});
self.addEventListener('activate', event => {
 event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('bcc-cabries-offline-') && key !== CACHE).map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
 const req = event.request;
 const url = new URL(req.url);
 if (req.method !== 'GET' || req.mode !== 'navigate' || url.origin !== self.location.origin || !url.href.startsWith(self.registration.scope)) return;
 event.respondWith(fetch(req).catch(async () => (await caches.match(OFFLINE, {cacheName:CACHE})) || Response.error()));
});
