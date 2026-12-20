/* sw.js: keeps Petri on the device, so it opens without internet.
   With internet it takes the newest files; without, the stored ones. */
const STORE = "petri-1";
const FILES = ["./", "index.html", "ipad.html", "petri-files.json", "lib/fengari-web.js", "lib/micropython.mjs", "lib/micropython.wasm"];
addEventListener("install", e => e.waitUntil(caches.open(STORE).then(c => c.addAll(FILES)).then(() => skipWaiting())));
addEventListener("activate", e => e.waitUntil(clients.claim()));
let poor = 0;   // no answer a moment ago: use the stored files at once
addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const store = await caches.open(STORE);
    const kept = () => store.match(e.request, { ignoreSearch: true });
    if (Date.now() < poor) { const old = await kept(); if (old) return old; }
    try {
      const r = await fetch(e.request, { signal: AbortSignal.timeout(3000) });
      if (r.ok) { store.put(e.request, r.clone()); return r; }
      throw Error(r.status);
    } catch (err) {
      poor = Date.now() + 60000;
      const old = await kept();
      if (old) return old;
      throw err;
    }
  })());
});
