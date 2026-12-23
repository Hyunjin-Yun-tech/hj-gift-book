/* 화면은 네트워크 우선(끊기면 저장본), CDN 라이브러리는 저장본 우선. DB 요청은 건드리지 않는다. */
const CACHE = "gift-v17";
const SHELL = ["./", "./index.html", "./config.js", "./suggest.js", "./manifest.webmanifest", "./icon-192-v2.png", "./img/cover.jpg", "./img/visit.jpg", "./img/transfer.jpg", "./img/loading.jpg"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())) });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin === location.origin) {
    e.respondWith(fetch(r, { cache: "no-cache" }).then(res => {
      if (res.ok) { const c = res.clone(); caches.open(CACHE).then(x => x.put(r, c)) }
      return res;
    }).catch(() => caches.match(r).then(m => m || caches.match("./index.html"))));
    return;
  }
  if (/^(cdn\.jsdelivr\.net|fonts\.(googleapis|gstatic)\.com)$/.test(u.hostname)) {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => {
      if (res.ok || res.type === "opaque") { const c = res.clone(); caches.open(CACHE).then(x => x.put(r, c)) }
      return res;
    })));
  }
});
