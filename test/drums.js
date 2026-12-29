/* Klivox drum kit: a playable kit seen from the drummer's seat.
   Three kits to choose from, each loaded when chosen: rock = Karoryfer Big Rusty Drums (CC0), studio = DRSKit (DrumGizmo, CC BY 4.0;
   its rimshot from Karoryfer Frankensnare, CC0), jazz = Virtuosity Drums (CC0).
   Low latency: plays on pointerdown (not click), one finger per pointer, each sample starts past the MP3 encoder's silent lead,
   a hit makes only two audio nodes. Samples decode one by one, loud layers first, so the page never freezes.
   A hit that cannot sound this instant (sound still asleep, sample still decoding) plays the moment it can.
   iPhone: sound may only start from a finished touch, so until it runs every touchend / click tries again.
   Accessible: every drum is a real button with a name; Enter or Space plays the focused drum,
   letter keys play the whole kit (they follow the key's place on the keyboard, so Hebrew layout works too).
   mount(host, { audio, dest, T }) — audio() returns the app's AudioContext, dest() the node to play into. */
(function () {
  'use strict';
  // the kit is one rendered picture (tools/render/drums.py). x, y: centre of each playable head or cymbal in % of the stage,
  // w, h: its size, as the renderer measured it. The stage is 2:1.
  const PADS = [
    { id: 'hh-open',   name: 'הייהט פתוח', kind: 'cym', x: 11.6, y: 25.0, w: 13.55, h: 25.03, key: 'KeyQ', pan: -0.4 },
    { id: 'crash',     name: 'קראש',       kind: 'cym', x: 28.2, y: 20.5, w: 18.5, h: 34.48, key: 'KeyW', pan: -0.3 },
    { id: 'tom-hi',    name: 'טום גבוה',   kind: 'drum', x: 45.6, y: 22.63, w: 14.6, h: 26.67, key: 'KeyE', pan: -0.1 },
    { id: 'tom-mid',   name: 'טום אמצעי',  kind: 'drum', x: 62.6, y: 23.0, w: 15.8, h: 28.87, key: 'KeyR', pan: 0.1 },
    { id: 'ride',      name: 'רייד',       kind: 'cym', x: 82.0, y: 25.5, w: 22.33, h: 41.98, key: 'KeyT', pan: 0.35, bell: 0.3 },
    { id: 'hh-closed', name: 'הייהט סגור', kind: 'cym', x: 13.6, y: 63.01, w: 16.6, h: 29.58, key: 'KeyA', pan: -0.4, hat: true },
    { id: 'snare',     name: 'סנר',        kind: 'drum', x: 32.6, y: 64.49, w: 17.4, h: 30.72, key: 'KeyS', pan: -0.12 },
    // the metal shell under the head: a rimshot of its own, a real button, so keys and screen readers have it too.
    // v103: the shell in the picture is deeper (tools/snare-deep.py), and the whole head is only snare, so the two are easy to tell apart
    { id: 'rimshot',   name: 'רים-שוט',    kind: 'rim',  x: 32.6, y: 88.4, w: 17.4, h: 16.6, key: 'KeyD', pan: -0.12 },
    { id: 'kick',      name: 'בס דראם',    kind: 'kick', x: 54.2, y: 76.88, w: 23.5, h: 42.24, key: 'KeyB', pan: 0, alt: 'KeyV' },
    { id: 'tom-floor', name: 'טום רצפה',   kind: 'drum', x: 79.0, y: 68.42, w: 20.6, h: 36.71, key: 'KeyF', pan: 0.28 },
    { id: 'hh-pedal',  name: 'פדל הייהט',  kind: 'pedal', x: 13.6, y: 91.5, w: 12.6, h: 8.6, key: 'KeyZ', pan: -0.4, hat: true }
  ];
  const keyLabel = code => code.replace('Key', '');
  // decode order: the drums a first tap is most likely to land on, loud layer before soft
  const FIRST = ['kick', 'snare', 'hh-closed', 'hh-pedal', 'hh-open', 'crash', 'ride', 'tom-hi', 'tom-mid', 'tom-floor', 'ride-bell', 'rimshot'];
  const rank = k => { const i = FIRST.indexOf(k.replace(/^dk-|-soft$/g, '')); return (i < 0 ? 50 : i) + (/-soft$/.test(k) ? 100 : 0); };
  const buf = {}, pend = {};

  function b64ToBuf(uri) {
    const b64 = uri.slice(uri.indexOf(',') + 1);
    if (Uint8Array.fromBase64) { try { return Uint8Array.fromBase64(b64).buffer; } catch (e) { /* use the loop below */ } }
    const bin = atob(b64), arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    return arr.buffer;
  }
  // where the sound really starts: past the encoder's silence (browsers trim different amounts of it; measuring covers them all)
  function leadOf(b) {
    const d = b.getChannelData(0), n = Math.min(d.length, Math.floor(b.sampleRate * 0.3)); let pk = 0;
    for (let i = 0; i < n; i++) { const v = Math.abs(d[i]); if (v > pk) pk = v; }
    const th = pk * 0.02; let i = 0;
    while (i < n && Math.abs(d[i]) < th) i++;
    return i >= n ? 0 : Math.max(0, i / b.sampleRate - 0.0005);
  }
  function decode(ac, data) {
    return new Promise(res => {
      let done = false; const ok = b => { if (done) return; done = true; b.lead = leadOf(b); res(b); }, no = () => { if (!done) { done = true; res(null); } };
      try { const p = ac.decodeAudioData(b64ToBuf(data), ok, no); if (p && p.then) p.then(ok, no); } catch (e) { no(); }
    });
  }
  const KITS = {
    studio: { name: 'אולפן', src: '../sounds/pad_studio-mp3.js', data: () => (window.KLIVOX_PADS || {}).studio },
    rock: { name: 'רוק', src: '../sounds/drum-pad-mp3.js', data: () => window.SONIQ_PADKIT },
    jazz: { name: "ג'אז", src: '../sounds/pad_jazz-mp3.js', data: () => (window.KLIVOX_PADS || {}).jazz }
  };
  // a load that failed (offline) is forgotten, so choosing or opening the kit again tries again
  function loadScript(kit) {
    const K = KITS[kit]; if (K.data()) return Promise.resolve(true);
    if (!K.script) K.script = new Promise(res => {
      const s = document.createElement('script'); s.src = K.src; s.async = true;
      s.onload = () => res(!!K.data()); s.onerror = () => { s.remove(); res(false); };
      document.head.appendChild(s);
    }).then(ok => { if (!ok) K.script = null; return ok; });
    return K.script;
  }
  // one sample, decoded once and shared; null when it cannot be had right now. Kept under "kit:sample"
  function want(ac, kit, k) {
    const id = kit + ':' + k; if (buf[id]) return Promise.resolve(buf[id]);
    return pend[id] || (pend[id] = loadScript(kit).then(ok => { const d = ok && KITS[kit].data()[k]; return d ? decode(ac, d) : null; })
      .then(b => { delete pend[id]; if (b) buf[id] = b; return b; }));
  }
  const ready = kit => !!KITS[kit].data() && Object.keys(KITS[kit].data()).every(k => buf[kit + ':' + k]);
  // the whole kit, one sample after the other: the page stays free to answer touches in between,
  // and the kit is playable after the first few samples instead of after all of them
  function loadAll(ac, kit) {
    const K = KITS[kit];
    return K.all || (K.all = loadScript(kit).then(async ok => {
      let n = 0;
      if (ok) for (const k of Object.keys(K.data()).sort((x, y) => rank(x) - rank(y))) if (await want(ac, kit, k)) n++;
      K.all = null; return n;
    }));
  }

  /* where a touch belongs. x, y in % of the picture, as the right-handed kit is drawn. A finger covers far more than the point the
     phone reports, so the drum nearest to that point plays, up to `reach` (in % of the width) outside its edge: no dead gaps.
     The metal side of the snare starts at its hoop and goes down to the floor; the whole head above it is snare. */
  const gap = (p, x, y) => {
    const dx = x - p.x, dy = (y - p.y) / 2, a = p.w / 2, b = p.h / 4;
    if (p.kind === 'pedal') { const l = x < p.x ? 13 : a, ex = Math.abs(dx) - l, ey = Math.abs(dy) - b; return Math.max(ex, ey) <= 0 ? Math.max(ex, ey) : Math.hypot(Math.max(ex, 0), Math.max(ey, 0)); }
    const k = Math.hypot(dx / a, dy / b); return k <= 1 ? (k - 1) * Math.min(a, b) : Math.hypot(dx, dy) * (1 - 1 / k);
  };
  function padAt(x, y, reach) {
    const sn = PADS.find(p => p.id === 'snare'), rim = PADS.find(p => p.id === 'rimshot'); let best = null, bd = Infinity;
    for (const p of PADS) { if (p === rim) continue; const d = gap(p, x, y); if (d < bd) { bd = d; best = p; } }
    const dx = (x - sn.x) / (sn.w / 2), hoop = sn.y + (Math.abs(dx) < 1 ? sn.h / 2 * Math.sqrt(1 - dx * dx) - 1.4 : 4);
    if (Math.abs(dx) < 1.14 && y > hoop && (best === sn || bd > 0.6)) return rim;
    return bd <= reach ? best : null;
  }

  function mount(host, opt) {
    const T = opt.T || (s => s), audio = opt.audio;
    let kit = 'studio'; try { const v = localStorage.getItem('klivox-drums-kit'); if (KITS[v]) kit = v; } catch (e) { /* no storage */ }
    // side of the kit: 1 = right-handed (hi-hat on the left), -1 = left-handed (mirrored). Saved on this device
    let side = opt.lefty ? -1 : 1;
    try { const v = localStorage.getItem('soniq-drums-side'); if (v === 'left') side = -1; else if (v === 'right') side = 1; } catch (e) { /* no storage */ }
    let ac = null, kitBus = null, sess = null, armed = false, stuck = false, lastCT = -1, lastAt = 0, waiting = [];
    const voices = {}, outs = {}; // pad id -> playing voices (for choke and the voice cap), pad id -> its output node
    // the kit is on screen (a fixed full-screen box has no offsetParent, so ask for that case by name)
    const live = () => root.isConnected && (root.offsetParent !== null || root.classList.contains('is-full'));

    function graph() {
      ac = audio(); if (!ac) return null;
      if (!kitBus) {
        kitBus = ac.createGain(); kitBus.gain.value = 0.9; kitBus.connect(opt.dest ? opt.dest() : ac.destination);
        // one panner per drum, made once: a hit then only needs a source and a gain
        PADS.forEach(p => { let o = kitBus; if (p.pan && ac.createStereoPanner) { o = ac.createStereoPanner(); o.pan.value = side * p.pan; o.connect(kitBus); } outs[p.id] = o; });
        ac.addEventListener('statechange', onState); onState();
      }
      return ac;
    }
    function wake() {
      const a = graph(); if (!a) return null;
      // iPhone: play even with the silent switch on, like any music app. stop() puts the old value back,
      // because "playback" ends a running microphone (the tuner)
      try { const as = navigator.audioSession; if (as && as.type !== 'playback') { if (sess == null) sess = as.type; as.type = 'playback'; } } catch (e) { /* not supported */ }
      const now = performance.now();
      if (a.state !== 'running') { try { const p = a.resume(); if (p && p.then) p.then(flush, () => {}); } catch (e) { /* not allowed yet */ } return a; }
      if (!stuck && a.currentTime === lastCT && now - lastAt > 400) {
        // iPhone, back from another app or a call: the context says "running" but its clock stands still. Restart it.
        stuck = true; const go = () => { stuck = false; flush(); };
        try { a.suspend().then(() => a.resume()).then(go, go); } catch (e) { go(); }
      }
      lastCT = a.currentTime; lastAt = now;
      return a;
    }
    // iPhone lets sound start only from a finished touch (touchend, click), not from the finger landing.
    // While the context is not running, every such moment tries again and plays one silent sample to open the output.
    const ENDS = ['pointerup', 'touchend', 'click', 'keydown'];
    function unlock() {
      if (!live()) return;
      const a = wake(); if (!a || a.state === 'running') return;
      try { const s = a.createBufferSource(); s.buffer = a.createBuffer(1, 1, 22050); s.connect(a.destination); s.start(0); } catch (e) { /* ignore */ }
    }
    function arm(on) {
      if (on === armed) return; armed = on;
      ENDS.forEach(t => on ? document.addEventListener(t, unlock, { capture: true, passive: true }) : document.removeEventListener(t, unlock, true));
    }
    function onState() { if (ac.state === 'running') { arm(false); flush(); } else arm(true); }
    document.addEventListener('visibilitychange', () => { if (!document.hidden && ac && live()) wake(); });

    // fade a voice out and stop it. The gain is known, so nothing is read back from the node (that can click in Safari),
    // and a voice is never faded twice
    function stopVoice(v, fade) {
      if (v.dead) return; v.dead = true; const at = ac.currentTime;
      try { v.g.gain.setValueAtTime(v.gain, at); v.g.gain.linearRampToValueAtTime(0, at + fade); v.src.stop(at + fade + 0.01); } catch (e) { /* already stopped */ }
    }
    // w: { pad, key, base, gain, at }. false = cannot sound yet
    function fire(w) {
      if (!ac || ac.state !== 'running' || stuck) return false;
      const b = buf[w.kit + ':' + w.key] || buf[w.kit + ':' + w.base]; if (!b) return false; // the soft layer may still be decoding: the loud one, played quietly, is better than a wait
      const id = w.pad.id, s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; g.gain.value = w.gain;
      s.connect(g); g.connect(outs[id]); s.start(0, b.lead || 0);
      // a closed hat or the pedal closes the open hat: 30 ms is fast enough to feel shut and slow enough not to click
      if (w.pad.hat) (voices['hh-open'] || []).forEach(v => stopVoice(v, 0.03));
      const list = voices[id] || (voices[id] = []), v = { src: s, g, gain: w.gain };
      list.push(v);
      s.onended = () => { const i = list.indexOf(v); if (i >= 0) list.splice(i, 1); try { s.disconnect(); g.disconnect(); } catch (e) { /* gone */ } };
      // cymbals ring long, so a fast ride pattern keeps more of them before the oldest is faded
      if (list.length > (w.pad.kind === 'cym' ? 6 : 4)) stopVoice(list.shift(), 0.05);
      return true;
    }
    // hits that could not sound at once: each plays the moment the context runs and its sample is decoded,
    // and is dropped when it has become too old to belong to the tap
    function flush() { const now = performance.now(); waiting = waiting.filter(w => now - w.at < 600 && !fire(w)); }
    // r: 0 at the centre of the drum, 1 at its edge. null = keyboard or screen reader
    function hit(pad, r) {
      if (!wake()) return;
      // on a small screen few fingers land in the exact middle, so most of the head is a full stroke
      let hard = r == null || r < 0.8, gain = r == null ? 0.95 : 1 - 0.25 * r * r;
      let name = pad.id;
      if (pad.kind === 'rim') { hard = true; gain = 0.95; }
      if (pad.bell && r != null && r < pad.bell) name = 'ride-bell';
      const base = 'dk-' + name, w = { pad, kit, key: base + (hard ? '' : '-soft'), base, gain, at: performance.now() };
      if (!fire(w)) {
        waiting = waiting.filter(x => x.pad !== pad); waiting.push(w); // one waiting hit per drum: a burst of the same sample would only be louder
        if (!buf[kit + ':' + base]) want(ac, kit, base).then(flush);
      }
      flash(pad);
    }

    /* ---------- the stage ---------- */
    host.textContent = '';
    const root = el('div', 'dk');
    const stage = el('div', 'dk-stage'); stage.setAttribute('dir', 'ltr'); stage.setAttribute('role', 'group'); stage.setAttribute('aria-label', T('מערכת תופים'));
    const btns = {};
    const photo = el('span', 'dk-photo'); photo.setAttribute('aria-hidden', 'true'); stage.appendChild(photo);
    PADS.forEach(p => {
      const b = el('button', 'dk-pad dk-' + p.kind + ' dk-' + p.id);
      b.type = 'button'; b.dataset.pad = p.id;
      place(b, p); b.style.top = (p.y - p.h / 2) + '%'; b.style.width = p.w + '%'; b.style.height = p.h + '%';
      b.setAttribute('aria-label', T(p.name) + ', ' + T('מקש') + ' ' + keyLabel(p.key));
      b.setAttribute('aria-keyshortcuts', keyLabel(p.key));
      const face = el('span', 'dk-face'); face.setAttribute('aria-hidden', 'true');
      // a copy of the same spot of the picture: a cymbal swings, a head lights up where it was hit
      const skin = el('span', 'dk-skin'); skin.style.backgroundPosition = (-(p.x - p.w / 2)) + 'cqw ' + (-(p.y - p.h / 2) / 2) + 'cqw'; face.appendChild(skin);
      face.appendChild(el('span', 'dk-glow'));
      b.appendChild(face);
      if (p.kind === 'kick') { const badge = el('span', 'dk-badge'); badge.setAttribute('aria-hidden', 'true'); badge.innerHTML = '<span class="dk-logo">Klivox</span><span class="dk-est">DRUM CO.</span>'; b.appendChild(badge); }
      const lab = el('span', 'dk-name'); lab.setAttribute('aria-hidden', 'true'); lab.textContent = T(p.name); b.appendChild(lab);
      const kb = el('span', 'dk-key'); kb.setAttribute('aria-hidden', 'true'); kb.textContent = keyLabel(p.key); b.appendChild(kb);
      stage.appendChild(b); btns[p.id] = b;
    });
    root.appendChild(stage);
    setTimeout(() => ['red', 'pearl', 'champagne'].forEach(c => { new Image().src = '../brand/play/kit-' + c + '.webp'; }), 1500); // so a change of kit shows at once

    const bar = el('div', 'dk-bar');
    const full = el('button', 'dk-full'); full.type = 'button'; full.setAttribute('aria-pressed', 'false');
    full.innerHTML = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg><span></span>';
    const fullLbl = full.querySelector('span');
    const status = el('p', 'status-line dk-status'); status.setAttribute('role', 'status');
    const tip = el('p', 'desc dk-tip');
    tip.textContent = T('מרכז חזק, קצה רך. הדופן המתכתית של הסנר: רים-שוט. מרכז הרייד: פעמון.');
    const flip = el('button', 'dk-side'); flip.type = 'button';
    flip.innerHTML = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 7h12l-3-3M17 17H5l3 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg><span></span>';
    function setSide(v, announce) {
      side = v; stage.classList.toggle('is-lefty', v < 0); flip.setAttribute('aria-pressed', String(v < 0));
      flip.querySelector('span').textContent = T('מערכת לשמאליים');
      PADS.forEach(p => place(btns[p.id], p));
      if (ac && outs) PADS.forEach(p => { const o = outs[p.id]; if (o && o.pan) o.pan.setValueAtTime(side * p.pan, ac.currentTime); });
      try { localStorage.setItem('soniq-drums-side', v < 0 ? 'left' : 'right'); } catch (e) { /* no storage */ }
      if (announce) say(v < 0 ? T('המערכת הפוכה: הייהט מימין.') : T('המערכת רגילה: הייהט משמאל.'));
    }
    flip.addEventListener('click', () => setSide(-side, true));
    try { localStorage.removeItem('klivox-drums-finish'); } catch (e) { /* no storage */ } // v103: the colour belongs to the kit
    // the sound of the kit: three clear choices on the page; in full screen, where only icons fit, one button that moves to the next
    const sound = el('div', 'dk-kits'), sndLab = el('span', 'seg-label'), sndSeg = el('div', 'seg'), sndBtn = el('button', 'dk-side dk-next'), kitBtns = {};
    sndLab.id = 'dk-kits-label'; sndLab.textContent = T('סאונד המערכת'); sndSeg.setAttribute('role', 'group'); sndSeg.setAttribute('aria-labelledby', 'dk-kits-label');
    Object.keys(KITS).forEach(k => { const b = el('button'); b.type = 'button'; b.dataset.kit = k; b.textContent = T(KITS[k].name); b.addEventListener('click', () => setKit(k)); sndSeg.appendChild(b); kitBtns[k] = b; });
    sndBtn.type = 'button'; sndBtn.innerHTML = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 10v4h4l5 4V6L8 10zM16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg><span></span>';
    sndBtn.addEventListener('click', () => { const n = Object.keys(KITS); setKit(n[(n.indexOf(kit) + 1) % n.length]); });
    const showKit = () => { stage.dataset.kit = kit; Object.keys(KITS).forEach(k => kitBtns[k].setAttribute('aria-pressed', String(k === kit))); sndBtn.querySelector('span').textContent = T('סאונד המערכת') + ': ' + T(KITS[kit].name); };
    function setKit(k) { if (k === kit) return; kit = k; showKit(); try { localStorage.setItem('klivox-drums-kit', k); } catch (e) { /* no storage */ } prepare(); }
    showKit(); sound.appendChild(sndLab); sound.appendChild(sndSeg); root.appendChild(sound);
    bar.appendChild(full); bar.appendChild(flip); bar.appendChild(sndBtn); root.appendChild(bar); root.appendChild(tip); root.appendChild(status);
    host.appendChild(root);

    function place(b, p) { const x = side < 0 ? 100 - p.x : p.x; b.style.left = (x - p.w / 2) + '%'; }
    function el(tag, cls) { const e = document.createElement(tag); if (cls) e.className = cls; return e; }
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    function flash(p) {
      const b = btns[p.id]; if (!b) return;
      b.classList.add('hit'); // the pressed look has no animation to restart, so no layout is forced here
      clearTimeout(b._t); b._t = setTimeout(() => b.classList.remove('hit'), reduce ? 120 : 180);
    }

    /* ---------- input ---------- */
    const byId = id => PADS.find(p => p.id === id);
    // the last finger, mouse or key event on a drum: the click the browser sends after it is the same hit, not a new one
    let lastIn = -1e9;
    const mark = () => { lastIn = performance.now(); };
    stage.addEventListener('pointerdown', e => {
      const on = e.target.closest('.dk-pad'), wide = root.classList.contains('is-full'); if (e.button !== 0 || (!on && !wide) || (opt.pocket && !wide)) return; // left button, finger or pen tip only
      const q = stage.getBoundingClientRect(), turned = q.height > q.width; // the picture is 2:1, so a tall box means it is drawn sideways
      const u = (turned ? (e.clientY - q.top) / q.height : (e.clientX - q.left) / q.width) * 100, v = (turned ? (q.right - e.clientX) / q.width : (e.clientY - q.top) / q.height) * 100;
      const x = side < 0 ? 100 - u : u, p = padAt(x, v, wide ? 3000 / Math.max(q.width, q.height) : 0.5); if (!p) return;
      const b = btns[p.id]; e.preventDefault(); mark();
      const dist = p.kind === 'rim' || p.kind === 'pedal' ? 0 : Math.min(1, Math.hypot((x - p.x) / (p.w / 2), (v - p.y) / (p.h / 2)));
      const px = side < 0 ? 100 - p.x : p.x; // the light of the hit starts under the finger
      b.style.setProperty('--hx', ((u - px) / p.w * 100 + 50).toFixed(1) + '%'); b.style.setProperty('--hy', ((v - p.y) / p.h * 100 + 50).toFixed(1) + '%');
      hit(p, dist);
    });
    // a long press ends long after it began: count from the lift too, so its click is still known as the same hit
    stage.addEventListener('pointerup', mark); stage.addEventListener('pointercancel', mark);
    // on a phone the small kit on the page is a picture to tap: it opens sideways, big enough to play. A drag over it scrolls the page
    const small = () => opt.pocket && !root.classList.contains('is-full'); let down = null;
    stage.addEventListener('pointerdown', e => { down = small() ? [e.clientX, e.clientY] : null; });
    stage.addEventListener('pointerup', e => { if (down && small() && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 12) { mark(); stg.set(true); } down = null; });
    // screen readers, switch and voice control send a click with no finger before it
    stage.addEventListener('click', e => {
      const b = e.target.closest('.dk-pad'); if (!b || performance.now() - lastIn < 700) return;
      hit(byId(b.dataset.pad), null);
    });
    const isPress = e => e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar';
    stage.addEventListener('keydown', e => {
      const b = e.target.closest('.dk-pad'); if (!b || !isPress(e)) return;
      e.preventDefault(); mark(); if (!e.repeat) hit(byId(b.dataset.pad), null);
    });
    // Space clicks a button when the key comes up: stop that, the drum already played when it went down
    stage.addEventListener('keyup', e => { if (e.target.closest('.dk-pad') && isPress(e)) { e.preventDefault(); mark(); } });
    stage.addEventListener('contextmenu', e => e.preventDefault());
    // iPhone zooms on fast repeated taps even with touch-action: stop the browser's own touch handling on the kit.
    // Pointer events still arrive, so playing is unaffected; pinch zoom stays available on the rest of the page.
    const noZoom = e => { if (e.cancelable && !small()) e.preventDefault(); };
    stage.addEventListener('touchstart', noZoom, { passive: false });
    // touchend is also what unlocks sound on iPhone, so it is left alone until sound runs
    stage.addEventListener('touchend', e => { if (ac && ac.state === 'running') noZoom(e); }, { passive: false });
    stage.addEventListener('dblclick', noZoom);
    ['gesturestart', 'gesturechange'].forEach(t => root.addEventListener(t, e => { if (root.classList.contains('is-full')) noZoom(e); }));
    // letter keys play the kit while it is on screen; typing in a field is left alone
    function onKey(e) {
      if (e.repeat || e.metaKey || e.ctrlKey || e.altKey || e.isComposing || e.defaultPrevented || !live()) return;
      const t = e.target; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      const p = PADS.find(x => x.key === e.code || x.alt === e.code); if (!p) return;
      e.preventDefault(); hit(p, null);
    }
    document.addEventListener('keydown', onKey);

    // full screen, sideways: shared by all the instruments (playStage in index.html)
    const stg = opt.stage(root, full, say);
    fullLbl.textContent = T('מסך מלא'); setSide(side, false);
    function say(t) { status.textContent = ''; setTimeout(() => { status.textContent = t; }, 40); }

    // decode now, so the first hit is already instant; and try to wake the sound while the tab's click still counts as a touch
    function prepare() {
      const a = wake(); if (!a) { say(T('הדפדפן הזה לא תומך בצליל.')); return; }
      const k = kit, name = T(KITS[k].name); if (ready(k)) { say(name + ': ' + T('התופים מוכנים. נגנו!')); return; }
      say(T('מכין צלילים…'));
      loadAll(a, k).then(n => { if (k === kit) say(n > 0 ? T('התופים מוכנים. נגנו!') : T('הצלילים לא נטענו. בדקו את החיבור ונסו שוב.')); });
    }
    // leaving the kit: out of full screen, nothing left waiting, and the phone's audio mode as it was
    function stop() {
      stg.set(false);
      waiting = [];
      try { if (sess != null) { navigator.audioSession.type = sess; sess = null; } } catch (e) { /* not supported */ }
    }
    // for measuring on a real phone: the delay the browser itself reports, in milliseconds
    const latency = () => ac ? { state: ac.state, rate: ac.sampleRate, base: Math.round((ac.baseLatency || 0) * 1000), output: Math.round((ac.outputLatency || 0) * 1000) } : null;
    return { prepare, stop, latency };
  }
  window.SoniqDrums = { mount, PADS };
})();
