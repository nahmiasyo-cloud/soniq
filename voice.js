/* Klivox voice: tools for singers, inside "Tuning, rhythm and playing".
   - My voice: a voice type, or a range found by singing the lowest and highest comfortable note. Every exercise fits it.
   - Warm-up: a guided programme (breath, humming, lip trill, siren, vowels, arpeggio, cool-down). The piano plays
     each pattern and moves up a semitone at a time inside the singer's range.
   - Pitch: a live pitch trail and a readout (note, cents, higher/lower in words and arrows, not colour alone).
   - Sing the note: 10 rounds. The app plays, the singer sings back; it counts when the pitch holds in the target.
   Accessible: every control is a real button; the readout and the coach speak through one polite status line,
   throttled so a screen reader is not flooded; the pitch picture is decorative, its content is in the text.
   Privacy: the microphone is read on the device only. Nothing is recorded or sent.
   mount(host, deps) — deps: T, play(midi, delay, dur, vol), prepare(), detect(buf, sr), detectReset(),
   session(type), idleSession(), name(midi), level(), micBlocked() */
(function () {
  'use strict';
  const STORE = 'soniq-voice';
  // comfortable warm-up ranges (not the extremes): [lowest, highest] as MIDI notes
  const TYPES = [
    ['soprano', 'סופרן', 60, 79], ['mezzo', 'מצו', 57, 76], ['alto', 'אלט', 55, 72],
    ['tenor', 'טנור', 48, 67], ['baritone', 'בריטון', 45, 64], ['bass', 'בס', 41, 60], ['kids', 'קול ילדים', 57, 74]
  ];
  // each step: kind, title, how to do it, the pattern in semitones above the key note, how many notes per beat
  const STEPS = {
    breath: { t: 'נשימה', how: 'שאיפה שקטה דרך האף ל-4, ונשיפה ארוכה על "ססס" ל-8. הכתפיים נשארות למטה.' },
    hum: { t: 'המהום', how: 'שפתיים סגורות, "מממ", עם רטט קל בשפתיים ובאף. עוקבים אחרי הפסנתר.', p: [0, 4, 7, 4, 0] },
    trill: { t: 'ברררר בשפתיים', how: 'שפתיים רפויות שרוטטות, כמו סוס קטן. אם קשה, אפשר "ווו" או לגלגל "ר".', p: [0, 2, 4, 5, 7, 5, 4, 2, 0] },
    siren: { t: 'סירנה', how: 'גולשים על "וווו" מהצליל הנמוך לגבוה וחזרה, בלי קפיצות. בעדינות, בלי לדחוף.' },
    vowels: { t: 'תנועות', how: 'על כל צליל תנועה אחרת: מי, מה, מא, מו, מוּ. הפה פתוח והלסת רפויה.', p: [7, 5, 4, 2, 0], syl: ['מי', 'מה', 'מא', 'מו', 'מוּ'] },
    arp: { t: 'ארפג\'ו', how: 'על "יה", קליל ומחובר. בצליל הגבוה לא מרימים את הסנטר.', p: [0, 4, 7, 12, 7, 4, 0] },
    cool: { t: 'קירור', how: 'המהום רך ויורד, חצי טון כל פעם. מסיימים בנשימה עמוקה ובמים.', p: [7, 5, 4, 2, 0], down: true }
  };
  const PROGRAMS = { short: ['breath', 'hum', 'trill', 'siren', 'cool'], full: ['breath', 'hum', 'trill', 'siren', 'vowels', 'arp', 'cool'] };
  const SPEEDS = { slow: 0.62, mid: 0.46, fast: 0.34 };
  const TOLS = { easy: 40, mid: 25, exact: 12 };
  const IVS = [[7, 'קווינטה'], [12, 'אוקטבה'], [4, 'טרצה גדולה'], [3, 'טרצה קטנה'], [5, 'קוורטה'], [9, 'סקסטה גדולה']];

  function mount(host, D) {
    const T = D.T;
    const h = (tag, attrs, ...kids) => {
      const e = document.createElement(tag);
      if (attrs) for (const k in attrs) { if (attrs[k] == null || attrs[k] === false) continue; if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }
      for (const k of kids) { if (k == null) continue; e.append(k.nodeType ? k : String(k)); }
      return e;
    };
    const btn = (cls, text, attrs) => h('button', Object.assign({ type: 'button', class: cls }, attrs || {}), text);
    const ltr = t => h('span', { lang: 'en', dir: 'ltr' }, t);
    const rand = n => Math.floor(Math.random() * n), pick = a => a[rand(a.length)];
    const reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

    // ---------- saved voice ----------
    let V = { type: '', lo: 0, hi: 0, prog: 'short', speed: 'mid', tol: 'mid', mode: 'note', best: 0 };
    try { Object.assign(V, JSON.parse(localStorage.getItem(STORE) || '{}')); } catch (e) { /* no storage */ }
    const save = () => { try { localStorage.setItem(STORE, JSON.stringify(V)); } catch (e) { /* no storage */ } };
    const typeOf = k => TYPES.find(x => x[0] === k);
    const hasVoice = () => V.hi - V.lo >= 7;
    const rangeText = () => D.name(V.lo) + '–' + D.name(V.hi);

    // ---------- layout ----------
    const status = h('p', { class: 'status-line vx-status', role: 'status' });
    let lastSay = '', sayT = 0;
    const say = (t, force) => { const n = performance.now(); if (!force && (t === lastSay || n - sayT < 2200)) return; lastSay = t; sayT = n; status.textContent = ''; setTimeout(() => { status.textContent = t; }, 40); };

    const voiceNow = h('p', { class: 'vx-now' });
    const voiceBtn = btn('btn-quiet', T('שינוי'), { 'aria-expanded': 'false', 'aria-controls': 'vx-setup' });
    const setup = h('div', { class: 'vx-setup', id: 'vx-setup', hidden: '' });
    const head = h('div', { class: 'vx-head' }, voiceNow, voiceBtn);

    const micBtn = btn('btn-quiet btn-ico vx-mic', '', { 'aria-pressed': 'false' });
    micBtn.innerHTML = '<img class="ico" src="icons/icon-microphone.svg" alt="" width="24" height="24">';
    const micLabel = h('span', null, T('האזנה')); micBtn.appendChild(micLabel);
    const micNote = h('p', { class: 'desc vx-tip' }, T('מומלץ עם אוזניות. הקול לא מוקלט ולא נשלח.'));

    // the pitch picture and its readout
    const canvas = h('canvas', { class: 'vx-canvas', 'aria-hidden': 'true', height: '200' });
    const rNote = h('span', { class: 'vx-r-note', lang: 'en', dir: 'ltr' }, '–');
    const rCents = h('span', { class: 'vx-r-cents mono', lang: 'en', dir: 'ltr' });
    const rDir = h('span', { class: 'vx-r-dir' });
    const readout = h('div', { class: 'vx-readout', 'aria-hidden': 'true' }, rNote, rCents, rDir);
    const meter = h('div', { class: 'vx-meter', hidden: '' }, readout, canvas);

    const tabs = h('div', { class: 'seg vx-tabs', role: 'group', 'aria-label': T('תרגול שירה') });
    const panels = {};
    const root = h('div', { class: 'vx' }, head, setup, tabs);
    host.textContent = ''; host.appendChild(root);

    // ---------- my voice ----------
    function paintVoice() {
      voiceNow.textContent = '';
      paintChips();
      if (!hasVoice()) { voiceNow.append(T('בחרו סוג קול, או בדקו את הטווח שלכם.')); return; }
      const t = typeOf(V.type);
      voiceNow.append(T('הקול שלי: '), h('strong', null, t ? T(t[1]) : T('הטווח שלי')), ' · ', ltr(rangeText()));
    }
    const typeSeg = h('div', { class: 'seg vx-types', role: 'group', 'aria-labelledby': 'vx-l-type' });
    TYPES.forEach(([k, name, lo, hi]) => {
      const b = btn('', '', { 'data-v': k, 'aria-pressed': String(V.type === k) });
      b.append(h('span', null, T(name)), h('small', { lang: 'en', dir: 'ltr' }, D.name(lo) + '–' + D.name(hi)));
      b.addEventListener('click', () => {
        V.type = k; V.lo = lo; V.hi = hi; save();
        typeSeg.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
        paintVoice(); say(T`נבחר: ${T(name)}, ${rangeText()}.`, true);
      });
      typeSeg.appendChild(b);
    });
    const rangeBtn = btn('btn-accent', T('בדיקת טווח עם המיקרופון'));
    const rangeBox = h('div', { class: 'vx-range', hidden: '' });
    setup.append(
      h('p', { class: 'seg-label', id: 'vx-l-type' }, T('סוג הקול')), typeSeg,
      h('p', { class: 'desc' }, T('לא בטוחים? בדיקת הטווח מוצאת את הצליל הנמוך והגבוה שנוח לכם לשיר.')),
      h('div', { class: 'actions' }, rangeBtn), rangeBox
    );
    function openSetup(on) {
      setup.hidden = !on; voiceBtn.setAttribute('aria-expanded', String(on));
      voiceBtn.textContent = on ? T('סגירה') : T('שינוי');
      if (!on) stopRange();
    }
    voiceBtn.addEventListener('click', () => openSetup(setup.hidden));

    // range check: hold the lowest comfortable note, then the highest
    const R = { step: 0, got: [], stable: [] };
    function stopRange() { R.step = 0; rangeBox.hidden = true; rangeBox.textContent = ''; listeners.delete('range'); }
    rangeBtn.addEventListener('click', async () => {
      if (!(await micOn())) return;
      R.step = 1; R.got = []; R.stable = []; rangeBox.hidden = false; paintRange();
      listeners.set('range', rangeHear);
    });
    function paintRange() {
      rangeBox.textContent = '';
      const lines = {
        1: T('1 מתוך 2: שירו על "אה" את הצליל הכי נמוך שנוח לכם, והחזיקו אותו 2 שניות.'),
        2: T('2 מתוך 2: עכשיו הצליל הכי גבוה שנוח לכם, בלי לדחוף. מחזיקים 2 שניות.')
      };
      const p = h('p', { class: 'vx-coach' }, lines[R.step]);
      const skip = btn('btn-quiet', T('ביטול'));
      skip.addEventListener('click', () => { stopRange(); say(T('בדיקת הטווח בוטלה.'), true); });
      rangeBox.append(p, h('div', { class: 'actions' }, skip));
      say(lines[R.step], true);
    }
    function rangeHear(m) {
      if (m == null) { R.stable = []; return; }
      R.stable.push(m);
      if (R.stable.length > 4 && Math.abs(m - R.stable[R.stable.length - 4]) > 0.6) R.stable = R.stable.slice(-1);
      if (R.stable.length < 45) return;  // about 2 seconds of a steady note
      const s = R.stable.slice().sort((a, b) => a - b), mid = Math.round(s[s.length >> 1]);
      R.got.push(mid); R.stable = [];
      if (R.step === 1) { R.step = 2; tone(); paintRange(); return; }
      let [lo, hi] = R.got; if (hi < lo) [lo, hi] = [hi, lo];
      listeners.delete('range');
      if (hi - lo < 7) { R.step = 1; R.got = []; paintRange(); say(T('הטווח יצא קטן מדי. ננסה שוב: קודם הצליל הנמוך.'), true); return; }
      // closest voice type, only as a hint
      let best = TYPES[0], bd = 1e9;
      TYPES.forEach(t => { const d = Math.abs(t[2] - lo) + Math.abs(t[3] - hi); if (d < bd) { bd = d; best = t; } });
      V.type = ''; V.lo = lo; V.hi = hi; save(); paintVoice();
      typeSeg.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', 'false'));
      rangeBox.textContent = '';
      const msg = T`הטווח שלכם: ${rangeText()}. הוא קרוב לטווח של ${T(best[1])}, רק ככיוון כללי.`;
      rangeBox.append(h('p', { class: 'vx-coach' }, msg)); tone(); say(msg, true);
    }
    function tone() { D.play(84, 0, 0.3, 0.25); D.play(88, 0.12, 0.4, 0.25); }

    // ---------- tabs ----------
    const TABS = [['warm', T('חימום')], ['pitch', T('דיוק')], ['match', T('שירו את הצליל')]];
    let tab = 'warm';
    TABS.forEach(([k, label]) => {
      const b = btn('', label, { 'data-v': k, 'aria-pressed': String(k === tab) });
      b.addEventListener('click', () => { if (tab === k) return; stopAll(); tab = k; tabs.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); showTab(); });
      tabs.appendChild(b);
      panels[k] = h('div', { class: 'vx-panel', hidden: '' }); root.appendChild(panels[k]);
    });
    // the microphone and the pitch picture sit right under the tabs, so they stay in view on a phone
    // the microphone, its note and the coach's line travel together, so feedback is always next to the button
    const micRow = h('div', { class: 'vx-microw' }, micBtn, micNote, status);
    tabs.after(micRow, meter);
    // the microphone and the picture go where each tab needs them: at the top for pitch, under the controls elsewhere
    function showTab() {
      Object.keys(panels).forEach(k => { panels[k].hidden = k !== tab; }); target = null;
      const P = panels[tab];
      if (tab === 'pitch') P.querySelector('.vx-hold').after(micRow, meter);
      else if (tab === 'match') qCard.after(micRow, meter);
      else wCtl.after(micRow, meter);
    }

    // ---------- microphone ----------
    let mic = null, starting = false, hist = [], cur = null, target = null;
    const listeners = new Map();
    async function micOn() {
      if (mic) return true;
      if (starting) return false;
      if (D.micBlocked()) { say(T('כאן המיקרופון חסום. באתר Klivox הוא עובד.'), true); return false; }
      const C = window.AudioContext || window.webkitAudioContext;
      if (!C || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say(T('המיקרופון לא זמין בדפדפן הזה. אפשר לתרגל לפי האוזן.'), true); return false; }
      starting = true;
      // made inside the tap, before waiting for permission: iOS lets sound start only from a touch
      D.session('play-and-record');
      let ac = null; try { ac = new C(); const p = ac.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* needs a touch */ }
      try {
        let stream;
        try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 } }); }
        catch (e) { if (e && (e.name === 'NotAllowedError' || e.name === 'SecurityError')) throw e; stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
        if (!root.isConnected || host.closest('[hidden]')) { stream.getTracks().forEach(t => t.stop()); try { ac.close(); } catch (e) { /* gone */ } D.session(D.idleSession()); return false; }
        const src = ac.createMediaStreamSource(stream), an = ac.createAnalyser(), sink = ac.createGain();
        an.fftSize = 4096; sink.gain.value = 0; src.connect(an); an.connect(sink); sink.connect(ac.destination);
        mic = { ac, stream, src, an, sink, buf: new Float32Array(an.fftSize), timer: setInterval(tick, 40) };
        D.detectReset(); hist = []; trail.length = 0;
        micBtn.setAttribute('aria-pressed', 'true'); micLabel.textContent = T('עצירת האזנה'); meter.hidden = false; resize(); draw();
        say(ac.state === 'running' ? T('מקשיב. שירו צליל ארוך.') : T('הקישו על המסך כדי להתחיל להאזין.'), true);
        return true;
      } catch (e) {
        try { ac.close(); } catch (er) { /* gone */ }
        D.session(D.idleSession());
        const n = e && e.name;
        say(n === 'NotAllowedError' || n === 'SecurityError' ? T('אין הרשאה למיקרופון. אפשרו אותו בהגדרות הדפדפן ונסו שוב.')
          : n === 'NotReadableError' || n === 'AbortError' ? T('המיקרופון תפוס באפליקציה אחרת. סגרו אותה ונסו שוב.')
          : T('המיקרופון לא זמין בדפדפן הזה. אפשר לתרגל לפי האוזן.'), true);
        return false;
      } finally { starting = false; }
    }
    function micOff() {
      if (!mic) return; clearInterval(mic.timer); mic.stream.getTracks().forEach(t => t.stop());
      [mic.src, mic.an, mic.sink].forEach(x => { try { x.disconnect(); } catch (e) { /* gone */ } });
      try { mic.ac.close(); } catch (e) { /* gone */ }
      mic = null; D.session(D.idleSession()); cur = null;
      micBtn.setAttribute('aria-pressed', 'false'); micLabel.textContent = T('האזנה'); meter.hidden = true;
    }
    micBtn.addEventListener('click', () => { if (mic && mic.ac.state !== 'running') { try { mic.ac.resume(); } catch (e) { /* ignore */ } return; } if (mic) { micOff(); say(T('ההאזנה הופסקה.'), true); } else micOn(); });

    const trail = [];  // [time, midi or null]
    function tick() {
      if (!mic) return;
      if (mic.ac.state !== 'running') { try { const p = mic.ac.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* ignore */ } return; }
      mic.an.getFloatTimeDomainData(mic.buf);
      const r = D.detect(mic.buf, mic.ac.sampleRate);
      let m = null;
      if (r && r.conf > 0.75 && r.f > 70 && r.f < 1400) {
        const raw = 69 + 12 * Math.log2(r.f / D.a4());
        // a jump of an octave for one frame is a detector slip, not the singer
        hist.push(raw); if (hist.length > 5) hist.shift();
        const s = hist.slice().sort((a, b) => a - b); m = s[s.length >> 1];
      } else hist = [];
      cur = m; trail.push([performance.now(), m]);
      while (trail.length && performance.now() - trail[0][0] > 4000) trail.shift();
      paintReadout(m);
      listeners.forEach(fn => fn(m));
    }
    // cents from the nearest note, or from the target's pitch class (any octave)
    function offFrom(m, tgt) {
      if (tgt == null) { const n = Math.round(m); return { n, c: Math.round((m - n) * 100) }; }
      let d = m - tgt; d -= 12 * Math.round(d / 12);
      return { n: Math.round(m - d), c: Math.round(d * 100) };
    }
    function dirWords(c, tol) {
      if (Math.abs(c) <= tol) return { w: T('מדויק'), a: '✓', k: 'ok' };
      if (c < 0) return { w: Math.abs(c) > 40 ? T('נמוך, לעלות') : T('קצת נמוך'), a: '↑', k: 'lo' };
      return { w: c > 40 ? T('גבוה, לרדת') : T('קצת גבוה'), a: '↓', k: 'hi' };
    }
    function paintReadout(m) {
      if (m == null) { rNote.textContent = '–'; rCents.textContent = ''; rDir.textContent = ''; readout.dataset.k = ''; return; }
      const o = offFrom(m, target), d = dirWords(o.c, TOLS[V.tol] || 25);
      rNote.textContent = D.name(o.n);
      rCents.textContent = (o.c > 0 ? '+' : '') + o.c + '¢';
      rDir.textContent = d.a + ' ' + d.w; readout.dataset.k = d.k;
      if (tab === 'pitch') say(D.name(o.n) + ', ' + d.w);
    }

    // the picture: a strip of the singer's range, a line per semitone, the last 4 seconds of pitch
    let W = 300, Hh = 200, dpr = 1;
    function resize() { dpr = Math.min(2, window.devicePixelRatio || 1); W = Math.max(200, canvas.clientWidth || 300); Hh = Math.max(120, canvas.clientHeight || 200); canvas.width = W * dpr; canvas.height = Hh * dpr; }
    window.addEventListener('resize', () => { if (mic) resize(); });
    function draw() {
      if (!mic) return;
      const g = canvas.getContext('2d'); if (!g) return;
      const cs = getComputedStyle(root), col = v => cs.getPropertyValue(v).trim() || '#999';
      const lo = (hasVoice() ? V.lo : 48) - 3, hi = (hasVoice() ? V.hi : 72) + 3;
      const y = m => Hh - 8 - (m - lo) / (hi - lo) * (Hh - 16);
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, Hh);
      g.font = '11px ' + (cs.getPropertyValue('--font-mono') || 'monospace'); g.direction = 'ltr'; g.textAlign = 'left';
      const px = (Hh - 16) / (hi - lo), every = px >= 11 ? [0, 2, 4, 5, 7, 9, 11] : [0, 4, 7];
      for (let m = Math.ceil(lo); m <= hi; m++) {
        const c = ((m % 12) + 12) % 12, nat = [0, 2, 4, 5, 7, 9, 11].includes(c);
        if (!nat) continue;  // the lines of the white keys only: calmer to read
        g.strokeStyle = col('--border'); g.globalAlpha = c === 0 ? 1 : 0.5; g.lineWidth = c === 0 ? 1.5 : 1;
        g.beginPath(); g.moveTo(34, y(m)); g.lineTo(W, y(m)); g.stroke();
        if (every.includes(c)) { g.globalAlpha = 0.9; g.fillStyle = col('--muted'); g.fillText(D.name(m), 3, y(m) + 4); }
      }
      g.globalAlpha = 1;
      if (target != null) {
        // the target in every octave of the strip
        for (let m = target - 36; m <= target + 36; m += 12) if (m >= lo && m <= hi) { g.fillStyle = col('--accent'); g.globalAlpha = 0.22; g.fillRect(34, y(m) - 5, W - 34, 10); }
        g.globalAlpha = 1;
      }
      const now = performance.now(), x = t => 34 + (W - 44) * (1 - (now - t) / 4000);
      g.lineWidth = 3; g.lineCap = 'round'; g.strokeStyle = col('--accent-soft');
      g.beginPath(); let pen = false;
      trail.forEach(([t, m]) => { if (m == null) { pen = false; return; } const yy = y(Math.max(lo, Math.min(hi, m))); if (pen) g.lineTo(x(t), yy); else g.moveTo(x(t), yy); pen = true; });
      g.stroke();
      if (cur != null) {
        const ok = target != null && Math.abs(offFrom(cur, target).c) <= (TOLS[V.tol] || 25);
        g.fillStyle = ok ? col('--ok') : col('--text'); g.beginPath(); g.arc(x(now), y(Math.max(lo, Math.min(hi, cur))), ok ? 7 : 5, 0, 7); g.fill();
      }
      requestAnimationFrame(draw);
    }

    // ---------- shared timers ----------
    let timers = [];
    const later = (fn, ms) => { const id = setTimeout(() => { timers = timers.filter(x => x !== id); fn(); }, ms); timers.push(id); return id; };
    function clearTimers() { timers.forEach(clearTimeout); timers = []; }

    // ---------- warm-up ----------
    const W_ = { on: false, i: 0, key: 0 };
    const wList = h('ol', { class: 'vx-steps', 'aria-labelledby': 'vx-l-steps' });
    const wNow = h('div', { class: 'vx-step-now' });
    const wPlay = h('button', { type: 'button', class: 'play-round', 'aria-pressed': 'false' });
    const ICO_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5l12 7-12 7z" fill="currentColor"/></svg>';
    const ICO_STOP = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 6h12v12H6z" fill="currentColor"/></svg>';
    const wPrev = btn('btn-quiet', T('התרגיל הקודם')), wNext = btn('btn-quiet', T('התרגיל הבא'));
    const wCtl = h('div', { class: 'vx-ctl' }, wPrev, wPlay, wNext);
    // settings fold away, so the screen shows only what you need while singing
    const opts = (...kids) => { const d = h('details', { class: 'more vx-opts' }, h('summary', null, T('אפשרויות'))); d.append(...kids); return d; };
    const progSeg = h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'vx-l-prog' });
    const speedSeg = h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'vx-l-speed' });
    const mkSeg = (host2, opts, val, on) => opts.forEach(([v, t]) => {
      const b = btn('', t, { 'data-v': v, 'aria-pressed': String(v === val) });
      b.addEventListener('click', () => { host2.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); on(v); });
      host2.appendChild(b);
    });
    mkSeg(progSeg, [['short', T('קצר, כ-5 דקות')], ['full', T('מלא, כ-10 דקות')]], V.prog, v => { V.prog = v; save(); warmStop(); W_.i = 0; paintSteps(); });
    mkSeg(speedSeg, [['slow', T('איטי')], ['mid', T('רגיל')], ['fast', T('מהיר')]], V.speed, v => { V.speed = v; save(); });
    panels.warm.append(
      wNow, wCtl,
      h('p', { class: 'desc vx-tip' }, T('כואב או צורב בגרון? עוצרים ונחים.')),
      opts(
        h('div', { class: 'toolbar' },
          h('div', null, h('span', { class: 'seg-label', id: 'vx-l-prog' }, T('אורך')), progSeg),
          h('div', null, h('span', { class: 'seg-label', id: 'vx-l-speed' }, T('קצב')), speedSeg)),
        h('p', { class: 'seg-label', id: 'vx-l-steps' }, T('מעבר לתרגיל')), wList)
    );
    const prog = () => PROGRAMS[V.prog] || PROGRAMS.short;
    function paintSteps() {
      wList.textContent = '';
      prog().forEach((k, i) => {
        const li = h('li', { class: i === W_.i ? 'now' : i < W_.i ? 'done' : '' });
        const b = btn('vx-step-btn', T(STEPS[k].t)); if (i === W_.i) b.setAttribute('aria-current', 'step');
        b.addEventListener('click', () => { const was = W_.on; warmStop(); W_.i = i; paintSteps(); if (was) warmGo(); });
        li.appendChild(b); wList.appendChild(li);
      });
      const k = prog()[W_.i], s = STEPS[k];
      wNow.textContent = '';
      wNow.append(h('h4', { class: 'vx-step-title' }, T`תרגיל ${W_.i + 1} מתוך ${prog().length}: ${T(s.t)}`), h('p', { class: 'vx-coach' }, T(s.how)));
      wPlay.innerHTML = W_.on ? ICO_STOP : ICO_PLAY; wPlay.setAttribute('aria-pressed', String(W_.on));
      wPlay.setAttribute('aria-label', W_.on ? T('עצירת החימום') : T('התחלת החימום'));
      wPrev.disabled = W_.i === 0; wNext.disabled = W_.i >= prog().length - 1;
    }
    const wLive = h('p', { class: 'vx-live', 'aria-hidden': 'true' }); wNow.after(wLive);
    function warmStop() { W_.on = false; clearTimers(); wLive.textContent = ''; wLive.className = 'vx-live'; target = null; paintSteps(); }
    function warmGo() {
      if (!hasVoice()) { openSetup(true); say(T('קודם בוחרים סוג קול, כדי שהתרגילים יתאימו לטווח שלכם.'), true); return; }
      D.prepare(); W_.on = true; paintSteps(); runStep();
    }
    function nextStep() {
      if (W_.i >= prog().length - 1) { warmStop(); W_.i = 0; paintSteps(); say(T('החימום הושלם. כל הכבוד! עכשיו אפשר לשיר.'), true); return; }
      W_.i++; paintSteps(); say(T`הבא: ${T(STEPS[prog()[W_.i]].t)}.`, true); later(runStep, 1600);
    }
    function runStep() {
      if (!W_.on) return;
      const k = prog()[W_.i], s = STEPS[k];
      if (k === 'breath') return breath(0);
      if (k === 'siren') return siren(0);
      const span = Math.max(...s.p);
      // keys: from a comfortable low start up to where the pattern's top touches the top of the range
      const first = s.down ? V.hi - span - 1 : V.lo + 2, last = s.down ? V.lo + 1 : V.hi - span;
      const keys = []; if (s.down) for (let kk = first; kk >= last && keys.length < 7; kk--) keys.push(kk); else for (let kk = first; kk <= last && keys.length < 8; kk++) keys.push(kk);
      if (!keys.length) keys.push(Math.round((V.lo + V.hi - span) / 2));
      say(T`${T(s.t)}: ${keys.length} סבבים, מ-${D.name(keys[0])}.`, true);
      pattern(s, keys, 0);
    }
    function pattern(s, keys, n) {
      if (!W_.on) return;
      if (n >= keys.length) return nextStep();
      const key = keys[n], d = SPEEDS[V.speed] || 0.46;
      // a short chord shows the new key, then the pattern
      [0, 4, 7].forEach(iv => D.play(key + iv - 12 >= 36 ? key + iv - 12 : key + iv, 0, d * 2, 0.22));
      const at0 = d * 2.2;
      s.p.forEach((iv, j) => {
        D.play(key + iv, at0 + j * d, d * 0.95, 0.5);
        later(() => {
          target = key + iv;
          wLive.textContent = (s.syl ? T(s.syl[j]) + ' · ' : '') + D.name(key + iv);
        }, (at0 + j * d) * 1000);
      });
      wLive.className = 'vx-live on';
      later(() => pattern(s, keys, n + 1), (at0 + s.p.length * d + d * 0.8) * 1000);
    }
    function breath(n) {
      if (!W_.on) return;
      if (n >= 4) return nextStep();
      const phase = (txt, secs, cls, done) => {
        let left = secs; wLive.className = 'vx-live breath ' + cls + (reduced ? ' still' : '');
        wLive.style.setProperty('--secs', secs + 's');
        const step = () => { if (!W_.on) return; wLive.textContent = txt + ' · ' + left; if (left-- <= 0) return done(); later(step, 1000); };
        say(T`${txt}, ${secs} שניות.`, true); step();
      };
      phase(T('שאיפה'), 4, 'in', () => phase(T('נשיפה על ססס'), 8, 'out', () => breath(n + 1)));
    }
    function siren(n) {
      if (!W_.on) return;
      if (n >= 3) return nextStep();
      const lo = V.lo + 2, hi = Math.max(lo + 7, V.hi - 2 - (2 - n) * 2);  // a little higher each time
      D.play(lo, 0, 1.2, 0.5); D.play(hi, 1.6, 1.2, 0.45); D.play(lo, 3.2, 1.2, 0.45);
      wLive.className = 'vx-live on';
      wLive.textContent = D.name(lo) + ' → ' + D.name(hi) + ' → ' + D.name(lo);
      target = null; say(T`גלישה מ-${D.name(lo)} עד ${D.name(hi)} וחזרה.`, true);
      later(() => siren(n + 1), 6200);
    }
    wPlay.addEventListener('click', () => { if (W_.on) warmStop(); else warmGo(); });
    wPrev.addEventListener('click', () => { const was = W_.on; warmStop(); W_.i = Math.max(0, W_.i - 1); paintSteps(); if (was) warmGo(); });
    wNext.addEventListener('click', () => { const was = W_.on; warmStop(); W_.i = Math.min(prog().length - 1, W_.i + 1); paintSteps(); if (was) warmGo(); });

    // ---------- pitch: free singing with an optional held note ----------
    const pSel = h('select', { class: 'select', id: 'vx-hold' });
    const pPlay = btn('btn-quiet', T('השמעה'));
    const tolSeg = h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'vx-l-tol' });
    mkSeg(tolSeg, [['easy', T('קל')], ['mid', T('רגיל')], ['exact', T('קפדני')]], V.tol, v => { V.tol = v; save(); syncTol(); });
    panels.pitch.append(
      h('p', { class: 'desc' }, T('שירו, ותראו איזה צליל יוצא ואם הוא מדויק.')),
      h('div', { class: 'vx-hold' }, h('label', { class: 'seg-label', for: 'vx-hold' }, T('צליל להחזקה')), h('div', { class: 'vx-hold-row' }, pSel, pPlay)),
      opts(h('span', { class: 'seg-label', id: 'vx-l-tol' }, T('כמה מדויק')), tolSeg)
    );
    function paintChips() {
      pSel.textContent = ''; pSel.appendChild(h('option', { value: '' }, T('בלי צליל')));
      const lo = hasVoice() ? V.lo : 48, hi = hasVoice() ? V.hi : 72;
      for (let m = lo; m <= hi; m++) {
        if (![0, 2, 4, 5, 7, 9, 11].includes(((m % 12) + 12) % 12)) continue;
        const o = h('option', { value: String(m) }, D.name(m)); if (target === m) o.selected = true; pSel.appendChild(o);
      }
      pPlay.disabled = !pSel.value;
    }
    pSel.addEventListener('change', async () => {
      target = pSel.value ? +pSel.value : null; pPlay.disabled = target == null;
      if (target == null) return;
      D.play(target, 0, 2.2, 0.55); say(T`צליל ${D.name(target)}. שירו והחזיקו אותו.`, true); if (!mic) await micOn();
    });
    pPlay.addEventListener('click', () => { if (target != null) D.play(target, 0, 2.2, 0.55); });

    // ---------- sing the note: 10 rounds ----------
    const Q = { n: 0, score: 0, ans: null, root: null, prompt: [], phase: 'idle', hold: 0, best: null, misses: [] };
    const modeSeg = h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'vx-l-mode' });
    mkSeg(modeSeg, [['note', T('צליל אחד')], ['iv', T('מרווח')], ['chord', T('צליל מתוך אקורד')]], V.mode, v => { V.mode = v; save(); quizStop(); paintQuiz(); });
    const tolSeg2 = h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'vx-l-tol2' });
    mkSeg(tolSeg2, [['easy', T('קל')], ['mid', T('רגיל')], ['exact', T('קפדני')]], V.tol, v => { V.tol = v; save(); syncTol(); });
    // both "how strict" rows show the same choice
    function syncTol() { [tolSeg, tolSeg2].forEach(g => g.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.v === V.tol)))); }
    const qCard = h('div', { class: 'card qcard vx-q' });
    panels.match.append(
      qCard,
      opts(
        h('span', { class: 'seg-label', id: 'vx-l-mode' }, T('מה שרים')), modeSeg,
        h('span', { class: 'seg-label', id: 'vx-l-tol2' }, T('כמה מדויק')), tolSeg2)
    );
    function quizStop() { clearTimers(); listeners.delete('quiz'); Q.phase = 'idle'; target = null; }
    function paintQuiz() {
      qCard.textContent = '';
      if (Q.phase === 'idle') {
        const go = btn('btn-accent', T('התחלה: 10 סבבים'));
        go.addEventListener('click', () => quizStart());
        qCard.append(h('p', { class: 'prompt' }, T('האפליקציה מנגנת, ואתם שרים בחזרה. כל אוקטבה נחשבת.')),
          V.best ? h('p', { class: 'desc' }, T`שיא: ${V.best} מתוך 10`) : null, h('div', { class: 'actions' }, go));
        return;
      }
      if (Q.phase === 'done') {
        const again = btn('btn-accent', T('עוד סבב')); again.addEventListener('click', () => quizStart());
        const back = btn('btn-quiet', T('סיום')); back.addEventListener('click', () => { quizStop(); paintQuiz(); });
        const h3 = h('h3', { tabindex: '-1' }, T`סיימתם: ${Q.score} מתוך 10`);
        qCard.append(h3, h('p', { class: 'desc' }, Q.score >= 8 ? T('אוזן וקול מחוברים. נסו את "קפדני".') : Q.score >= 5 ? T('יפה! עוד כמה סבבים וזה יתיישב.') : T('זה בסדר להתחיל לאט. נסו את "קל", ושירו עם אוזניות.')),
          h('div', { class: 'actions' }, again, back));
        setTimeout(() => h3.focus(), 60);
        return;
      }
      const prog2 = h('p', { class: 'run-count mono', lang: 'en', dir: 'ltr' }, (Q.n + 1) + ' / 10');
      const replay = btn('btn-quiet', T('השמעה שוב'));
      replay.addEventListener('click', () => ask(true));
      const kids = [prog2, h('p', { class: 'prompt' }, Q.text), h('div', { class: 'actions' }, replay)];
      if (mic) {
        const skip = btn('btn-quiet', T('דילוג')); skip.addEventListener('click', () => answer(false));
        kids[2].appendChild(skip);
      } else {
        // no microphone: the singer compares by ear and says how it went
        const yes = btn('btn-accent', T('הצלחתי')), no = btn('btn-quiet', T('עוד לא'));
        const check = btn('btn-quiet', T('השמעת התשובה'));
        check.addEventListener('click', () => D.play(Q.ans, 0, 1.6, 0.55));
        yes.addEventListener('click', () => answer(true)); no.addEventListener('click', () => answer(false));
        kids.push(h('p', { class: 'desc' }, T('בלי מיקרופון: שירו, השמיעו את התשובה והשוו באוזן.')), h('div', { class: 'actions' }, check, yes, no));
      }
      kids.push(qFeed);
      qCard.append(...kids);
    }
    const qFeed = h('p', { class: 'feedback' });
    async function quizStart() {
      if (!hasVoice()) { openSetup(true); say(T('קודם בוחרים סוג קול, כדי שהתרגילים יתאימו לטווח שלכם.'), true); return; }
      D.prepare(); await micOn();
      Q.n = 0; Q.score = 0; Q.phase = 'ask'; listeners.set('quiz', quizHear); newQ();
    }
    function newQ() {
      const lo = V.lo + 2, hi = V.hi - 2, beg = D.level() === 'beginner';
      if (V.mode === 'iv') {
        const ivs = beg ? IVS.slice(0, 3) : IVS, [iv, name] = pick(ivs);
        const root = lo + rand(Math.max(1, hi - iv - lo + 1));
        Q.root = root; Q.ans = root + iv; Q.prompt = [[root, 0]]; Q.text = T`שמעו את הצליל, ושירו ${T(name)} מעליו.`;
      } else if (V.mode === 'chord') {
        const root = lo + rand(Math.max(1, hi - 7 - lo + 1)), minor = !beg && Math.random() < 0.4;
        const tones = [[0, 'השורש'], [minor ? 3 : 4, 'הטרצה'], [7, 'הקווינטה']], [iv, nm] = pick(tones);
        Q.root = root; Q.ans = root + iv; Q.prompt = [[root, 0], [root + (minor ? 3 : 4), 0.35], [root + 7, 0.7], [root, 1.2], [root + (minor ? 3 : 4), 1.2], [root + 7, 1.2]];
        Q.text = T`שמעו את האקורד (${minor ? T('מינור') : T('מז\'ור')}), ושירו את ${T(nm)} שלו.`;
      } else {
        const m = lo + rand(Math.max(1, hi - lo + 1)); Q.root = m; Q.ans = m; Q.prompt = [[m, 0]]; Q.text = T('שמעו את הצליל ושירו אותו בחזרה.');
      }
      Q.phase = 'ask'; qFeed.textContent = ''; paintQuiz(); ask(false);
    }
    function ask(again) {
      clearTimers(); Q.phase = 'play'; Q.hold = 0; Q.best = null; target = null;
      let end = 0; Q.prompt.forEach(([m, at]) => { D.play(m, at, 1.4, 0.55); end = Math.max(end, at + 1.4); });
      if (!again) say(Q.text, true);
      // listening starts once the piano has faded, so the piano is not taken for the singer
      later(() => {
        Q.phase = 'listen'; target = Q.ans;
        if (mic) { say(T('עכשיו אתם.'), true); later(() => { if (Q.phase === 'listen') timeout(); }, 9000); }
      }, (end + 0.25) * 1000);
    }
    function quizHear(m) {
      if (Q.phase !== 'listen') return;
      if (m == null) { Q.hold = Math.max(0, Q.hold - 2); return; }
      const c = offFrom(m, Q.ans).c;
      if (Q.best == null || Math.abs(c) < Math.abs(Q.best)) { Q.best = c; Q.bestM = m; }
      if (Math.abs(c) <= (TOLS[V.tol] || 25)) { if (++Q.hold >= 14) answer(true); } else Q.hold = Math.max(0, Q.hold - 1);
    }
    function timeout() {
      const tol = TOLS[V.tol] || 25;
      if (Q.best == null) qFeed.textContent = T('לא שמעתי קול. שירו קרוב יותר למיקרופון, או לחצו "דילוג".');
      else if (Math.abs(Q.best) >= 70) qFeed.textContent = T`שמעתי ${D.name(Math.round(Q.bestM))}, והצליל הוא ${D.name(Q.ans)}. השמיעו שוב ונסו, או לחצו "דילוג".`;
      else { const d = dirWords(Q.best, tol); qFeed.textContent = T`כמעט: ${Math.abs(Q.best)} סנט, ${d.w}. נסו שוב, או לחצו "דילוג".`; }
      say(qFeed.textContent, true);
      Q.hold = 0; Q.best = null;
      later(() => { if (Q.phase === 'listen') timeout(); }, 9000);
    }
    function answer(ok) {
      clearTimers(); Q.phase = 'ask'; target = null;
      if (ok) Q.score++;
      const msg = ok ? T`מדויק! ${D.name(Q.ans)} ✓` : T`התשובה: ${D.name(Q.ans)}. בפעם הבאה.`;
      qFeed.textContent = msg; say(msg, true);
      if (ok) tone(); else D.play(Q.ans, 0, 1.2, 0.5);
      later(() => {
        Q.n++;
        if (Q.n >= 10) { Q.phase = 'done'; listeners.delete('quiz'); if (Q.score > (V.best || 0)) { V.best = Q.score; save(); } paintQuiz(); say(T`סיימתם: ${Q.score} מתוך 10`, true); return; }
        newQ();
      }, ok ? 1300 : 1900);
    }

    // ---------- life cycle ----------
    function stopAll() { warmStop(); quizStop(); paintQuiz(); }
    paintVoice(); paintSteps(); paintChips(); paintQuiz(); showTab();
    if (!hasVoice()) openSetup(true);
    return {
      prepare() { D.prepare(); paintVoice(); },
      stop() { stopAll(); stopRange(); micOff(); }
    };
  }
  window.SoniqVoice = { mount };
})();
