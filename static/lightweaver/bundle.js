/* @ds-bundle: {"format":4,"namespace":"Lightweaver","components":[{"name":"PageHeader"},{"name":"Tabs"},{"name":"StatTile"},{"name":"Card"},{"name":"Table"},{"name":"LevelMeter"},{"name":"ProgressBar"},{"name":"Timeline"},{"name":"Badge"},{"name":"Callout"},{"name":"EmptyState"},{"name":"Button"},{"name":"Chips"},{"name":"Select"},{"name":"Field"},{"name":"ModeMenu"},{"name":"BottomSheet"},{"name":"StartCard"},{"name":"Filter"}]} */
(function () {
  'use strict';

  // Tabs: root holds [role=tablist] with [role=tab][aria-controls] buttons and [role=tabpanel] sections.
  function tabs(root, opts) {
    opts = opts || {};
    var list = root.querySelector('[role="tablist"]');
    if (!list) return null;
    var all = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    function panelOf(tab) { return root.querySelector('#' + tab.getAttribute('aria-controls')); }
    function select(tab, focus, fromHash) {
      all.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var p = panelOf(t);
        if (p) p.hidden = !on;
      });
      if (focus) tab.focus();
      if (opts.hash !== false && !fromHash) {
        try { history.replaceState(null, '', '#' + tab.getAttribute('aria-controls')); } catch (e) { /* sandboxed */ }
      }
      if (opts.onChange) opts.onChange(tab.getAttribute('aria-controls'));
    }
    all.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t, false); });
      t.addEventListener('keydown', function (e) {
        var j = null;
        if (e.key === 'ArrowRight') j = (i + 1) % all.length;
        if (e.key === 'ArrowLeft') j = (i - 1 + all.length) % all.length;
        if (e.key === 'Home') j = 0;
        if (e.key === 'End') j = all.length - 1;
        if (j !== null) { e.preventDefault(); select(all[j], true); }
      });
    });
    var start = all[0];
    var h = (location.hash || '').slice(1);
    all.forEach(function (t) { if (h && t.getAttribute('aria-controls') === h) start = t; });
    all.forEach(function (t) { if (t.getAttribute('aria-selected') === 'true' && !h) start = t; });
    select(start, false, true);
    return { select: function (id) { all.forEach(function (t) { if (t.getAttribute('aria-controls') === id) select(t, false); }); } };
  }

  // Chips: single-select filter group. onChange gets the pressed chip's data-value ('' for "Alle").
  function chips(root, onChange) {
    var all = Array.prototype.slice.call(root.querySelectorAll('.lw-chip'));
    all.forEach(function (c) {
      c.addEventListener('click', function () {
        all.forEach(function (o) { o.setAttribute('aria-pressed', o === c ? 'true' : 'false'); });
        if (onChange) onChange(c.getAttribute('data-value') || '');
      });
    });
  }

  function fmt(v) { return String(Math.round(v * 10) / 10).replace('.', ','); }

  // LevelMeter: fills el with 4 segments. now = current level, goal = target (optional), 0-4.
  function level(el, now, goal, opts) {
    opts = opts || {};
    if (goal == null) goal = now;
    el.classList.add('lw-level');
    if (opts.alt) el.classList.add('lw-level--alt');
    el.textContent = '';
    var bar = document.createElement('span');
    bar.className = 'lw-level__bar';
    bar.setAttribute('role', 'img');
    bar.setAttribute('aria-label', 'Level ' + fmt(now) + ' von 4' + (goal > now ? ', Ziel ' + fmt(goal) : ''));
    for (var i = 0; i < 4; i++) {
      var seg = document.createElement('span');
      seg.className = 'lw-level__seg';
      var g = Math.max(0, Math.min(1, goal - i)), n = Math.max(0, Math.min(1, now - i));
      if (g > 0) { var gi = document.createElement('i'); gi.className = 'lw-level__goal'; gi.style.setProperty('--w', g * 100 + '%'); seg.appendChild(gi); }
      if (n > 0) { var ni = document.createElement('i'); ni.className = 'lw-level__now'; ni.style.setProperty('--w', n * 100 + '%'); seg.appendChild(ni); }
      bar.appendChild(seg);
    }
    el.appendChild(bar);
    if (opts.text !== false) {
      var t = document.createElement('span');
      t.className = 'lw-level__text';
      t.textContent = goal > now ? fmt(now) + ' → ' + fmt(goal) : fmt(now);
      el.appendChild(t);
    }
    return el;
  }

  // ModeMenu: btn = button.lw-modebtn[aria-controls], its menu = .lw-modemenu. Outside click and Esc close it.
  function menu(btn) {
    var m = document.getElementById(btn.getAttribute('aria-controls'));
    if (!m) return null;
    function set(open) { m.hidden = !open; btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
    set(false);
    btn.addEventListener('click', function (e) { e.stopPropagation(); set(m.hidden); });
    m.addEventListener('click', function () { set(false); });
    document.addEventListener('click', function (e) { if (!m.hidden && !m.contains(e.target) && e.target !== btn) set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !m.hidden) { set(false); btn.focus(); } });
    return { open: function () { set(true); }, close: function () { set(false); } };
  }

  // BottomSheet: scrim = .lw-scrim holding one .lw-sheet. open() starts at the top and focuses the sheet.
  function sheet(scrim) {
    var s = scrim.querySelector('.lw-sheet'), back = null;
    function close() { if (scrim.hidden) return; scrim.hidden = true; if (back && back.focus) back.focus({ preventScroll: true }); }
    function open() { back = document.activeElement; scrim.hidden = false; s.scrollTop = 0; s.setAttribute('tabindex', '-1'); s.focus({ preventScroll: true }); }
    scrim.hidden = true;
    scrim.addEventListener('click', function (e) { if (e.target === scrim || e.target.closest('[data-lw-close]')) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    return { open: open, close: close };
  }

  window.Lightweaver = { tabs: tabs, chips: chips, level: level, menu: menu, sheet: sheet, format: fmt, version: '1.1' };
})();
