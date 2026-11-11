// Service worker de EcoPuntos
// Se sirve desde /sw.js para que controle toda la aplicación.
// Cambia VERSION cada vez que modifiques CSS, JS o íconos para forzar la actualización.

const VERSION = 'v10';
const CACHE_BASE = `ecopuntos-base-${VERSION}`;
const CACHE_EXTERNO = `ecopuntos-externo-${VERSION}`;

// Archivos propios que se guardan al instalar
const ARCHIVOS_BASE = [
  '/offline',
  '/static/css/app.css',
  '/static/js/app.js',
  '/static/manifest.webmanifest',
  '/static/iconos/icono-192.png',
  '/static/iconos/icono-512.png',
];

// Librerías externas (Tailwind, fuentes, Chart.js, Leaflet y el mapa)
const ORIGENES_EXTERNOS = [
  'cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com',
  'cdn.jsdelivr.net', 'unpkg.com', 'tile.openstreetmap.org',
];

self.addEventListener('install', evento => {
  evento.waitUntil(caches.open(CACHE_BASE).then(cache => cache.addAll(ARCHIVOS_BASE)));
  self.skipWaiting();
});

// Borra los cachés de versiones anteriores
self.addEventListener('activate', evento => {
  evento.waitUntil(
    caches.keys()
      .then(nombres => Promise.all(
        nombres.filter(n => n.startsWith('ecopuntos-') && ![CACHE_BASE, CACHE_EXTERNO].includes(n))
               .map(n => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', evento => {
  const peticion = evento.request;
  if (peticion.method !== 'GET') return;  // los formularios (POST) siempre van al servidor

  const url = new URL(peticion.url);

  // Páginas: primero el servidor (datos al día); sin conexión, la página de aviso.
  // No se guardan en caché porque muestran datos personales de la sesión.
  if (peticion.mode === 'navigate') {
    evento.respondWith(fetch(peticion).catch(() => caches.match('/offline')));
    return;
  }

  // Archivos propios: respuesta inmediata desde caché y actualización en segundo plano
  if (url.origin === self.location.origin && url.pathname.startsWith('/static/')) {
    evento.respondWith(cacheYActualiza(peticion, CACHE_BASE));
    return;
  }

  // Librerías externas: igual, para que la app cargue rápido y aguante cortes breves
  if (ORIGENES_EXTERNOS.some(o => url.hostname.endsWith(o))) {
    evento.respondWith(cacheYActualiza(peticion, CACHE_EXTERNO));
  }
});

async function cacheYActualiza(peticion, nombreCache) {
  const cache = await caches.open(nombreCache);
  const guardada = await cache.match(peticion);
  const desdeRed = fetch(peticion)
    .then(respuesta => {
      if (respuesta.ok || respuesta.type === 'opaque') cache.put(peticion, respuesta.clone());
      return respuesta;
    })
    .catch(() => guardada);
  return guardada || desdeRed;
}
