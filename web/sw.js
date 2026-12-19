/* sw.js: keeps Petri on the device, so it opens without internet.
   With internet it takes the newest files; without, the stored ones. */
const STORE = "petri-1";
const FILES = ["./", "index.html", "petri-files.json", "lib/fengari-web.js", "lib/micropython.mjs", "lib/micropython.wasm"];
addEventListener("install", e => e.waitUntil(caches.open(STORE).then(c => c.addAll(FILES)).then(() => skipWaiting())));
addEventListener("activate", e => e.waitUntil(clients.claim()));
addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const store = await caches.open(STORE);
    try {
      const r = await fetch(e.request, { signal: AbortSignal.timeout(4000) });
      if (r.ok) { store.put(e.request, r.clone()); return r; }
      throw Error(r.status);
    } catch (err) {
      const old = await store.match(e.request, { ignoreSearch: true });
      if (old) return old;
      throw err;
    }
  })());
});
