const VERSAO = "biblioteca-v1";
const OFFLINE = "/offline/";

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSAO).then((c) => c.add(OFFLINE)));
  self.skipWaiting();
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== VERSAO).map((k) => caches.delete(k))))
  );
  self.clients.claim();
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin || url.pathname.startsWith("/api/")) return;

  if (url.pathname.startsWith("/static/")) {            // estáticos: cache primeiro
    e.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((r) => {
        const copia = r.clone();
        caches.open(VERSAO).then((c) => c.put(req, copia));
        return r;
      }))
    );
  } else if (req.mode === "navigate") {                  // páginas: rede primeiro, offline se falhar
    e.respondWith(fetch(req).catch(() => caches.match(OFFLINE)));
  }
});
