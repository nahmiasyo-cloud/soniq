/* a11y-menu.js: a small accessibility preferences menu (Hebrew and English).
   It only changes presentation (text size, contrast, font, link underlines, spacing, motion).
   It never changes the page's structure, roles or names, and it does not make a site accessible
   by itself: the site must be accessible without it. Choices are stored in this browser only. */
(function () {
  'use strict';
  var root = document.documentElement;
  var he = (root.lang || '').toLowerCase().indexOf('he') === 0;
  var T = he ? {
    open: 'תפריט נגישות', title: 'תפריט נגישות', close: 'סגירה',
    size: 'גודל טקסט', smaller: 'הקטנת טקסט', larger: 'הגדלת טקסט',
    contrast: 'ניגודיות גבוהה', font: 'גופן קריא', links: 'הדגשת קישורים',
    spacing: 'ריווח טקסט', still: 'עצירת אנימציות', reset: 'איפוס הגדרות',
    statement: 'הצהרת נגישות', on: 'מופעל', off: 'כבוי', sizeNow: 'גודל טקסט: ',
    resetDone: 'ההגדרות אופסו', note: 'ההגדרות נשמרות בדפדפן הזה בלבד.'
  } : {
    open: 'Accessibility menu', title: 'Accessibility menu', close: 'Close',
    size: 'Text size', smaller: 'Smaller text', larger: 'Larger text',
    contrast: 'High contrast', font: 'Readable font', links: 'Highlight links',
    spacing: 'Text spacing', still: 'Stop animations', reset: 'Reset settings',
    statement: 'Accessibility statement', on: 'on', off: 'off', sizeNow: 'Text size: ',
    resetDone: 'Settings reset', note: 'Settings are saved in this browser only.'
  };
  var ZOOMS = [1, 1.15, 1.3, 1.5];
  var TOGGLES = ['contrast', 'font', 'links', 'spacing', 'still'];
  var KEY = 'klivox-join-a11y';
  var state = { zoom: 0 };

  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || '{}'); if (s && typeof s === 'object') state = s; } catch (e) {}
    if (!(state.zoom >= 0 && state.zoom < ZOOMS.length)) state.zoom = 0;
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

  function apply() {
    for (var i = 0; i < TOGGLES.length; i++) root.classList.toggle('yn-' + TOGGLES[i], !!state[TOGGLES[i]]);
    root.classList.toggle('yn-zoom', state.zoom > 0);
    if (state.zoom > 0) root.style.setProperty('--yn-zoom', String(ZOOMS[state.zoom]));
    else root.style.removeProperty('--yn-zoom');
    if (!root.getAttribute('style')) root.removeAttribute('style');
    // keep the page's own pause button (if any) in sync with "stop animations"
    var pause = document.querySelector('[data-pause]');
    if (pause) {
      pause.setAttribute('aria-pressed', state.still ? 'true' : 'false');
      root.classList.toggle('motion-paused', !!state.still);
    }
  }

  load();
  apply(); // apply saved choices as early as possible

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k)) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }

  function build() {
    var wrap = el('div', { 'class': 'yn-a11y' });
    var btn = el('button', { type: 'button', 'class': 'yn-a11y-btn', 'aria-haspopup': 'dialog', 'aria-label': T.open });
    btn.innerHTML = '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true" focusable="false"><circle cx="12" cy="4" r="2.2" fill="currentColor"/><path d="M4 7.5c2.6.8 5.3 1.2 8 1.2s5.4-.4 8-1.2l.5 1.9c-2 .6-4.1 1-6.2 1.2v3.2l2.6 7.6-1.9.7L12.6 15h-1.2L9 22.1l-1.9-.7 2.6-7.6v-3.2C7.6 10.4 5.5 10 3.5 9.4z" fill="currentColor"/></svg>';

    var dlg = el('dialog', { 'class': 'yn-a11y-panel', 'aria-labelledby': 'yn-a11y-title' });
    var head = el('div', { 'class': 'yn-a11y-head' });
    head.appendChild(el('h2', { id: 'yn-a11y-title' }, T.title));
    var close = el('button', { type: 'button', 'class': 'yn-a11y-close' }, T.close);
    head.appendChild(close);
    dlg.appendChild(head);

    var status = el('p', { 'class': 'yn-a11y-status', role: 'status' });

    var sizeGroup = el('div', { 'class': 'yn-a11y-size', role: 'group', 'aria-labelledby': 'yn-a11y-size-l' });
    sizeGroup.appendChild(el('span', { id: 'yn-a11y-size-l', 'class': 'yn-a11y-label' }, T.size));
    var minus = el('button', { type: 'button' }, T.smaller);
    var plus = el('button', { type: 'button' }, T.larger);
    sizeGroup.appendChild(minus); sizeGroup.appendChild(plus);
    dlg.appendChild(sizeGroup);

    var grid = el('div', { 'class': 'yn-a11y-grid' });
    var tbtns = {};
    for (var i = 0; i < TOGGLES.length; i++) {
      var key = TOGGLES[i];
      var b = el('button', { type: 'button', 'class': 'yn-a11y-toggle', 'aria-pressed': state[key] ? 'true' : 'false', 'data-key': key }, T[key]);
      tbtns[key] = b; grid.appendChild(b);
    }
    dlg.appendChild(grid);

    var foot = el('div', { 'class': 'yn-a11y-foot' });
    var reset = el('button', { type: 'button', 'class': 'yn-a11y-reset' }, T.reset);
    foot.appendChild(reset);
    var stmt = document.querySelector('a[href$="accessibility.html"]');
    if (stmt) foot.appendChild(el('a', { href: stmt.getAttribute('href') }, T.statement));
    dlg.appendChild(foot);
    dlg.appendChild(el('p', { 'class': 'yn-a11y-note' }, T.note));
    dlg.appendChild(status);

    function say(msg) { status.textContent = ''; setTimeout(function () { status.textContent = msg; }, 40); }
    function sync() {
      for (var k in tbtns) tbtns[k].setAttribute('aria-pressed', state[k] ? 'true' : 'false');
      minus.disabled = state.zoom === 0; plus.disabled = state.zoom === ZOOMS.length - 1;
    }
    // keep the reader in the same place: text size and spacing change the page height,
    // so remember how far into the current section the screen is and go back to the same point.
    // Sections are never transformed, so this stays exact when a setting is switched back off.
    function anchor() {
      var secs = document.querySelectorAll('body > header, main > section, body > footer');
      for (var i = 0; i < secs.length; i++) {
        var r = secs[i].getBoundingClientRect();
        if (r.bottom > 0) return { el: secs[i], f: r.height ? -r.top / r.height : 0 };
      }
      return null;
    }
    function isDefault() {
      if (state.zoom > 0) return false;
      for (var i = 0; i < TOGGLES.length; i++) if (state[TOGGLES[i]]) return false;
      return true;
    }
    var home = null; // scroll position taken when leaving the default look, to land on the exact pixel when coming back
    function changed(msg) {
      var a = window.scrollY > 0 ? anchor() : null;
      // the page still shows the previous look here (state is already updated, the classes are not)
      if (!/(^|\s)yn-/.test(root.className)) home = window.scrollY;
      apply(); save(); sync();
      if (a) {
        var r = a.el.getBoundingClientRect();
        var top = window.scrollY + r.top + a.f * r.height;
        if (isDefault() && home !== null && Math.abs(top - home) <= 4) top = home;
        window.scrollTo({ top: Math.round(top), behavior: 'instant' });
      }
      if (msg) say(msg);
    }

    grid.addEventListener('click', function (e) {
      var t = e.target.closest('.yn-a11y-toggle'); if (!t) return;
      var k = t.getAttribute('data-key'); state[k] = !state[k];
      changed(T[k] + ': ' + (state[k] ? T.on : T.off));
    });
    minus.addEventListener('click', function () { if (state.zoom > 0) { state.zoom--; changed(T.sizeNow + Math.round(ZOOMS[state.zoom] * 100) + '%'); } });
    plus.addEventListener('click', function () { if (state.zoom < ZOOMS.length - 1) { state.zoom++; changed(T.sizeNow + Math.round(ZOOMS[state.zoom] * 100) + '%'); } });
    reset.addEventListener('click', function () { state = { zoom: 0 }; changed(T.resetDone); });

    btn.addEventListener('click', function () {
      sync();
      if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    });
    close.addEventListener('click', function () { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); });
    dlg.addEventListener('close', function () { btn.focus(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg && dlg.close) dlg.close(); }); // click on backdrop

    // the page's own pause button also updates the saved "stop animations" choice
    var pause = document.querySelector('[data-pause]');
    if (pause) pause.addEventListener('click', function () {
      setTimeout(function () { state.still = pause.getAttribute('aria-pressed') === 'true'; save(); sync(); }, 0);
    });

    wrap.appendChild(btn); wrap.appendChild(dlg);
    // put the trigger right after the skip link, so it is early in the tab order
    var skip = document.querySelector('.skip-link');
    if (skip && skip.parentNode === document.body) document.body.insertBefore(wrap, skip.nextSibling);
    else document.body.insertBefore(wrap, document.body.firstChild);
    sync();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
