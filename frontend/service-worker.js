const CACHE_NAME = "omniadapt-v2";
const FILES_TO_CACHE = [
  "/app",
  "/static/style.css",
  "/static/app.js",
];

// Install: save the files into the cache
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(FILES_TO_CACHE))
  );
});

// Fetch: try the cache first, then the network
self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});