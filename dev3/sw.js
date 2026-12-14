// Ruokaseurannan service worker.
//
// Tehtävä: sovellus aukeaa kotivalikosta nopeasti ja näyttää edes sivun,
// vaikka verkko pätkisi. Tietokantakutsuja (Supabase) EI välimuistiteta,
// joten luvut ovat aina tietokannan mukaiset.
//
// Strategia omille tiedostoille: verkko ensin, välimuisti varalla. Uusi versio
// näkyy siis heti kun verkko toimii, eikä vanhaa versiota jää jumiin.
// Kun tätä tiedostoa muutetaan, nosta VERSION-numeroa.

const VERSION = 'ruoka-dev-v3';
const PRECACHE = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(VERSION).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  const url = new URL(req.url);
  // Vain omat GET-pyynnöt. Supabase, fontit yms. menevät suoraan verkkoon.
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;

  event.respondWith(
    fetch(req)
      .then(res => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then(c => c.put(req, copy));
        }
        return res;
      })
      .catch(() => caches.match(req, { ignoreSearch: true })
        .then(hit => hit || (req.mode === 'navigate' ? caches.match('./index.html') : Response.error())))
  );
});
