const CACHE_NAME = "omniadapt-v4";
const FILES_TO_CACHE = [
  "/app",
  "/static/style.css",
  "/static/app.js",
];

// Install: save the files, and start using this version right away
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(FILES_TO_CACHE))
  );
  self.skipWaiting();
});

// Activate: delete old caches (v1, v2, v3...) so they don't pile up
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((names) =>
        Promise.all(names.filter((n) => n !== CACHE_NAME).map((n) => caches.delete(n)))
      )
      .then(() => self.clients.claim())
  );
});

// Fetch: try the network first (newest files), use the saved copy only when offline
self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return; // let POST requests (answers) go straight through

  event.respondWith(
    fetch(event.request)
      .then((response) => {
        const copy = response.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        return response;
      })
      .catch(() => caches.match(event.request))
  );
});