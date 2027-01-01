/* Klivox service worker: keeps the app working without internet.
   The app's own files and fonts are saved at install. Every file comes from this site; the larger
   instrument samples (sounds/fluidr3/) are saved the first time they load, so every sound you have
   played once also works offline.
   Pages: network first (so updates arrive), then the saved copy. */
const VERSION = 'soniq-v110';
const SHELL = VERSION + '-shell', RUNTIME = 'soniq-runtime';
const PRECACHE = [
 "./",
 "index.html",
 "manifest.webmanifest",
 "favicon.png",
 "icon-180.png",
 "icon-192.png",
 "icon-512.png",
 "icons/icon-bass.svg",
 "icons/icon-clock.svg",
 "icons/icon-guitar.svg",
 "icons/icon-headphones.svg",
 "icons/icon-instruments.svg",
 "icons/icon-intervals.svg",
 "icons/icon-jam-wave.svg",
 "icons/icon-loop.svg",
 "icons/icon-magnifier.svg",
 "icons/icon-map-fretboard.svg",
 "icons/icon-metronome.svg",
 "icons/icon-microphone.svg",
 "icons/icon-music-note.svg",
 "icons/icon-piano.svg",
 "icons/icon-play.svg",
 "icons/icon-practice-target.svg",
 "icons/icon-question-mark.svg",
 "icons/icon-scale-steps.svg",
 "icons/icon-settings-gear.svg",
 "icons/icon-stop.svg",
 "icons/icon-tuner.svg",
 "brand/wood/fretboard.webp",
 "brand/wood/headstock.webp",
 "brand/wood/headstock-6.webp",
 "brand/wood/metronome.webp",
 "brand/wood/microphone.webp",
 "brand/play/kit-red.webp",
 "brand/play/kit-pearl.webp",
 "brand/play/kit-champagne.webp",
 "brand/play/brick.webp",
 "brand/play/concrete.webp",
 "brand/play/cream.webp",
 "brand/play/pad-rubber.webp",
 "brand/play/pad-smoked.webp",
 "brand/play/key-white.webp",
 "brand/play/key-black.webp",
 "brand/play/rosewood.webp",
 "brand/play/gtr-acoustic.webp",
 "brand/play/violin.webp",
 "brand/play/pegs.webp",
 "sounds/hello-mp3.js",
 "brand/play/gtr-electric.webp",
 "brand/inst/drums.webp",
 "brand/inst/beats.webp",
 "brand/inst/bass.webp",
 "brand/inst/keys.webp",
 "brand/inst/gtr.webp",
 "brand/inst/other.webp",
 "brand/practice/ear.webp",
 "brand/practice/neck.webp",
 "brand/practice/theory.webp",
 "brand/styles/acappella.webp",
 "brand/styles/afrobeat.webp",
 "brand/styles/anadolu.webp",
 "brand/styles/ankara.webp",
 "brand/styles/ankarakit.webp",
 "brand/styles/ankarayk.webp",
 "brand/styles/ayyub.webp",
 "brand/styles/baladi.webp",
 "brand/styles/bluegrass.webp",
 "brand/styles/blues.webp",
 "brand/styles/chik.webp",
 "brand/styles/cift.webp",
 "brand/styles/classical.webp",
 "brand/styles/country.webp",
 "brand/styles/custom.webp",
 "brand/styles/dadra.webp",
 "brand/styles/dancehall.webp",
 "brand/styles/drone.webp",
 "brand/styles/dub.webp",
 "brand/styles/ethiojazz.webp",
 "brand/styles/fallahi.webp",
 "brand/styles/flamenco.webp",
 "brand/styles/funk.webp",
 "brand/styles/gospel.webp",
 "brand/styles/greek.webp",
 "brand/styles/hiphop.webp",
 "brand/styles/house.webp",
 "brand/styles/jazz.webp",
 "brand/styles/kars.webp",
 "brand/styles/keherwa.webp",
 "brand/styles/khaleegi.webp",
 "brand/styles/latin.webp",
 "brand/styles/malfuf.webp",
 "brand/styles/maqsum.webp",
 "brand/styles/masmoudi.webp",
 "brand/styles/metal.webp",
 "brand/styles/newwave.webp",
 "brand/styles/persian.webp",
 "brand/styles/pop.webp",
 "brand/styles/psytrance.webp",
 "brand/styles/punk.webp",
 "brand/styles/rave.webp",
 "brand/styles/rbox.webp",
 "brand/styles/reggae.webp",
 "brand/styles/rock.webp",
 "brand/styles/roman.webp",
 "brand/styles/rupak.webp",
 "brand/styles/saidi.webp",
 "brand/styles/samai.webp",
 "brand/styles/sixeight.webp",
 "brand/styles/ska.webp",
 "brand/styles/soul.webp",
 "brand/styles/surf.webp",
 "brand/styles/techno.webp",
 "brand/styles/teental.webp",
 "brand/styles/zaffa.webp",
 "brand/inlay-01.webp",
 "brand/inlay-02.webp",
 "brand/inlay-03.webp",
 "brand/inlay-04.webp",
 "brand/inlay-05.webp",
 "brand/inlay-06.webp",
 "brand/layers-mobile.webp",
 "brand/layers-wide.webp",
 "brand/klivox-icon.webp",
 "brand/klivox-logo.webp",
 "brand/waves-mobile.webp",
 "brand/waves-wide.webp",
 "sounds/vcsl_grand_piano-mp3.js",
 "sounds/rhodes-mp3.js",
 "sounds/bass_flat-mp3.js",
 "sounds/bass_double-mp3.js",
 "sounds/guitar_combo-mp3.js",
 "sounds/guitar_acoustic-mp3.js",
 "sounds/organ_farfisa-mp3.js",
 "sounds/organ_psych-mp3.js",
 "sounds/brass_vsco-mp3.js",
 "sounds/hand-drums-mp3.js",
 "sounds/drum-kit-mp3.js",
 "sounds/crash-mp3.js",
 "sounds/drum_takes-mp3.js",
 "sounds/drums_drs-mp3.js",
 "sounds/klivox-kit-mp3.js",
 "sounds/klivox-loops-mp3.js",
 "sounds/tabla-mp3.js",
 "drums.js",
 "sounds/drum-pad-mp3.js",
 "sounds/pad_studio-mp3.js",
 "sounds/pad_jazz-mp3.js",
 "beats.js",
 "voice.js?v=85",
 "sounds/beats-hiphop-mp3.js",
 "sounds/beats-electro-mp3.js",
 "fonts/fonts.css",
 "fonts/outfit-500-700-latin.woff",
 "fonts/outfit-500-700-latin-ext.woff",
 "fonts/inter-400-600-latin.woff",
 "fonts/inter-400-600-latin-ext.woff",
 "fonts/inter-400-600-cyrillic.woff",
 "fonts/heebo-400-700-hebrew.woff",
 "fonts/noto-sans-arabic-400-700-arabic.woff",
 "fonts/Lora-Italic-Variable.ttf",
 "fonts/IBMPlexMono-SemiBold.ttf",
 "fonts/soniq-accidentals-400-700-music.woff"
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.endsWith('-shell') && k !== SHELL).map(k => caches.delete(k))))
    // up to v37 samples and fonts came from unpkg and Google Fonts: drop those saved copies
    .then(() => caches.open(RUNTIME)).then(c => c.keys().then(reqs => Promise.all(reqs.filter(r => new URL(r.url).origin !== location.origin).map(r => c.delete(r)))))
    .then(() => self.clients.claim()));
});

