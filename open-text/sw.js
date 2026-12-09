// Keeps the CHM 1025 open text on the device so it works offline. Built by build_book.py.
const CACHE = "chm1025-open-text-84b979cad34c";
const ASSETS = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "ch01-chemistry-in-our-lives/", "ch01-chemistry-in-our-lives/index.html", "ch02-chemistry-and-measurements/", "ch02-chemistry-and-measurements/index.html", "ch07-chemical-quantities/", "ch07-chemical-quantities/index.html", "ch02-chemistry-and-measurements/audio/d01.mp3", "ch02-chemistry-and-measurements/audio/d02.mp3", "ch02-chemistry-and-measurements/audio/d03.mp3", "ch02-chemistry-and-measurements/audio/d04.mp3", "ch02-chemistry-and-measurements/audio/d05.mp3", "ch02-chemistry-and-measurements/audio/d06.mp3", "ch02-chemistry-and-measurements/audio/d07.mp3", "ch02-chemistry-and-measurements/audio/d08.mp3", "ch02-chemistry-and-measurements/audio/d09.mp3", "ch02-chemistry-and-measurements/audio/d10.mp3", "ch02-chemistry-and-measurements/audio/d11.mp3", "ch02-chemistry-and-measurements/audio/d12.mp3", "ch02-chemistry-and-measurements/audio/d13.mp3", "ch02-chemistry-and-measurements/audio/d14.mp3", "ch02-chemistry-and-measurements/audio/d15.mp3", "ch02-chemistry-and-measurements/audio/d16.mp3", "ch02-chemistry-and-measurements/audio/d17.mp3", "ch02-chemistry-and-measurements/audio/d18.mp3", "ch02-chemistry-and-measurements/audio/d19.mp3", "ch02-chemistry-and-measurements/audio/d20.mp3", "ch02-chemistry-and-measurements/audio/d21.mp3", "ch02-chemistry-and-measurements/audio/d22.mp3", "ch02-chemistry-and-measurements/audio/d23.mp3", "ch02-chemistry-and-measurements/audio/d24.mp3", "ch02-chemistry-and-measurements/audio/d25.mp3", "ch02-chemistry-and-measurements/audio/d26.mp3", "ch02-chemistry-and-measurements/audio/d27.mp3", "ch02-chemistry-and-measurements/audio/d28.mp3", "ch02-chemistry-and-measurements/audio/d29.mp3", "ch02-chemistry-and-measurements/audio/d30.mp3", "ch02-chemistry-and-measurements/audio/d31.mp3", "ch02-chemistry-and-measurements/audio/s01.mp3", "ch02-chemistry-and-measurements/audio/s02.mp3", "ch02-chemistry-and-measurements/audio/s03.mp3", "ch02-chemistry-and-measurements/audio/s04.mp3", "ch02-chemistry-and-measurements/audio/s05.mp3", "ch02-chemistry-and-measurements/audio/s06.mp3", "ch02-chemistry-and-measurements/audio/s07.mp3", "ch02-chemistry-and-measurements/audio/s08.mp3", "ch02-chemistry-and-measurements/audio/s09.mp3", "ch07-chemical-quantities/audio/d01.mp3", "ch07-chemical-quantities/audio/d02.mp3", "ch07-chemical-quantities/audio/d03.mp3", "ch07-chemical-quantities/audio/d04.mp3", "ch07-chemical-quantities/audio/d05.mp3", "ch07-chemical-quantities/audio/d06.mp3", "ch07-chemical-quantities/audio/d07.mp3", "ch07-chemical-quantities/audio/d08.mp3", "ch07-chemical-quantities/audio/d09.mp3", "ch07-chemical-quantities/audio/d10.mp3", "ch07-chemical-quantities/audio/d11.mp3", "ch07-chemical-quantities/audio/d12.mp3", "ch07-chemical-quantities/audio/d13.mp3", "ch07-chemical-quantities/audio/d14.mp3", "ch07-chemical-quantities/audio/d15.mp3", "ch07-chemical-quantities/audio/d16.mp3", "ch07-chemical-quantities/audio/d17.mp3", "ch07-chemical-quantities/audio/d18.mp3", "ch07-chemical-quantities/audio/d19.mp3", "ch07-chemical-quantities/audio/d20.mp3", "ch07-chemical-quantities/audio/d21.mp3", "ch07-chemical-quantities/audio/d22.mp3", "ch07-chemical-quantities/audio/d23.mp3", "ch07-chemical-quantities/audio/s01.mp3", "ch07-chemical-quantities/audio/s02.mp3", "ch07-chemical-quantities/audio/s03.mp3", "ch07-chemical-quantities/audio/s04.mp3", "ch07-chemical-quantities/audio/s05.mp3", "ch07-chemical-quantities/audio/s06.mp3", "ch07-chemical-quantities/audio/s07.mp3", "ch07-chemical-quantities/audio/s08.mp3"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("chm1025-open-text-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    // pages: try the network first so updates arrive, fall back to the saved copy offline
    e.respondWith(fetch(req).then(res => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); } return res; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match("./"))));
  } else if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    // fonts: use the saved copy, refresh it in the background
    e.respondWith(caches.open(CACHE).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(res => { c.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
  }
});
