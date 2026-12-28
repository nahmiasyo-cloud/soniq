/* Klivox voice: tools for singers, inside "Tuning, rhythm and playing".
   One compact screen, one task at a time:
   - a top bar: my voice (opens a dialog: voice type or a sung range check) and the microphone switch
   - three real tabs (arrow keys move between them): Warm-up, Pitch, Sing the note
   - each tab has one stage (what to do now, the live pitch when listening), one row of controls,
     and its settings folded under "Options" as native radio groups.
   Warm-up: the piano plays each pattern and climbs a semitone at a time inside the singer's range.
   Pitch: the note you sing, its cents, higher/lower in words and arrows (never colour alone), and a 4-second trail.
   Sing the note: 10 rounds; it counts when the pitch holds on target, in any octave. Works without a mic too (self-check).
   Accessible: one polite status line for screen readers (throttled), visible notices only for things you must act on,
   the pitch picture is decorative (its content is in text), 44px targets, reduced motion respected.
   Privacy: the microphone is read on the device only. Nothing is recorded or sent.
   mount(host, deps) — deps: T, play(midi, delay, dur, vol), prepare(), detect(buf, sr), detectReset(),
   session(type), idleSession(), name(midi), level(), micBlocked(), a4() */
(function () {
  'use strict';
  const STORE = 'soniq-voice';
  // comfortable warm-up ranges (not the extremes): [key, name, lowest, highest] as MIDI notes
  const TYPES = [
    ['soprano', 'סופרן', 60, 79], ['mezzo', 'מצו', 57, 76], ['alto', 'אלט', 55, 72],
    ['tenor', 'טנור', 48, 67], ['baritone', 'בריטון', 45, 64], ['bass', 'בס', 41, 60], ['kids', 'קול ילדים', 57, 74]
  ];
  // each step: title, how to do it, the pattern in semitones above the key note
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
  const ICO = {
    play: '<path d="M8 5l12 7-12 7z" fill="currentColor"/>',
    stop: '<path d="M6 6h12v12H6z" fill="currentColor"/>',
    prev: '<path d="M15 6l-6 6 6 6" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    next: '<path d="M9 6l6 6-6 6" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    again: '<path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    edit: '<path d="M4 20h4l10-10-4-4L4 16zM13 7l4 4" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/>'
  };
  const svg = (k, cls) => '<svg class="' + (cls || 'vx-i') + '" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + ICO[k] + '</svg>';

  function mount(host, D) {
    const T = D.T;
    const h = (tag, attrs, ...kids) => {
      const e = document.createElement(tag);
      if (attrs) for (const k in attrs) { if (attrs[k] == null || attrs[k] === false) continue; e.setAttribute(k, attrs[k]); }
      for (const k of kids) { if (k == null) continue; e.append(k.nodeType ? k : String(k)); }
      return e;
    };
    const btn = (cls, text, attrs) => h('button', Object.assign({ type: 'button', class: cls }, attrs || {}), text);
    const icoBtn = (cls, ico, label) => { const b = btn(cls, null, { 'aria-label': label }); b.innerHTML = svg(ico); return b; };
    const ltr = t => h('span', { lang: 'en', dir: 'ltr' }, t);
    const rand = n => Math.floor(Math.random() * n), pick = a => a[rand(a.length)];
    const reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const RTL = (document.documentElement.dir || getComputedStyle(document.documentElement).direction) === 'rtl';

    // ---------- saved voice ----------
    const V = { type: '', lo: 0, hi: 0, prog: 'short', speed: 'mid', tol: 'mid', mode: 'note', best: 0 };
    try { Object.assign(V, JSON.parse(localStorage.getItem(STORE) || '{}')); } catch (e) { /* no storage */ }
    const save = () => { try { localStorage.setItem(STORE, JSON.stringify(V)); } catch (e) { /* no storage */ } };
    const typeOf = k => TYPES.find(x => x[0] === k);
    const hasVoice = () => V.hi - V.lo >= 7;
    const rangeText = () => D.name(V.lo) + '–' + D.name(V.hi);

    // ---------- speech: one status line for screen readers, a visible notice only when something needs you ----------
    const status = h('p', { class: 'sr-only', role: 'status' });
    const notice = h('p', { class: 'vx-notice', hidden: '' });
    let lastSay = '', sayT = 0;
    function say(t, force) {
      const n = performance.now(); if (!force && (t === lastSay || n - sayT < 2200)) return;
      lastSay = t; sayT = n; status.textContent = ''; setTimeout(() => { status.textContent = t; }, 40);
    }
    function warn(t) { notice.textContent = t; notice.hidden = !t; if (t) say(t, true); }

    // radio group: native radios, so screen readers and keyboards know them; drawn as pills
    let gid = 0;
    function radios(legend, opts, val, on) {
      const name = 'vx-r' + (++gid), row = h('div', { class: 'vx-pills' });
      const fs = h('fieldset', { class: 'vx-radios' }, h('legend', null, legend), row);
      opts.forEach(([v, label, sub]) => {
        const inp = h('input', { type: 'radio', name, value: v, class: 'vx-radio' }); if (v === val) inp.checked = true;
        inp.addEventListener('change', () => { if (inp.checked) on(v); });
        row.appendChild(h('label', { class: 'vx-pill' }, inp, h('span', null, label, sub ? h('small', { lang: 'en', dir: 'ltr' }, sub) : null)));
      });
      fs.set = v => row.querySelectorAll('input').forEach(i => { i.checked = i.value === v; });
      return fs;
    }
    const opts = (...kids) => { const d = h('details', { class: 'vx-opts' }, h('summary', null, T('אפשרויות'))); d.append(h('div', { class: 'vx-opts-in' }, ...kids)); return d; };

    // ---------- top bar: my voice + microphone ----------
    const voiceBtn = btn('vx-voice', null, { 'aria-haspopup': 'dialog' });
    const micBtn = btn('vx-mic', null, { 'aria-pressed': 'false' });
    micBtn.innerHTML = '<img src="../icons/icon-microphone.svg" alt="" width="22" height="22">';
    const micLabel = h('span', null, T('האזנה')); micBtn.appendChild(micLabel);
    const bar = h('div', { class: 'vx-bar' }, voiceBtn, micBtn);

    // ---------- the live pitch (shown while listening) ----------
    const canvas = h('canvas', { class: 'vx-canvas', 'aria-hidden': 'true' });
    const rNote = h('span', { class: 'vx-r-note', lang: 'en', dir: 'ltr' }, '–');
    const rCents = h('span', { class: 'vx-r-cents', lang: 'en', dir: 'ltr' });
    const rDir = h('span', { class: 'vx-r-dir' });
    const readout = h('div', { class: 'vx-readout', 'aria-hidden': 'true' }, rNote, rCents, rDir);
    const meter = h('div', { class: 'vx-meter', hidden: '' }, readout, canvas);

    // ---------- tabs ----------
    const TABS = [['warm', T('חימום')], ['pitch', T('דיוק')], ['match', T('שירה בחזרה')]];
    const tablist = h('div', { class: 'vx-tabs', role: 'tablist', 'aria-label': T('תרגול שירה') });
    const panels = {}, tabBtns = {};
    let tab = 'warm';
    TABS.forEach(([k, label]) => {
      const b = h('button', { type: 'button', role: 'tab', id: 'vx-tab-' + k, 'aria-controls': 'vx-pan-' + k, 'aria-selected': String(k === tab), tabindex: k === tab ? '0' : '-1' }, label);
      b.addEventListener('click', () => selectTab(k));
      b.addEventListener('keydown', e => {
        const keys = TABS.map(x => x[0]), i = keys.indexOf(k);
        const fwd = RTL ? 'ArrowLeft' : 'ArrowRight', back = RTL ? 'ArrowRight' : 'ArrowLeft';
        let j = null;
        if (e.key === fwd) j = (i + 1) % keys.length; else if (e.key === back) j = (i + keys.length - 1) % keys.length;
        else if (e.key === 'Home') j = 0; else if (e.key === 'End') j = keys.length - 1;
        if (j == null) return; e.preventDefault(); selectTab(keys[j]); tabBtns[keys[j]].focus();
      });
      tabBtns[k] = b; tablist.appendChild(b);
      panels[k] = h('div', { class: 'vx-panel', role: 'tabpanel', id: 'vx-pan-' + k, 'aria-labelledby': 'vx-tab-' + k, hidden: '' });
    });
    function selectTab(k) {
      if (tab === k) return; stopAll(); tab = k;
      TABS.forEach(([x]) => { const on = x === k; tabBtns[x].setAttribute('aria-selected', String(on)); tabBtns[x].tabIndex = on ? 0 : -1; });
      showTab();
    }

    const tip = h('p', { class: 'vx-tip' }, T('מומלץ עם אוזניות. הקול לא מוקלט ולא נשלח.'));
    // v84: Higgsfield direction 1, a vintage microphone above the warm-up (decorative)
    const hero = h('div', { class: 'vx-hero', 'aria-hidden': 'true' }, h('img', { src: '../brand/wood/microphone.webp', alt: '', width: '189', height: '320', decoding: 'async' }));
    const root = h('div', { class: 'vx' }, bar, notice, tablist, hero, panels.warm, panels.pitch, panels.match, tip, status);
    host.textContent = ''; host.appendChild(root);

    // ---------- my voice: a dialog ----------
    const dlg = h('dialog', { class: 'vx-dlg', 'aria-labelledby': 'vx-dlg-h' });
    const typeGroup = radios(T('סוג הקול'), TYPES.map(([k, name, lo, hi]) => [k, T(name), D.name(lo) + '–' + D.name(hi)]), V.type, k => {
      const t = typeOf(k); V.type = k; V.lo = t[2]; V.hi = t[3]; save(); paintVoice(); paintOwn(); say(T`נבחר: ${T(t[1])}, ${rangeText()}.`, true);
    });
    // my own range: any note to any note (a wide voice, E2 to F5, fits too)
    const loSel = h('select', { class: 'select vx-sel', id: 'vx-lo' }), hiSel = h('select', { class: 'select vx-sel', id: 'vx-hi' });
    for (let m = 33; m <= 91; m++) { loSel.appendChild(h('option', { value: String(m) }, D.name(m))); hiSel.appendChild(h('option', { value: String(m) }, D.name(m))); }
    const ownMsg = h('p', { class: 'vx-tip vx-own-msg', 'aria-live': 'polite' });
    const own = h('fieldset', { class: 'vx-radios vx-own' }, h('legend', null, T('טווח משלי')),
      h('div', { class: 'vx-own-row' },
        h('label', { for: 'vx-lo', class: 'vx-lab' }, T('מצליל')), loSel,
        h('label', { for: 'vx-hi', class: 'vx-lab' }, T('עד צליל')), hiSel),
      ownMsg);
    function paintOwn() { loSel.value = String(hasVoice() ? V.lo : 48); hiSel.value = String(hasVoice() ? V.hi : 67); ownMsg.textContent = ''; }
    [loSel, hiSel].forEach(sel => sel.addEventListener('change', () => {
      const lo = +loSel.value, hi = +hiSel.value;
      if (hi - lo < 7) { ownMsg.textContent = T('צריך לפחות 8 חצאי טונים בין הצלילים.'); return; }
      V.type = ''; V.lo = lo; V.hi = hi; save(); typeGroup.set(''); paintVoice();
      ownMsg.textContent = T`הטווח נשמר: ${rangeText()}.`;
    }));
    const rangeBtn = btn('btn-quiet', T('בדיקת טווח עם המיקרופון'));
    const rangeBox = h('div', { class: 'vx-range', role: 'group', 'aria-label': T('בדיקת טווח עם המיקרופון'), hidden: '' });
    const closeBtn = btn('btn-accent', T('סיום'));
    dlg.append(
      h('h3', { id: 'vx-dlg-h', class: 'vx-dlg-h' }, T('הקול שלי')),
      typeGroup,
      own,
      h('p', { class: 'vx-tip' }, T('לא בטוחים? בדיקת הטווח מוצאת את הצליל הנמוך והגבוה שנוח לכם לשיר.')),
      rangeBtn, rangeBox,
      h('div', { class: 'vx-dlg-foot' }, closeBtn)
    );
    root.appendChild(dlg);
    let afterDlg = null, quiet = false;
    function openDlg(then) {
      afterDlg = then || null; paintOwn();
      if (typeof dlg.showModal === 'function') { try { dlg.showModal(); } catch (e) { dlg.setAttribute('open', ''); } } else dlg.setAttribute('open', '');
      const first = dlg.querySelector('input:checked') || dlg.querySelector('input'); if (first) first.focus();
    }
    function closeDlg() { if (dlg.open && typeof dlg.close === 'function') dlg.close(); else { dlg.removeAttribute('open'); onDlgClose(); } }
    function onDlgClose() { stopRange(); if (quiet) { quiet = false; afterDlg = null; return; } voiceBtn.focus(); const f = afterDlg; afterDlg = null; if (f && hasVoice()) f(); }
    dlg.addEventListener('close', onDlgClose);
    closeBtn.addEventListener('click', closeDlg);
    voiceBtn.addEventListener('click', () => openDlg());
    function paintVoice() {
      voiceBtn.textContent = '';
      voiceBtn.insertAdjacentHTML('afterbegin', svg('edit'));
      if (!hasVoice()) { voiceBtn.append(h('span', null, T('בחרו סוג קול'))); voiceBtn.setAttribute('aria-label', T('בחרו סוג קול')); }
      else {
        const t = typeOf(V.type), name = t ? T(t[1]) : T('הטווח שלי');
        voiceBtn.append(h('span', null, h('strong', null, name), ' · ', ltr(rangeText())));
        voiceBtn.setAttribute('aria-label', T('הקול שלי: ') + name + ', ' + rangeText() + '. ' + T('שינוי'));
      }
      paintHold();
    }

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
      const line = R.step === 1 ? T('1 מתוך 2: שירו על "אה" את הצליל הכי נמוך שנוח לכם, והחזיקו אותו 2 שניות.') : T('2 מתוך 2: עכשיו הצליל הכי גבוה שנוח לכם, בלי לדחוף. מחזיקים 2 שניות.');
      const cancel = btn('btn-quiet', T('ביטול'));
      cancel.addEventListener('click', () => { stopRange(); say(T('בדיקת הטווח בוטלה.'), true); rangeBtn.focus(); });
      rangeBox.append(h('p', { class: 'vx-coach' }, line), cancel);
      say(line, true);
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
      let best = TYPES[0], bd = 1e9;  // the closest voice type, only as a hint
      TYPES.forEach(t => { const d = Math.abs(t[2] - lo) + Math.abs(t[3] - hi); if (d < bd) { bd = d; best = t; } });
      V.type = ''; V.lo = lo; V.hi = hi; save(); paintVoice(); typeGroup.set(''); paintOwn();
      const msg = T`הטווח שלכם: ${rangeText()}. הוא קרוב לטווח של ${T(best[1])}, רק ככיוון כללי.`;
      rangeBox.textContent = ''; rangeBox.append(h('p', { class: 'vx-coach' }, msg)); tone(); say(msg, true);
    }
    function tone() { D.play(84, 0, 0.3, 0.25); D.play(88, 0.12, 0.4, 0.25); }
    // nothing to sing before the voice is known: the dialog opens, and the exercise starts once it closes
    const needVoice = then => { if (hasVoice()) return false; openDlg(then); return true; };

    // ---------- microphone ----------
    let mic = null, starting = false, tries = 0, hist = [], cur = null, target = null;
    const listeners = new Map();
    // reopening: the microphone looked open but gave no sound; start again without announcing it
    async function micOn(reopening) {
      if (mic) return true;
      if (starting) return false;
      if (D.micBlocked()) { warn(T('כאן המיקרופון חסום. באתר Klivox הוא עובד.')); return false; }
      const C = window.AudioContext || window.webkitAudioContext;
      if (!reopening) tries = 0;
      if (D.native) {
        starting = true;
        try {
          const S = await D.native({ attempt: tries });
          if (!root.isConnected || host.closest('[hidden]') || document.hidden) { S.close(); return false; }
          S.buf = new Float32Array(4096); S.timer = setInterval(tick, 40); mic = S; listening(reopening); return true;
        } catch (e) {
          warn((e && (e.code || e.name)) === 'NotAllowedError' ? T('אין הרשאה למיקרופון. פתחו את הגדרות הטלפון ← Klivox ← מיקרופון, הפעילו, ולחצו שוב על "האזנה".') : T('המיקרופון תפוס באפליקציה אחרת. סגרו אותה ונסו שוב.'));
          return false;
        } finally { starting = false; }
      }
      if (!C || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { warn(T('המיקרופון לא זמין בדפדפן הזה. אפשר לתרגל לפי האוזן.')); return false; }
      starting = true;
      // made inside the tap, before waiting for permission: iOS lets sound start only from a touch
      D.session('play-and-record');
      let ac = null; try { if (!reopening) ac = new C(); const p = ac && ac.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* needs a touch */ }
      try {
        let stream;
        try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 } }); }
        catch (e) { if (e && (e.name === 'NotAllowedError' || e.name === 'SecurityError')) throw e; stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
        if (!root.isConnected || host.closest('[hidden]')) { stream.getTracks().forEach(t => t.stop()); try { ac.close(); } catch (e) { /* gone */ } D.session(D.idleSession()); return false; }
        if (!ac) ac = new C();
        if (ac.state !== 'running') { try { const p = ac.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* needs a touch */ } }
        let src; try { src = ac.createMediaStreamSource(stream); }
        catch (e) { try { ac.close(); } catch (er) { /* gone */ } ac = new C(); src = ac.createMediaStreamSource(stream); }  // made at another sample rate
        const an = ac.createAnalyser(), sink = ac.createGain();
        an.fftSize = 4096; sink.gain.value = 0; src.connect(an); an.connect(sink); sink.connect(ac.destination);
        mic = { ac, stream, src, an, sink, track: stream.getAudioTracks()[0], buf: new Float32Array(an.fftSize), timer: setInterval(tick, 40) };
        listening(reopening);
        return true;
      } catch (e) {
        try { ac.close(); } catch (er) { /* gone */ }
        D.session(D.idleSession());
        const n = e && e.name;
        warn(n === 'NotAllowedError' || n === 'SecurityError' ? T('אין הרשאה למיקרופון. אפשרו אותו בהגדרות הדפדפן ונסו שוב.')
          : n === 'NotReadableError' || n === 'AbortError' ? T('המיקרופון תפוס באפליקציה אחרת. סגרו אותה ונסו שוב.')
          : T('המיקרופון לא זמין בדפדפן הזה. אפשר לתרגל לפי האוזן.'));
        return false;
      } finally { starting = false; }
    }
    function listening(quietly) {
      D.detectReset(); hist = []; trail.length = 0; warn('');
      micBtn.setAttribute('aria-pressed', 'true');
      placeMeter(); meter.hidden = false; resize(); if (!quietly) draw();
      if (!quietly) say(mic.ac.state === 'running' ? T('מקשיב. שירו צליל ארוך.') : T('הקישו על המסך כדי להתחיל להאזין.'), true);
    }
    // let go of the microphone; what is on screen stays
    function release(keep) {
      clearInterval(mic.timer);
      if (mic.native) { mic.close(keep); return; }
      mic.stream.getTracks().forEach(t => t.stop());
      [mic.src, mic.an, mic.sink].forEach(x => { try { x.disconnect(); } catch (e) { /* gone */ } });
      try { mic.ac.close(); } catch (e) { /* gone */ }
    }
    // the same check as the tuner's: an open microphone that stands still or gives exact zeros is opened again
    function watch() {
      const h = D.health(mic); if (h === 'waiting') return;
      if (!h) { mic.sick = 0; if ((mic.fine = (mic.fine || 0) + 1) > 50) tries = 0; return; }
      mic.fine = 0; if (h === 'asleep' || document.hidden) return;
      mic.sick = (mic.sick || 0) + 1;
      if (mic.sick < (h !== 'silent' ? 2 : mic.native ? 25 : 15) || tries > 4) return;
      tries++; release(true); mic = null;
      micOn(true).then(ok => { if (!ok) { micBtn.setAttribute('aria-pressed', 'false'); meter.hidden = true; paintPitchIdle(); if (Q.phase !== 'idle' && Q.phase !== 'done') paintQuiz(); } });
    }
    // the store app's microphone must not stay open behind another app
    document.addEventListener('visibilitychange', () => { if (document.hidden && mic && mic.native) micOff(); });
    function micOff() {
      if (!mic) return; const native = mic.native; release();
      mic = null; if (!native) D.session(D.idleSession()); cur = null;
      micBtn.setAttribute('aria-pressed', 'false'); meter.hidden = true;
      paintPitchIdle(); if (Q.phase !== 'idle' && Q.phase !== 'done') paintQuiz();
    }
    micBtn.addEventListener('click', async () => {
      if (mic && mic.ac.state !== 'running') { try { mic.ac.resume(); } catch (e) { /* ignore */ } return; }
      if (mic) { micOff(); say(T('ההאזנה הופסקה.'), true); return; }
      if (await micOn()) { paintPitchIdle(); if (Q.phase !== 'idle' && Q.phase !== 'done') paintQuiz(); }
    });

    const trail = [];  // [time, midi or null]
    function tick() {
      if (!mic) return;
      if (mic.ac.state !== 'running') { try { const p = mic.ac.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* ignore */ } return; }
      mic.an.getFloatTimeDomainData(mic.buf);
      const r = D.detect(mic.buf, mic.ac.sampleRate);
      watch(); if (!mic) return;
      let m = null;
      if (r && r.conf > 0.75 && r.f > 70 && r.f < 1400) {
        const raw = 69 + 12 * Math.log2(r.f / D.a4());
        // the middle of the last five readings: a one-frame octave slip is the detector, not the singer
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

    // the picture: a strip of the singer's range, a line per white key, the last 4 seconds of pitch
    let W = 300, Hh = 120, dpr = 1;
    function resize() { dpr = Math.min(2, window.devicePixelRatio || 1); W = Math.max(200, canvas.clientWidth || 300); Hh = Math.max(90, canvas.clientHeight || 120); canvas.width = W * dpr; canvas.height = Hh * dpr; }
    window.addEventListener('resize', () => { if (mic) resize(); });
    function draw() {
      if (!mic) return;
      const g = canvas.getContext('2d'); if (!g) return;
      if (!canvas.clientWidth) { requestAnimationFrame(draw); return; }
      if (Math.abs(canvas.clientWidth - W) > 2) resize();
      const cs = getComputedStyle(root), col = v => cs.getPropertyValue(v).trim() || '#999';
      const lo = (hasVoice() ? V.lo : 48) - 3, hi = (hasVoice() ? V.hi : 72) + 3;
      const y = m => Hh - 8 - (m - lo) / (hi - lo) * (Hh - 16);
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, Hh);
      g.font = '11px ' + (cs.getPropertyValue('--font-mono') || 'monospace'); g.direction = 'ltr'; g.textAlign = 'left';
      const px = (Hh - 16) / (hi - lo), every = px >= 11 ? [0, 2, 4, 5, 7, 9, 11] : px >= 6 ? [0, 4, 7] : [0];
      for (let m = Math.ceil(lo); m <= hi; m++) {
        const c = ((m % 12) + 12) % 12;
        if (![0, 2, 4, 5, 7, 9, 11].includes(c)) continue;
        g.strokeStyle = col('--border'); g.globalAlpha = c === 0 ? 1 : 0.45; g.lineWidth = c === 0 ? 1.5 : 1;
        g.beginPath(); g.moveTo(34, y(m)); g.lineTo(W, y(m)); g.stroke();
        if (every.includes(c)) { g.globalAlpha = 0.9; g.fillStyle = col('--muted'); g.fillText(D.name(m), 3, y(m) + 4); }
      }
      g.globalAlpha = 1;
      if (target != null) {
        for (let m = target - 36; m <= target + 36; m += 12) if (m >= lo && m <= hi) { g.fillStyle = col('--accent'); g.globalAlpha = 0.24; g.fillRect(34, y(m) - 5, W - 34, 10); }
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

    // ---------- tolerance, shared by Pitch and Sing the note ----------
    const tolOpts = () => [['easy', T('קל')], ['mid', T('רגיל')], ['exact', T('קפדני')]];
    const tolGroups = [];
    const tolGroup = () => { const g = radios(T('כמה מדויק'), tolOpts(), V.tol, v => { V.tol = v; save(); tolGroups.forEach(x => x.set(v)); }); tolGroups.push(g); return g; };

    // ---------- warm-up ----------
    const W_ = { on: false, i: 0 };
    const wKick = h('p', { class: 'vx-kick' });
    const wTitle = h('h4', { class: 'vx-title' });
    const wHow = h('p', { class: 'vx-coach' });
    const wLive = h('p', { class: 'vx-live', 'aria-hidden': 'true' });
    const wStage = h('div', { class: 'vx-stage' }, wKick, wTitle, wHow, wLive);
    const wPrev = icoBtn('vx-ib vx-flip', 'prev', T('התרגיל הקודם'));
    const wPlay = h('button', { type: 'button', class: 'play-round vx-go', 'aria-pressed': 'false' });
    const wNext = icoBtn('vx-ib vx-flip', 'next', T('התרגיל הבא'));
    const wList = h('ol', { class: 'vx-steps' });
    panels.warm.append(
      wStage,
      h('div', { class: 'vx-ctl' }, wPrev, wPlay, wNext),
      h('p', { class: 'vx-tip' }, T('כואב או צורב בגרון? עוצרים ונחים.')),
      opts(
        radios(T('אורך'), [['short', T('קצר, כ-5 דקות')], ['full', T('מלא, כ-10 דקות')]], V.prog, v => { V.prog = v; save(); warmStop(); W_.i = 0; paintSteps(); }),
        radios(T('קצב'), [['slow', T('איטי')], ['mid', T('רגיל')], ['fast', T('מהיר')]], V.speed, v => { V.speed = v; save(); }),
        h('fieldset', { class: 'vx-radios' }, h('legend', null, T('מעבר לתרגיל')), wList))
    );
    const prog = () => PROGRAMS[V.prog] || PROGRAMS.short;
    function paintSteps() {
      wList.textContent = '';
      prog().forEach((k, i) => {
        const b = btn('vx-step' + (i === W_.i ? ' now' : i < W_.i ? ' done' : ''), (i + 1) + '. ' + T(STEPS[k].t));
        if (i === W_.i) b.setAttribute('aria-current', 'step');
        b.addEventListener('click', () => { const was = W_.on; warmStop(); W_.i = i; paintSteps(); if (was) warmGo(); });
        wList.appendChild(h('li', null, b));
      });
      const s = STEPS[prog()[W_.i]];
      wKick.textContent = T`תרגיל ${W_.i + 1} מתוך ${prog().length}`;
      wTitle.textContent = T(s.t); wHow.textContent = T(s.how);
      wPlay.innerHTML = svg(W_.on ? 'stop' : 'play', '');
      wPlay.setAttribute('aria-pressed', String(W_.on));
      wPlay.setAttribute('aria-label', W_.on ? T('עצירת החימום') : T('התחלת החימום'));
      wPrev.disabled = W_.i === 0; wNext.disabled = W_.i >= prog().length - 1;
    }
    function warmStop() { D.hush(); W_.on = false; clearTimers(); wLive.textContent = ''; wLive.className = 'vx-live'; target = null; paintSteps(); }
    function warmGo() {
      if (needVoice(warmGo)) return;
      D.prepare(); W_.on = true; paintSteps(); runStep();
    }
    function nextStep() {
      if (W_.i >= prog().length - 1) { warmStop(); W_.i = 0; paintSteps(); say(T('החימום הושלם. כל הכבוד! עכשיו אפשר לשיר.'), true); wLive.textContent = '✓'; return; }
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
      const keys = [];
      if (s.down) for (let kk = first; kk >= last && keys.length < 7; kk--) keys.push(kk);
      else for (let kk = first; kk <= last && keys.length < 8; kk++) keys.push(kk);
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
        later(() => { target = key + iv; wLive.textContent = (s.syl ? T(s.syl[j]) + ' · ' : '') + D.name(key + iv); }, (at0 + j * d) * 1000);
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

    // ---------- pitch: free singing, with an optional note to hold ----------
    const pIdle = h('div', { class: 'vx-idle' });
    const pStage = h('div', { class: 'vx-stage' }, pIdle);
    const pSel = h('select', { class: 'select vx-sel', id: 'vx-hold' });
    const pPlay = icoBtn('vx-ib', 'play', T('השמעת הצליל'));
    panels.pitch.append(
      pStage,
      h('div', { class: 'vx-ctl vx-hold' }, h('label', { for: 'vx-hold', class: 'vx-lab' }, T('צליל להחזקה')), pSel, pPlay),
      opts(tolGroup())
    );
    function paintPitchIdle() {
      pIdle.textContent = ''; pIdle.hidden = !!mic;
      if (mic) return;
      const go = btn('btn-accent', T('התחלת האזנה'));
      go.addEventListener('click', async () => { if (await micOn()) paintPitchIdle(); });
      pIdle.append(h('p', { class: 'vx-coach' }, T('שירו, ותראו איזה צליל יוצא ואם הוא מדויק.')), go);
    }
    function paintHold() {
      const keep = pSel.value;
      pSel.textContent = ''; pSel.appendChild(h('option', { value: '' }, T('בלי צליל')));
      const lo = hasVoice() ? V.lo : 48, hi = hasVoice() ? V.hi : 72;
      for (let m = lo; m <= hi; m++) {
        if (![0, 2, 4, 5, 7, 9, 11].includes(((m % 12) + 12) % 12)) continue;
        pSel.appendChild(h('option', { value: String(m) }, D.name(m)));
      }
      pSel.value = [...pSel.options].some(o => o.value === keep) ? keep : '';
      pPlay.disabled = !pSel.value;
    }
    pSel.addEventListener('change', async () => {
      target = pSel.value ? +pSel.value : null; pPlay.disabled = target == null;
      if (target == null) return;
      D.play(target, 0, 2.2, 0.55); say(T`צליל ${D.name(target)}. שירו והחזיקו אותו.`, true);
    });
    pPlay.addEventListener('click', () => { if (target != null) D.play(target, 0, 2.2, 0.55); });

    // ---------- sing the note: 10 rounds ----------
    const Q = { n: 0, score: 0, ans: null, prompt: [], text: '', phase: 'idle', hold: 0, best: null, bestM: null };
    const qStage = h('div', { class: 'vx-stage vx-q' });
    const qCtl = h('div', { class: 'vx-ctl' });
    const qFeed = h('p', { class: 'vx-feed' });
    const modeGroup = radios(T('מה שרים'), [['note', T('צליל אחד')], ['iv', T('מרווח')], ['chord', T('צליל מתוך אקורד')]], V.mode, v => { V.mode = v; save(); quizStop(); paintQuiz(); });
    panels.match.append(qStage, qCtl, opts(modeGroup, tolGroup()));
    function quizStop() { D.hush(); clearTimers(); listeners.delete('quiz'); Q.phase = 'idle'; target = null; }
    function paintQuiz() {
      qStage.textContent = ''; qCtl.textContent = '';
      if (Q.phase === 'idle') {
        const go = btn('btn-accent', T('התחלה: 10 סבבים')); go.addEventListener('click', () => quizStart());
        qStage.append(h('p', { class: 'vx-coach' }, T('האפליקציה מנגנת, ואתם שרים בחזרה. כל אוקטבה נחשבת.')),
          V.best ? h('p', { class: 'vx-kick' }, T`שיא: ${V.best} מתוך 10`) : null);
        qCtl.append(go);
        return;
      }
      if (Q.phase === 'done') {
        const again = btn('btn-accent', T('עוד סבב')); again.addEventListener('click', () => quizStart());
        const t = h('h4', { class: 'vx-title', tabindex: '-1' }, T`סיימתם: ${Q.score} מתוך 10`);
        qStage.append(t, h('p', { class: 'vx-coach' }, Q.score >= 8 ? T('אוזן וקול מחוברים. נסו את "קפדני".') : Q.score >= 5 ? T('יפה! עוד כמה סבבים וזה יתיישב.') : T('זה בסדר להתחיל לאט. נסו את "קל", ושירו עם אוזניות.')));
        qCtl.append(again);
        setTimeout(() => t.focus(), 60);
        return;
      }
      const replay = icoBtn('vx-ib', 'again', T('השמעה שוב')); replay.addEventListener('click', () => ask(true));
      qStage.append(h('p', { class: 'vx-kick' }, T`סבב ${Q.n + 1} מתוך 10`), h('h4', { class: 'vx-title' }, Q.text), qFeed);
      if (mic) {
        const skip = btn('btn-quiet', T('דילוג')); skip.addEventListener('click', () => answer(false));
        qCtl.append(replay, skip);
      } else {
        // no microphone: the singer compares by ear and says how it went
        const check = btn('btn-quiet', T('השמעת התשובה')); check.addEventListener('click', () => D.play(Q.ans, 0, 1.6, 0.55));
        const yes = btn('btn-accent', T('הצלחתי')), no = btn('btn-quiet', T('עוד לא'));
        yes.addEventListener('click', () => answer(true)); no.addEventListener('click', () => answer(false));
        qCtl.append(replay, check, yes, no);
      }
      placeMeter();
    }
    async function quizStart() {
      if (needVoice(quizStart)) return;
      D.prepare(); await micOn();
      Q.n = 0; Q.score = 0; Q.phase = 'ask'; listeners.set('quiz', quizHear); newQ();
    }
    function newQ() {
      const lo = V.lo + 2, hi = V.hi - 2, beg = D.level() === 'beginner';
      if (V.mode === 'iv') {
        const [iv, name] = pick(beg ? IVS.slice(0, 3) : IVS);
        const root = lo + rand(Math.max(1, hi - iv - lo + 1));
        Q.ans = root + iv; Q.prompt = [[root, 0]]; Q.text = T`שמעו את הצליל, ושירו ${T(name)} מעליו.`;
      } else if (V.mode === 'chord') {
        const root = lo + rand(Math.max(1, hi - 7 - lo + 1)), minor = !beg && Math.random() < 0.4, third = minor ? 3 : 4;
        const [iv, nm] = pick([[0, 'השורש'], [third, 'הטרצה'], [7, 'הקווינטה']]);
        Q.ans = root + iv; Q.prompt = [[root, 0], [root + third, 0.35], [root + 7, 0.7], [root, 1.2], [root + third, 1.2], [root + 7, 1.2]];
        Q.text = T`שמעו את האקורד (${minor ? T('מינור') : T('מז\'ור')}), ושירו את ${T(nm)} שלו.`;
      } else {
        const m = lo + rand(Math.max(1, hi - lo + 1)); Q.ans = m; Q.prompt = [[m, 0]]; Q.text = T('שמעו את הצליל ושירו אותו בחזרה.');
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

    // ---------- where the live pitch goes: inside the stage of the open tab ----------
    function placeMeter() { ({ warm: wStage, pitch: pStage, match: qStage })[tab].appendChild(meter); }
    function showTab() {
      TABS.forEach(([k]) => { panels[k].hidden = k !== tab; });
      hero.hidden = tab !== 'warm';
      target = tab === 'pitch' && pSel.value ? +pSel.value : null;
      placeMeter(); if (mic) resize();
    }
    function stopAll() { warmStop(); quizStop(); paintQuiz(); }

    paintVoice(); paintSteps(); paintPitchIdle(); paintQuiz(); showTab();
    return {
      prepare() { D.prepare(); paintVoice(); },
      stop() { stopAll(); stopRange(); micOff(); if (dlg.open) { quiet = true; closeDlg(); } }
    };
  }
  window.SoniqVoice = { mount };
})();
