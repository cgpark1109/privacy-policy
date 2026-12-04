/* Kana stroke order viewer and tracing pad, for the Japanese guides (/ko/japanese/) and Kana Quiz.
   Source: _src/japanese/stroke.js, copied to /ko/japanese/stroke.js by build.py. Needs window.KANA_STROKES
   (stroke-data.js, from KanjiVG, CC BY-SA 3.0). Styles are in /assets/site.css (.ks-*).

   window.KanaStroke.open(text, list) opens a dialog for the kana in text; list (optional) is the page's sequence of
   kana for the previous/next buttons. On guide pages, every .kana element whose characters all have stroke data
   becomes a button that opens the dialog. */
(function () {
  'use strict';
  var DATA = window.KANA_STROKES || {};
  var NS = 'http://www.w3.org/2000/svg';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var dialog, state = { chars: [], i: 0, list: null, at: -1 }, timers = [];

  function has(text) {
    var chars = Array.from(text.trim());
    return chars.length > 0 && chars.every(function (c) { return DATA[c]; });
  }
  function el(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function svgBox(cls) {
    var s = el('svg', { viewBox: '0 0 109 109', class: cls, 'aria-hidden': 'true' });
    el('path', { d: 'M54.5 4V105M4 54.5H105', class: 'ks-guide' }, s);  // cross guide lines, like practice paper
    return s;
  }
  function ghost(svg, ch, cls) {
    var g = el('g', { class: cls }, svg);
    DATA[ch].p.forEach(function (d) { el('path', { d: d }, g); });
    return g;
  }

  /* ---------- the dialog ---------- */
  function build() {
    dialog = document.createElement('dialog');
    dialog.className = 'ks-dialog';
    dialog.setAttribute('aria-labelledby', 'ks-title');
    dialog.innerHTML = '<div class="ks-body">' +
      '<div class="ks-head"><h2 id="ks-title">쓰는 순서</h2><button type="button" class="ks-close" data-ks="close" aria-label="닫기">×</button></div>' +
      '<div class="ks-chips" role="tablist" aria-label="글자 고르기"></div>' +
      '<div class="ks-panes">' +
      '  <section class="ks-pane"><h3>순서 보기 <span class="ks-count"></span></h3><div class="ks-anim"></div>' +
      '    <div class="ks-actions"><button type="button" class="ks-btn" data-ks="replay">다시 보기</button>' +
      '    <button type="button" class="ks-btn" data-ks="listen">듣기</button></div></section>' +
      '  <section class="ks-pane"><h3>따라 쓰기</h3><div class="ks-pad"></div>' +
      '    <div class="ks-actions"><button type="button" class="ks-btn" data-ks="clear">지우기</button>' +
      '    <button type="button" class="ks-btn" data-ks="ghost" aria-pressed="true">글자 보이기</button></div></section>' +
      '</div>' +
      '<div class="ks-nav"><button type="button" class="ks-btn" data-ks="prev">← 이전 글자</button>' +
      '<button type="button" class="ks-btn" data-ks="next">다음 글자 →</button></div>' +
      '<p class="ks-credit">획순 데이터: <a href="https://kanjivg.tagaini.net" target="_blank" rel="noopener">KanjiVG</a> (CC BY-SA 3.0)</p></div>';
    document.body.appendChild(dialog);
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) return close();  // click on the backdrop
      var b = e.target.closest('[data-ks]');
      if (!b) return;
      var a = b.getAttribute('data-ks');
      if (a === 'close') close();
      else if (a === 'replay') animate();
      else if (a === 'listen') listen();
      else if (a === 'clear') clearPad();
      else if (a === 'ghost') toggleGhost(b);
      else if (a === 'prev' || a === 'next') step(a === 'next' ? 1 : -1);
      else if (a === 'char') { state.i = +b.getAttribute('data-i'); show(); }
    });
    dialog.addEventListener('close', function () { stop(); });
  }

  function close() { stop(); if (dialog.open) dialog.close(); }
  function stop() { timers.forEach(clearTimeout); timers = []; }

  function open(text, list) {
    if (!has(text)) return;
    if (!dialog) build();
    state.chars = Array.from(text.trim());
    state.i = 0;
    state.list = list || null;
    state.at = list ? list.indexOf(text) : -1;
    show();
    if (!dialog.open) {
      if (dialog.showModal) dialog.showModal(); else dialog.setAttribute('open', '');
    }
  }

  function show() {
    var chips = dialog.querySelector('.ks-chips');
    chips.innerHTML = state.chars.length > 1 ? state.chars.map(function (c, i) {
      return '<button type="button" class="ks-chip" data-ks="char" data-i="' + i + '" role="tab" aria-selected="' + (i === state.i) + '" lang="ja">' + c + '</button>';
    }).join('') : '';
    var ch = state.chars[state.i];
    dialog.querySelector('#ks-title').innerHTML = '<span lang="ja">' + state.chars.join('') + '</span> 쓰는 순서';
    dialog.querySelector('.ks-count').textContent = DATA[ch].p.length + '획';
    var nav = dialog.querySelector('.ks-nav');
    nav.hidden = !state.list || state.at < 0;
    if (!nav.hidden) {
      nav.querySelector('[data-ks="prev"]').disabled = state.at <= 0;
      nav.querySelector('[data-ks="next"]').disabled = state.at >= state.list.length - 1;
    }
    drawAnim(ch);
    drawPad(ch);
    animate();
  }

  function step(d) {
    var j = state.at + d;
    if (!state.list || j < 0 || j >= state.list.length) return;
    open(state.list[j], state.list);
  }

  /* ---------- stroke animation ---------- */
  function drawAnim(ch) {
    var box = dialog.querySelector('.ks-anim');
    box.innerHTML = '';
    var svg = svgBox('ks-svg');
    ghost(svg, ch, 'ks-ghost');
    var g = el('g', { class: 'ks-strokes' }, svg);
    var nums = el('g', { class: 'ks-nums' }, svg);
    DATA[ch].p.forEach(function (d, i) {
      el('path', { d: d }, g);
      var t = el('text', { x: DATA[ch].n[i][0], y: DATA[ch].n[i][1] }, nums);
      t.textContent = i + 1;
    });
    box.appendChild(svg);
  }

  function animate() {
    stop();
    var paths = dialog.querySelectorAll('.ks-strokes path'), nums = dialog.querySelectorAll('.ks-nums text');
    var t = 200;
    Array.prototype.forEach.call(paths, function (p, i) {
      var len = p.getTotalLength ? p.getTotalLength() : 100;
      p.style.transition = 'none';
      p.style.strokeDasharray = len + ' ' + len;
      p.style.strokeDashoffset = reduce ? 0 : len;
      nums[i].style.opacity = reduce ? 1 : 0;
      if (reduce) return;
      var dur = Math.round(250 + len * 7);
      timers.push(setTimeout(function () {
        nums[i].style.opacity = 1;
        p.style.transition = 'stroke-dashoffset ' + dur + 'ms linear';
        p.style.strokeDashoffset = 0;
      }, t));
      t += dur + 180;
    });
  }

  function listen() {
    var text = state.chars.join('');
    if (window.jaSpeak) return window.jaSpeak(text);
    var b = document.createElement('button');  // let the page's listen script (SAY_SCRIPT) play it
    b.className = 'say';
    b.hidden = true;
    b.setAttribute('data-say', text);
    b.setAttribute('data-lang', 'ja-JP');
    document.body.appendChild(b);
    b.click();
    b.remove();
  }

  /* ---------- tracing pad ---------- */
  function drawPad(ch) {
    var box = dialog.querySelector('.ks-pad');
    box.innerHTML = '';
    var svg = svgBox('ks-svg ks-draw');
    var gh = ghost(svg, ch, 'ks-trace');
    gh.style.display = dialog.querySelector('[data-ks="ghost"]').getAttribute('aria-pressed') === 'true' ? '' : 'none';
    var ink = el('g', { class: 'ks-ink' }, svg);
    box.appendChild(svg);
    var cur = null, pts = [];
    function pos(e) {
      var m = svg.getScreenCTM();
      if (!m) return [0, 0];
      var p = svg.createSVGPoint();
      p.x = e.clientX; p.y = e.clientY;
      p = p.matrixTransform(m.inverse());
      return [Math.round(p.x * 10) / 10, Math.round(p.y * 10) / 10];
    }
    svg.addEventListener('pointerdown', function (e) {
      e.preventDefault();
      svg.setPointerCapture(e.pointerId);
      pts = [pos(e)];
      cur = el('path', { d: 'M' + pts[0].join(' ') }, ink);
    });
    svg.addEventListener('pointermove', function (e) {
      if (!cur) return;
      pts.push(pos(e));
      cur.setAttribute('d', 'M' + pts.map(function (q) { return q.join(' '); }).join(' L'));
    });
    function end() { cur = null; }
    svg.addEventListener('pointerup', end);
    svg.addEventListener('pointercancel', end);
  }
  function clearPad() { var ink = dialog.querySelector('.ks-ink'); if (ink) ink.innerHTML = ''; }
  function toggleGhost(b) {
    var on = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', on);
    b.textContent = on ? '글자 보이기' : '글자 숨기기';
    var g = dialog.querySelector('.ks-trace');
    if (g) g.style.display = on ? '' : 'none';
  }

  /* ---------- guide pages: kana become buttons ---------- */
  function enhance(root) {
    var items = Array.prototype.filter.call((root || document).querySelectorAll('.article .kana'), function (n) { return has(n.textContent); });
    var list = items.map(function (n) { return n.textContent.trim(); });
    items.forEach(function (n) {
      n.classList.add('ks-open');
      n.setAttribute('role', 'button');
      n.setAttribute('tabindex', '0');
      n.setAttribute('aria-label', n.textContent.trim() + ' 쓰는 순서 보기');
      n.title = '쓰는 순서 보기';
      function go() { open(n.textContent, list); }
      n.addEventListener('click', go);
      n.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
    });
    return items.length;
  }

  window.KanaStroke = { open: open, has: has, enhance: enhance, close: function () { if (dialog) close(); } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { enhance(); });
  else enhance();
})();
