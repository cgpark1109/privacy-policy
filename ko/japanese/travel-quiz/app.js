/* Travel Japanese Quiz (여행 회화 퀴즈, browser game): ten travel situations, each with phrases from the Japanese
   guides (/ko/japanese/). Questions alternate between "what does this mean?" (Japanese -> Korean meaning) and "what do
   you say?" (situation -> Japanese). Source: _src/travel_quiz/app.js, copied to ko/japanese/travel-quiz/ by build.py
   (build_travel_quiz); the phrases are in data.js. Same layout and styles as Kana Quiz (quiz.css, kana.css). */
(function () {
  'use strict';

  var PER_STAGE = 8;
  var STAGES = window.TRAVEL_QUIZ || [];
  function plain(j) { return j.replace(/\{([^{}|]+)\|[^{}]+\}/g, '$1'); }
  function ruby(j) {
    return esc(j).replace(/\{([^{}|]+)\|([^{}]+)\}/g, '<ruby>$1<rt>$2</rt></ruby>');
  }

  /* ---------- storage ---------- */
  var KEY = 'kys_travel_ja_progress';
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(progress)); } catch (e) { /* private mode */ } }
  var progress = load();
  if (typeof progress !== 'object' || !progress.stars) progress = { stars: {} };
  function starsOf(i) { return progress.stars[i] || 0; }
  function unlocked(i) { return i === 0 || starsOf(i - 1) > 0; }
  function starsFor(score) { return score >= PER_STAGE ? 3 : score >= PER_STAGE - 1 ? 2 : score >= PER_STAGE - 3 ? 1 : 0; }

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  }
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  // Audio: a recording from window.KANA_AUDIO (window.JA_AUDIO, made by _src/japanese/make_audio.py) when there is one, otherwise the
  // browser's Japanese voice, only where the browser has one (it would read the kana with another voice).
  var RECORDED = window.JA_AUDIO || {};
  var hasVoice = false, player = null;
  function canSpeak(text) { return !!RECORDED[text] || hasVoice; }
  function checkVoices() {
    if (!('speechSynthesis' in window)) return;
    var had = hasVoice;
    hasVoice = speechSynthesis.getVoices().some(function (v) { return /^ja/i.test(v.lang); });
    if (hasVoice !== had && S.screen === 'quiz') render();
  }
  // Listening speed, shared with the guides' listen buttons (SAY_SCRIPT in build.py): [speech rate, playback rate]
  var SPEEDS = { slow: [0.6, 0.75], normal: [0.8, 1], fast: [1, 1.2] }, SPEED_KEY = 'kys_say_speed';
  function speedLevel() { try { return localStorage.getItem(SPEED_KEY) || 'normal'; } catch (e) { return 'normal'; } }
  function speed() { return SPEEDS[speedLevel()] || SPEEDS.normal; }
  function speedControl() {
    var c = speedLevel();
    return '<div class="say-speed" role="group" aria-label="듣기 속도"><span>속도</span>' + [['slow', '느리게'], ['normal', '보통'], ['fast', '빠르게']].map(function (x) {
      return '<button type="button" data-speed="' + x[0] + '" aria-pressed="' + (x[0] === c) + '">' + x[1] + '</button>';
    }).join('') + '</div>';
  }
  function speak(text) {
    if (RECORDED[text]) {
      if (player) player.pause();
      player = new Audio(RECORDED[text]);
      player.playbackRate = speed()[1];
      player.play();
      return;
    }
    if (!hasVoice) return;
    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'ja-JP';
    u.rate = speed()[0];
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  }
  var STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>';
  var LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8h-1V6A5 5 0 0 0 7 6v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zM9 6a3 3 0 0 1 6 0v2H9V6z"/></svg>';
  var SPEAKER = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';
  function starRow(n) {
    var h = '<span class="hq-stars" role="img" aria-label="별 3개 중 ' + n + '개">';
    for (var i = 1; i <= 3; i++) h += '<i class="' + (i <= n ? 'on' : '') + '">' + STAR + '</i>';
    return h + '</span>';
  }

  /* ---------- questions ---------- */
  function makeQuestions(si) {
    var st = STAGES[si];
    var picks = shuffle(st.items.slice());
    while (picks.length < PER_STAGE) picks = picks.concat(shuffle(st.items.slice()));
    picks = picks.slice(0, PER_STAGE);
    return picks.map(function (item, i) {
      // alternate: Japanese -> meaning, then situation -> Japanese
      var say = i % 2 === 1;
      var key = say ? function (x) { return x.j; } : function (x) { return x.m; };
      var wrong = shuffle(st.items.filter(function (x) { return x !== item; })).slice(0, 3);
      var choices = shuffle([item].concat(wrong)).map(key);
      return { item: item, say: say, choices: choices, answer: key(item) };
    });
  }

  /* ---------- state and rendering ---------- */
  var S = { screen: 'home' };
  var app = document.getElementById('hq-app');

  function renderHome() {
    var next = 0;
    for (var i = 0; i < STAGES.length; i++) if (unlocked(i) && starsOf(i) < 3) { next = i; break; }
    var total = 0;
    var cells = STAGES.map(function (st, i) {
      var s = starsOf(i);
      total += s;
      if (!unlocked(i)) {
        return '<li><button class="hq-stage locked" disabled aria-label="' + (i + 1) + '단계, ' + esc(st.title) + ', 잠김">' +
          '<span class="num">' + LOCK + '</span><span class="txt"><b>' + esc(st.title) + '</b><small>' + esc(st.desc) + '</small></span></button></li>';
      }
      return '<li><button class="hq-stage' + (i === next ? ' current' : '') + '" data-stage="' + i + '">' +
        '<span class="num">' + (i + 1) + '</span><span class="txt"><b>' + esc(st.title) + '</b><small>' + esc(st.desc) + '</small></span>' +
        starRow(s) + '</button></li>';
    }).join('');
    return '<div class="card hq-home"><div class="hq-home-head"><h2 id="hq-title" tabindex="-1">상황별 단계</h2>' +
      '<span class="hq-total">' + STAR + ' ' + total + ' / ' + STAGES.length * 3 + '</span></div>' +
      '<ol class="hq-stages">' + cells + '</ol>' +
      '<button class="btn hq-start" data-stage="' + next + '">' + (next + 1) + '단계 시작: ' + esc(STAGES[next].title) + '</button>' +
      '<p class="hq-note">기록은 이 브라우저에만 저장돼요.</p></div>';
  }

  function explainHtml(it) {
    return '<span class="tq-ja" lang="ja">' + ruby(it.j) + '</span><span class="tq-pron">' + esc(it.p) + '</span>' +
      '<span class="tq-mean">' + esc(it.m) + '</span>';
  }

  function pronOf(j) {
    var it = STAGES[S.stage].items.filter(function (x) { return x.j === j; })[0];
    return it ? it.p : '';
  }

  function renderQuiz() {
    var st = STAGES[S.stage], q = S.qs[S.i], it = q.item;
    var dots = S.qs.map(function (x, i) {
      var c = i < S.results.length ? (S.results[i] ? 'ok' : 'bad') : i === S.i ? 'now' : '';
      return '<i class="' + c + '"></i>';
    }).join('');
    var answered = S.picked != null;
    var choices = q.choices.map(function (c, i) {
      var cls = 'hq-choice long' + (q.say ? ' tq-ja-choice' : '');
      if (answered) {
        if (c === q.answer) cls += ' ok';
        else if (c === S.picked) cls += ' bad';
      }
      return '<button class="' + cls + '" data-choice="' + i + '"' + (answered ? ' disabled' : '') + '><span class="key">' + (i + 1) + '</span>' +
        (q.say ? '<span class="tq-choice-ja"><span lang="ja">' + ruby(c) + '</span><small>' + esc(pronOf(c)) + '</small></span>' : '<span>' + esc(c) + '</span>') + '</button>';
    }).join('');
    var fb = '';
    if (answered) {
      var ok = S.picked === q.answer;
      var hear = canSpeak(plain(it.j)) ? '<button class="hq-say small" data-action="say-answer" aria-label="정답 듣기">' + SPEAKER + '</button>' : '';
      fb = '<div class="hq-feedback ' + (ok ? 'ok' : 'bad') + '" id="hq-fb"><p class="verdict">' + (ok ? '정답!' : '아쉬워요.') + hear + '</p>' +
        '<p class="tq-explain">' + explainHtml(it) + '</p>' +
        '<button class="btn" id="hq-next" data-action="next">' + (S.i + 1 < S.qs.length ? '다음' : '결과 보기') + '</button></div>';
    }
    var ask, big;
    if (q.say) {
      ask = '이럴 때 일본어로 뭐라고 할까요?';
      big = '<p class="hq-big tq-situation">' + esc(it.s) + '</p>';
    } else {
      ask = '이 말은 무슨 뜻일까요?';
      var sayBtn = canSpeak(plain(it.j)) ? '<button class="hq-say" data-action="say" aria-label="듣기">' + SPEAKER + '</button>' : '';
      big = '<p class="hq-big tq-phrase" lang="ja"><span>' + ruby(it.j) + '</span>' + sayBtn + '</p>';
    }
    return '<div class="hq-quiz"><div class="hq-top"><button class="hq-back" data-action="home">← 단계 목록</button>' +
      (canSpeak(plain(it.j)) ? speedControl() : '') + '<span class="hq-where">' + (S.stage + 1) + '단계: ' + esc(st.title) + ' · ' + (S.i + 1) + '/' + S.qs.length + '</span></div>' +
      '<div class="hq-dots" aria-hidden="true">' + dots + '</div>' +
      '<div class="card hq-q"><p class="hq-ask" id="hq-ask" tabindex="-1">' + esc(ask) + '</p>' + big + '</div>' +
      '<div class="hq-choices tq-choices">' + choices + '</div>' + fb +
      '<p class="hq-keys">키보드 1–4로 답하고, Enter로 다음 문제로 넘어가요.</p></div>';
  }

  function renderResult() {
    var st = STAGES[S.stage], score = S.results.filter(Boolean).length, s = starsFor(score);
    var nextOpen = S.stage + 1 < STAGES.length && unlocked(S.stage + 1);
    var msg = s === 3 ? '완벽해요!' : s === 2 ? '잘했어요!' : s === 1 ? '단계 통과!' : '조금만 더 연습해요!';
    var sub = s === 0 ? (PER_STAGE - 3) + '개 이상 맞히면 다음 단계가 열려요.' : PER_STAGE + '문제 중 ' + score + '문제를 맞혔어요.';
    var seen = {};
    var mistakes = S.qs.filter(function (q, i) {
      if (S.results[i] || seen[q.item.j]) return false;
      seen[q.item.j] = true;
      return true;
    }).map(function (q) { return '<li class="tq-review">' + explainHtml(q.item) + '</li>'; }).join('');
    var guide = '/ko/japanese/' + st.guide[0] + '/';
    return '<div class="hq-result"><div class="card hq-res"><h2 id="hq-res" tabindex="-1">' + msg + '</h2>' + starRow(s) +
      '<p class="hq-score">' + score + ' / ' + PER_STAGE + '</p><p>' + esc(sub) + '</p>' +
      '<div class="hq-actions"><button class="btn ghost" data-stage="' + S.stage + '">다시 하기</button>' +
      (nextOpen ? '<button class="btn" data-stage="' + (S.stage + 1) + '">다음 단계</button>' : '<button class="btn" data-action="home">단계 목록</button>') + '</div>' +
      '<p class="hq-guide">복습하기: <a href="' + guide + '">' + esc(st.guide[1]) + '</a></p></div>' +
      (mistakes ? '<div class="card"><h2>틀린 문장 다시 보기</h2><ul class="hq-review">' + mistakes + '</ul></div>' : '') + '</div>';
  }

  function render(focusId) {
    app.innerHTML = S.screen === 'quiz' ? renderQuiz() : S.screen === 'result' ? renderResult() : renderHome();
    var extra = document.getElementById('hq-static');
    if (extra) extra.hidden = S.screen !== 'home';
    if (focusId) { var f = document.getElementById(focusId); if (f) f.focus({ preventScroll: true }); }
  }
  function scrollToApp() {
    if (app.getBoundingClientRect().top < 0) app.scrollIntoView({ block: 'start' });
  }
  function start(si) {
    S = { screen: 'quiz', stage: si, qs: makeQuestions(si), i: 0, results: [], picked: null };
    render('hq-ask');
    scrollToApp();
  }
  function pick(i) {
    if (S.screen !== 'quiz' || S.picked != null) return;
    var q = S.qs[S.i];
    S.picked = q.choices[i];
    S.results.push(S.picked === q.answer);
    render('hq-next');
    var live = document.getElementById('live');
    if (live) live.textContent = (S.picked === q.answer ? '정답. ' : '오답. ') + plain(q.item.j) + ', ' + q.item.m;
  }
  function next() {
    if (S.picked == null) return;
    if (S.i + 1 < S.qs.length) { S.i++; S.picked = null; render('hq-ask'); return; }
    var s = starsFor(S.results.filter(Boolean).length);
    if (s > starsOf(S.stage)) { progress.stars[S.stage] = s; save(); }
    S.screen = 'result';
    render('hq-res');
    scrollToApp();
  }

  app.addEventListener('click', function (e) {
    var sb = e.target.closest('[data-speed]');
    if (sb) {
      try { localStorage.setItem(SPEED_KEY, sb.getAttribute('data-speed')); } catch (err) { /* private mode */ }
      app.querySelectorAll('[data-speed]').forEach(function (b) { b.setAttribute('aria-pressed', b === sb); });
      return;
    }
    var el = e.target.closest('[data-stage],[data-choice],[data-action]');
    if (!el || el.disabled) return;
    if (el.hasAttribute('data-stage')) return start(+el.getAttribute('data-stage'));
    if (el.hasAttribute('data-choice')) return pick(+el.getAttribute('data-choice'));
    var a = el.getAttribute('data-action');
    if (a === 'next') next();
    else if (a === 'say' || a === 'say-answer') speak(plain(S.qs[S.i].item.j));
    else if (a === 'home') { S = { screen: 'home' }; render('hq-title'); scrollToApp(); }
  });
  document.addEventListener('keydown', function (e) {
    if (S.screen !== 'quiz' || e.altKey || e.ctrlKey || e.metaKey) return;
    if (/^[1-4]$/.test(e.key)) { e.preventDefault(); pick(+e.key - 1); }
    else if (e.key === 'Enter' && S.picked != null && !(e.target.closest && e.target.closest('button'))) { e.preventDefault(); next(); }
  });
  if ('speechSynthesis' in window) {
    checkVoices();
    if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', checkVoices);
  }

  // Links from the guides open a stage directly: /ko/japanese/travel-quiz/#stage-3 (locked or not, for practice)
  var m = /^#stage-([1-9]|1[0-2])$/.exec(location.hash);
  if (m) {
    if (history.replaceState) history.replaceState(null, '', location.pathname);
    start(+m[1] - 1);
  } else {
    render();
  }

  // test hook
  window.__travel = { stages: STAGES, makeQuestions: makeQuestions, state: function () { return S; }, pick: pick, next: next, start: start };
})();