// the FluidR3 samples never change: the saved copy is enough (kept across app versions)
const IMMUTABLE = /\/sounds\/fluidr3\/[a-z0-9_]+-mp3\.js$/;

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url), base = new URL('./', self.registration.scope).pathname;
  // the test copy lives under this folder but is not this app: never answer it from here, and never save it as the app
  if (url.origin === location.origin && url.pathname.startsWith(base + 'test/')) return;
  if (req.mode === 'navigate') {
    // the page itself: try the network, fall back to the saved app (shared links keep their ?query)
    e.respondWith(fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then(res => {
      if (res.ok && (url.pathname === base || url.pathname === base + 'index.html')) { const copy = res.clone(); caches.open(SHELL).then(c => c.put('index.html', copy)); }
      return res;
    }).catch(() => caches.match('index.html', { ignoreSearch: true }).then(r => r || caches.match('./'))));
    return;
  }
  if (url.origin === location.origin && IMMUTABLE.test(url.pathname)) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(RUNTIME).then(c => c.put(req, copy)); }
      return res;
    })));
    return;
  }
  if (url.origin === location.origin) {
    // the app's own files: answer from the saved copy at once, refresh it in the background
    e.respondWith(caches.match(req).then(hit => {
      const net = fetch(req).then(res => {
        if (res.ok) { const copy = res.clone(); caches.open(SHELL).then(c => c.put(req, copy)); }
        return res;
      }).catch(() => hit);
      return hit || net;
    }));
  }
  // everything else (YouTube and other sites) goes straight to the network
});
