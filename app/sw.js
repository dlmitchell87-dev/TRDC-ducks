// Twin Rivers Duck Club app: network first so members always get the morning run,
// falling back to the last copy when there's no signal in the blind.
const CACHE = "trdc-v1";
const CORE = ["./", "index.html", "manifest.webmanifest", "logo.webp", "flyway.webp", "wma_map.webp",
              "hero-poster.webp", "icons/icon-192.png", "icons/apple-touch-icon.png"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || r.headers.has("range")) return;   // let video range requests pass straight through
  const u = new URL(r.url);
  const ours = u.origin === location.origin, fonts = /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  if (!ours && !fonts) return;
  const key = ours ? u.pathname.replace(/^.*\//, "") || "./" : r;   // ignore ?v= busting for the offline copy
  e.respondWith(fetch(r).then(res => {
    if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(CACHE).then(c => c.put(ours ? new Request(new URL(key, location.href)) : r, cp)); }
    return res;
  }).catch(() => caches.match(ours ? new URL(key, location.href).href : r, {ignoreSearch: true})
      .then(m => m || caches.match("index.html"))));
});
