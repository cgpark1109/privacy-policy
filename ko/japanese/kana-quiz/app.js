/* Kana Quiz (가나 퀴즈, browser game): ten stages, from hiragana and katakana to dakuon, youon, look-alike letters and
   reading words. Source: _src/kana_quiz/app.js, copied to ko/japanese/kana-quiz/ by build.py (build_kana_quiz). The page is
   an ordinary Korean site page (/ko/japanese/kana-quiz/); this script renders the game into #hq-app, with the Hangul Quiz
   styles (quiz.css) and markup. Readings use Hepburn romanization and a rough Hangul spelling, as in the Japanese
   basics guides (/ko/japanese/). Stage names and guide links must match KQ_STAGES in build.py. No frameworks. */
(function () {
  'use strict';

  var PER_STAGE = 8;

  /* ---------- data ---------- */
  // Each kana: [hiragana, katakana, romaji, Hangul]
  var GOJUON = [
    ['あ', 'ア', 'a', '아'], ['い', 'イ', 'i', '이'], ['う', 'ウ', 'u', '우'], ['え', 'エ', 'e', '에'], ['お', 'オ', 'o', '오'],
    ['か', 'カ', 'ka', '카'], ['き', 'キ', 'ki', '키'], ['く', 'ク', 'ku', '쿠'], ['け', 'ケ', 'ke', '케'], ['こ', 'コ', 'ko', '코'],
    ['さ', 'サ', 'sa', '사'], ['し', 'シ', 'shi', '시'], ['す', 'ス', 'su', '스'], ['せ', 'セ', 'se', '세'], ['そ', 'ソ', 'so', '소'],
    ['た', 'タ', 'ta', '타'], ['ち', 'チ', 'chi', '치'], ['つ', 'ツ', 'tsu', '쓰'], ['て', 'テ', 'te', '테'], ['と', 'ト', 'to', '토'],
    ['な', 'ナ', 'na', '나'], ['に', 'ニ', 'ni', '니'], ['ぬ', 'ヌ', 'nu', '누'], ['ね', 'ネ', 'ne', '네'], ['の', 'ノ', 'no', '노'],
    ['は', 'ハ', 'ha', '하'], ['ひ', 'ヒ', 'hi', '히'], ['ふ', 'フ', 'fu', '후'], ['へ', 'ヘ', 'he', '헤'], ['ほ', 'ホ', 'ho', '호'],
    ['ま', 'マ', 'ma', '마'], ['み', 'ミ', 'mi', '미'], ['む', 'ム', 'mu', '무'], ['め', 'メ', 'me', '메'], ['も', 'モ', 'mo', '모'],
    ['や', 'ヤ', 'ya', '야'], ['ゆ', 'ユ', 'yu', '유'], ['よ', 'ヨ', 'yo', '요'],
    ['ら', 'ラ', 'ra', '라'], ['り', 'リ', 'ri', '리'], ['る', 'ル', 'ru', '루'], ['れ', 'レ', 're', '레'], ['ろ', 'ロ', 'ro', '로'],
    ['わ', 'ワ', 'wa', '와'], ['を', 'ヲ', 'o', '오'], ['ん', 'ン', 'n', 'ㄴ·ㅁ·ㅇ'],
  ];
  // Pronunciation notes for Korean speakers, by romaji (shared by hiragana and katakana)
  var NOTES = {
    u: '입술을 둥글게 내밀지 않아서 \'우\'와 \'으\' 사이로 들려요.',
    shi: 'si가 아니라 shi예요. 한국어 \'시\'와 거의 같아요.',
    su: 'u가 약해서 \'수\'보다 \'스\'에 가깝게 들려요.',
    chi: 'ti가 아니라 chi예요. 한국어 \'치\'와 거의 같아요.',
    tsu: '혀끝을 윗니 뒤에 댔다 떼며 내는 소리로, \'쓰\'와 \'츠\' 사이예요.',
    fu: '윗니를 입술에 대지 않고 두 입술 사이로 바람을 내보내는 소리예요. \'후\'와 \'흐\' 사이로 들려요.',
    ra: 'ら행은 혀끝으로 윗잇몸을 한 번 가볍게 치는 소리예요.', ri: 'ら행은 혀끝으로 윗잇몸을 한 번 가볍게 치는 소리예요.',
    ru: 'ら행은 혀끝으로 윗잇몸을 한 번 가볍게 치는 소리예요.', re: 'ら행은 혀끝으로 윗잇몸을 한 번 가볍게 치는 소리예요.',
    ro: 'ら행은 혀끝으로 윗잇몸을 한 번 가볍게 치는 소리예요.',
    n: '뒤에 오는 소리에 따라 ㄴ, ㅁ, ㅇ처럼 바뀌어요. 혼자서 한 박자를 차지해요.',
  };
  var HIRA_NOTES = {
    'は': '조사 \'~은/는\'으로 쓰일 때는 wa로 읽어요.',
    'へ': '조사 \'~에, ~로\'로 쓰일 때는 e로 읽어요.',
    'を': 'お와 소리가 같고, \'~을/를\'이라는 조사로만 써요.',
  };
  var KATA_NOTES = { 'ヲ': 'オ와 소리가 같아요. 조사 を는 히라가나로 쓰기 때문에 실제로 볼 일은 거의 없어요.' };

  function kanaItems(from, to, script) {
    return GOJUON.slice(from, to).map(function (x) {
      var k = script === 'h' ? x[0] : x[1];
      var n = (script === 'h' ? HIRA_NOTES[k] : KATA_NOTES[k]) || NOTES[x[2]];
      return { k: k, r: x[2], h: x[3], n: n };
    });
  }
  // Rows: あ-さ = 0..15, た-は = 15..30, ま-ん = 30..46
  var H1 = kanaItems(0, 15, 'h'), H2 = kanaItems(15, 30, 'h'), H3 = kanaItems(30, 46, 'h');
  var K1 = kanaItems(0, 15, 'k'), K2 = kanaItems(15, 30, 'k'), K3 = kanaItems(30, 46, 'k');

  // Dakuon and handakuon (hiragana). ぢ and づ are left out: they sound the same as じ and ず.
  var DAKUON = [
    ['が', 'ga', '가'], ['ぎ', 'gi', '기'], ['ぐ', 'gu', '구'], ['げ', 'ge', '게'], ['ご', 'go', '고'],
    ['ざ', 'za', '자'], ['じ', 'ji', '지'], ['ず', 'zu', '즈'], ['ぜ', 'ze', '제'], ['ぞ', 'zo', '조'],
    ['だ', 'da', '다'], ['で', 'de', '데'], ['ど', 'do', '도'],
    ['ば', 'ba', '바'], ['び', 'bi', '비'], ['ぶ', 'bu', '부'], ['べ', 'be', '베'], ['ぼ', 'bo', '보'],
    ['ぱ', 'pa', '파'], ['ぴ', 'pi', '피'], ['ぷ', 'pu', '푸'], ['ぺ', 'pe', '페'], ['ぽ', 'po', '포'],
  ].map(function (x) {
    var row = x[1].charAt(0), n;
    if (row === 'g' || row === 'd') n = '목청을 울리는 소리예요. 맑은 소리(' + (row === 'g' ? 'か행' : 'た행') + ')와 구별하세요.';
    else if (row === 'b') n = 'は행에 점(゛)을 붙이면 h가 아니라 b 소리가 돼요.';
    else if (row === 'p') n = 'は행에 동그라미(゜)를 붙이면 p 소리가 돼요.';
    if (x[0] === 'じ') n = 'ぢ도 같은 소리(ji)예요. 보통은 じ로 써요.';
    if (x[0] === 'ず') n = 'づ도 같은 소리(zu)예요. 보통은 ず로 써요.';
    return { k: x[0], r: x[1], h: x[2], n: n };
  });

  // Youon (hiragana)
  var YOUON = [];
  [['き', 'ky', '캬', '큐', '쿄'], ['し', 'sh', '샤', '슈', '쇼'], ['ち', 'ch', '차', '추', '초'], ['に', 'ny', '냐', '뉴', '뇨'],
   ['ひ', 'hy', '햐', '휴', '효'], ['み', 'my', '먀', '뮤', '묘'], ['り', 'ry', '랴', '류', '료'], ['ぎ', 'gy', '갸', '규', '교'],
   ['じ', 'j', '자', '주', '조'], ['び', 'by', '뱌', '뷰', '뵤'], ['ぴ', 'py', '퍄', '퓨', '표']].forEach(function (x) {
    [['ゃ', 'a'], ['ゅ', 'u'], ['ょ', 'o']].forEach(function (y, i) {
      YOUON.push({ k: x[0] + y[0], r: x[1] + y[1], h: x[2 + i], n: '작은 ' + y[0] + '를 붙여 두 글자를 한 음절로 짧게 읽어요.' });
    });
  });

  // Look-alike letters: g = group; wrong choices come from the same group first
  var LOOKALIKE = [
    { k: 'さ', r: 'sa', h: '사', g: 1, n: 'さ는 아래 곡선이 왼쪽으로, ち는 오른쪽으로 볼록해요. き는 가로획이 두 개예요.' },
    { k: 'ち', r: 'chi', h: '치', g: 1, n: 'ち는 아래 곡선이 오른쪽으로, さ는 왼쪽으로 볼록해요.' },
    { k: 'き', r: 'ki', h: '키', g: 1, n: 'き는 가로획이 두 개, さ는 한 개예요.' },
    { k: 'ぬ', r: 'nu', h: '누', g: 2, n: 'ぬ는 끝에 작은 고리가 있고, め는 고리가 없어요.' },
    { k: 'め', r: 'me', h: '메', g: 2, n: 'め는 고리 없이 끝나고, ぬ는 끝에 고리가 있어요.' },
    { k: 'ね', r: 'ne', h: '네', g: 3, n: 'ね는 끝에 고리, れ는 바깥으로 뻗은 꼬리, わ는 고리 없이 둥글게 내려오는 곡선이에요.' },
    { k: 'れ', r: 're', h: '레', g: 3, n: 'れ는 끝이 바깥으로 뻗고, ね는 고리, わ는 둥근 곡선으로 끝나요.' },
    { k: 'わ', r: 'wa', h: '와', g: 3, n: 'わ는 고리 없이 둥글게 내려오고, ね는 끝에 고리가 있어요.' },
    { k: 'る', r: 'ru', h: '루', g: 4, n: 'る는 끝에 고리가 있고, ろ는 고리가 없어요.' },
    { k: 'ろ', r: 'ro', h: '로', g: 4, n: 'ろ는 고리 없이 끝나고, る는 끝에 고리가 있어요.' },
    { k: 'シ', r: 'shi', h: '시', g: 5, n: 'シ는 두 점이 왼쪽에 세로로 놓이고, 긴 획을 아래에서 위로 올려 그어요.' },
    { k: 'ツ', r: 'tsu', h: '쓰', g: 5, n: 'ツ는 두 점이 위쪽에 가로로 놓이고, 긴 획을 위에서 아래로 내려 그어요.' },
    { k: 'ソ', r: 'so', h: '소', g: 6, n: 'ソ는 두 획을 모두 위에서 아래로 그어요.' },
    { k: 'ン', r: 'n', h: 'ㄴ·ㅁ·ㅇ', g: 6, n: 'ン은 긴 획을 아래에서 위로 올려 그어서 더 눕듯이 기울어 있어요.' },
    { k: 'ウ', r: 'u', h: '우', g: 7, n: 'ウ는 위에 짧은 세로획이 있고, ワ는 없어요.' },
    { k: 'ワ', r: 'wa', h: '와', g: 7, n: 'ワ는 위에 짧은 세로획이 없어요.' },
    { k: 'ク', r: 'ku', h: '쿠', g: 8, n: 'ク 안에 짧은 획이 하나 더 있으면 タ(ta)예요.' },
    { k: 'タ', r: 'ta', h: '타', g: 8, n: 'タ는 ク 안에 짧은 획이 하나 더 있어요.' },
    { k: 'ス', r: 'su', h: '스', g: 9, n: 'ス는 아래로 두 다리를 벌린 모양이에요.' },
    { k: 'ヌ', r: 'nu', h: '누', g: 9, n: 'ヌ는 짧은 획이 가운데를 비스듬히 가로질러요.' },
    { k: 'コ', r: 'ko', h: '코', g: 10, n: 'コ는 아래 가로획이 세로획에서 끝나요.' },
    { k: 'ユ', r: 'yu', h: '유', g: 10, n: 'ユ는 아래 가로획이 세로획 밖으로 길게 나와요.' },
  ];

  // Words: k = word, r = romaji, h = Hangul, m = meaning
  var WORDS = [
    { k: 'ねこ', r: 'neko', h: '네코', m: '고양이' }, { k: 'いぬ', r: 'inu', h: '이누', m: '개' },
    { k: 'すし', r: 'sushi', h: '스시', m: '초밥' }, { k: 'さくら', r: 'sakura', h: '사쿠라', m: '벚꽃' },
    { k: 'やま', r: 'yama', h: '야마', m: '산' }, { k: 'みず', r: 'mizu', h: '미즈', m: '물' },
    { k: 'ともだち', r: 'tomodachi', h: '토모다치', m: '친구' }, { k: 'にほん', r: 'nihon', h: '니혼', m: '일본' },
    { k: 'かばん', r: 'kaban', h: '카반', m: '가방' }, { k: 'さかな', r: 'sakana', h: '사카나', m: '생선' },
    { k: 'くるま', r: 'kuruma', h: '쿠루마', m: '자동차' }, { k: 'でんしゃ', r: 'densha', h: '덴샤', m: '전철' },
    { k: 'しゃしん', r: 'shashin', h: '샤신', m: '사진' }, { k: 'ひと', r: 'hito', h: '히토', m: '사람' },
    { k: 'はな', r: 'hana', h: '하나', m: '꽃' }, { k: 'テレビ', r: 'terebi', h: '테레비', m: '텔레비전' },
    { k: 'カメラ', r: 'kamera', h: '카메라', m: '카메라' }, { k: 'パン', r: 'pan', h: '판', m: '빵' },
    { k: 'ピアノ', r: 'piano', h: '피아노', m: '피아노' }, { k: 'ホテル', r: 'hoteru', h: '호테루', m: '호텔' },
    { k: 'トマト', r: 'tomato', h: '토마토', m: '토마토' }, { k: 'メロン', r: 'meron', h: '메론', m: '멜론' },
    { k: 'ラーメン', r: 'rāmen', h: '라-멘', m: '라멘', n: 'ー는 앞 모음을 한 박자 길게 끄는 장음 부호예요.' },
    { k: 'ケーキ', r: 'kēki', h: '케-키', m: '케이크', n: 'ー는 앞 모음을 한 박자 길게 끄는 장음 부호예요.' },
    { k: 'コーヒー', r: 'kōhī', h: '코-히-', m: '커피', n: 'ー는 앞 모음을 한 박자 길게 끄는 장음 부호예요.' },
  ];

  // kind: 'letter' (kana <-> sound, alternating), 'read' (word -> reading)
  var STAGES = [
    { title: '히라가나 1', desc: 'あ행부터 さ행까지 (あ, か, さ)', kind: 'letter', items: H1, guide: ['hiragana', '히라가나 46자 외우기'] },
    { title: '히라가나 2', desc: 'た행부터 は행까지 (た, な, は)', kind: 'letter', items: H2, guide: ['hiragana', '히라가나 46자 외우기'] },
    { title: '히라가나 3', desc: 'ま행부터 ん까지 (ま, や, ら, わ)', kind: 'letter', items: H3, guide: ['hiragana', '히라가나 46자 외우기'] },
    { title: '가타카나 1', desc: 'ア행부터 サ행까지 (ア, カ, サ)', kind: 'letter', items: K1, guide: ['katakana', '가타카나 46자 외우기'] },
    { title: '가타카나 2', desc: 'タ행부터 ハ행까지 (タ, ナ, ハ)', kind: 'letter', items: K2, guide: ['katakana', '가타카나 46자 외우기'] },
    { title: '가타카나 3', desc: 'マ행부터 ン까지 (マ, ヤ, ラ, ワ)', kind: 'letter', items: K3, guide: ['katakana', '가타카나 46자 외우기'] },
    { title: '탁음·반탁음', desc: 'が, ざ, だ, ば, ぱ', kind: 'letter', items: DAKUON, guide: ['dakuon-youon', '탁음, 반탁음, 요음'] },
    { title: '요음', desc: 'きゃ, しゅ, ちょ처럼 작은 ゃゅょ', kind: 'letter', items: YOUON, guide: ['dakuon-youon', '탁음, 반탁음, 요음'] },
    { title: '헷갈리는 글자', desc: 'さ·ち, ぬ·め, シ·ツ, ソ·ン', kind: 'letter', items: LOOKALIKE, group: true, guide: ['katakana', '가타카나 46자 외우기'] },
    { title: '단어 읽기', desc: 'ねこ, さくら, テレビ, コーヒー', kind: 'read', items: WORDS, guide: ['', '일본어 기초 가이드'] },
  ];

  /* ---------- storage ---------- */
  var KEY = 'kys_kana_progress';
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
  function sound(x) { return x.r + ' · ' + x.h; }
  // Audio: a recording from window.KANA_AUDIO (made by _src/japanese/make_audio.py) when there is one, otherwise the
  // browser's Japanese voice, only where the browser has one (it would read the kana with another voice).
  var RECORDED = window.KANA_AUDIO || {};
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
      // letter stages alternate: show the kana and ask for its sound, or the other way round
      var write = st.kind === 'letter' && i % 2 === 1;
      var key = write ? function (x) { return x.k; } : sound;
      var seen = {};
      seen[key(item)] = true;
      seen[item.r] = true;
      function ok(x) {
        var v = key(x);
        if (seen[v] || seen[x.r]) return false;  // never two choices with the same sound
        seen[v] = true; seen[x.r] = true;
        return true;
      }
      var wrong = [];
      if (st.group) wrong = shuffle(st.items.filter(function (x) { return x.g === item.g; })).filter(ok);
      var rest = shuffle(st.items.slice());
      // words: wrong choices of about the same length, so the answer can't be spotted by length alone
      if (st.kind === 'read') rest.sort(function (x, y) { return Math.abs(x.k.length - item.k.length) - Math.abs(y.k.length - item.k.length); });
      wrong = wrong.concat(rest.filter(ok)).slice(0, 3);
      var choices = shuffle([item].concat(wrong)).map(key);
      return { item: item, write: write, choices: choices, answer: key(item) };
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
    return '<div class="card hq-home"><div class="hq-home-head"><h2 id="hq-title" tabindex="-1">단계</h2>' +
      '<span class="hq-total">' + STAR + ' ' + total + ' / ' + STAGES.length * 3 + '</span></div>' +
      '<ol class="hq-stages">' + cells + '</ol>' +
      '<button class="btn hq-start" data-stage="' + next + '">' + (next + 1) + '단계 시작: ' + esc(STAGES[next].title) + '</button>' +
      '<p class="hq-note">기록은 이 브라우저에만 저장돼요.</p></div>';
  }

  function prompt(q, st) {
    if (q.write) return { ask: '이 소리를 나타내는 글자는?', big: sound(q.item), latin: true };
    if (st.kind === 'read') return { ask: '이 단어는 어떻게 읽을까요?', big: q.item.k, say: q.item.k };
    return { ask: '이 글자는 어떻게 읽을까요?', big: q.item.k, say: q.item.k };
  }

  function explain(st, it) {
    var line = it.k + ' → ' + sound(it) + (it.m ? ' (' + it.m + ')' : '');
    return line + (it.n ? '. ' + it.n : '');
  }

  function renderQuiz() {
    var st = STAGES[S.stage], q = S.qs[S.i], p = prompt(q, st);
    var dots = S.qs.map(function (x, i) {
      var c = i < S.results.length ? (S.results[i] ? 'ok' : 'bad') : i === S.i ? 'now' : '';
      return '<i class="' + c + '"></i>';
    }).join('');
    var answered = S.picked != null;
    var choices = q.choices.map(function (c, i) {
      var cls = 'hq-choice' + (q.write ? ' ja' : '');
      if (answered) {
        if (c === q.answer) cls += ' ok';
        else if (c === S.picked) cls += ' bad';
      }
      return '<button class="' + cls + '" data-choice="' + i + '"' + (answered ? ' disabled' : '') + '><span class="key">' + (i + 1) + '</span>' +
        '<span' + (q.write ? ' lang="ja"' : '') + '>' + esc(c) + '</span></button>';
    }).join('');
    var fb = '';
    if (answered) {
      var ok = S.picked === q.answer;
      var hear = canSpeak(q.item.k) ? '<button class="hq-say small" data-action="say-answer" aria-label="정답 듣기">' + SPEAKER + '</button>' : '';
      var strokes = window.KanaStroke && KanaStroke.has(q.item.k) ? '<button class="hq-stroke" data-action="stroke">쓰는 순서</button>' : '';
      fb = '<div class="hq-feedback ' + (ok ? 'ok' : 'bad') + '" id="hq-fb"><p class="verdict">' + (ok ? '정답!' : '아쉬워요.') + hear + '</p>' +
        '<p>' + esc(explain(st, q.item)) + '</p>' + strokes +
        '<button class="btn" id="hq-next" data-action="next">' + (S.i + 1 < S.qs.length ? '다음' : '결과 보기') + '</button></div>';
    }
    var sayBtn = p.say && canSpeak(p.say) ? '<button class="hq-say" data-action="say" aria-label="듣기">' + SPEAKER + '</button>' : '';
    return '<div class="hq-quiz"><div class="hq-top"><button class="hq-back" data-action="home">← 단계 목록</button>' +
      (canSpeak(q.item.k) ? speedControl() : '') + '<span class="hq-where">' + (S.stage + 1) + '단계: ' + esc(st.title) + ' · ' + (S.i + 1) + '/' + S.qs.length + '</span></div>' +
      '<div class="hq-dots" aria-hidden="true">' + dots + '</div>' +
      '<div class="card hq-q"><p class="hq-ask" id="hq-ask" tabindex="-1">' + esc(p.ask) + '</p>' +
      '<p class="hq-big' + (p.latin ? ' latin' : '') + (!p.latin && p.big.length > 2 ? ' long' : '') + '"' + (p.latin ? '' : ' lang="ja"') + '>' +
      esc(p.big) + sayBtn + '</p></div>' +
      '<div class="hq-choices">' + choices + '</div>' + fb +
      '<p class="hq-keys">키보드 1–4로 답하고, Enter로 다음 문제로 넘어가요.</p></div>';
  }

  function renderResult() {
    var st = STAGES[S.stage], score = S.results.filter(Boolean).length, s = starsFor(score);
    var nextOpen = S.stage + 1 < STAGES.length && unlocked(S.stage + 1);
    var msg = s === 3 ? '완벽해요!' : s === 2 ? '잘했어요!' : s === 1 ? '단계 통과!' : '조금만 더 연습해요!';
    var sub = s === 0 ? (PER_STAGE - 3) + '개 이상 맞히면 다음 단계가 열려요.' : PER_STAGE + '문제 중 ' + score + '문제를 맞혔어요.';
    var seen = {};
    var mistakes = S.qs.filter(function (q, i) {
      if (S.results[i] || seen[q.item.k]) return false;
      seen[q.item.k] = true;
      return true;
    }).map(function (q) {
      var it = q.item;
      return '<li><span class="ko-big" lang="ja">' + esc(it.k) + '</span><span>' + esc(sound(it) + (it.m ? ' (' + it.m + ')' : '')) +
        (it.n ? '<small>' + esc(it.n) + '</small>' : '') + '</span></li>';
    }).join('');
    var guide = '/ko/japanese/' + (st.guide[0] ? st.guide[0] + '/' : '');
    return '<div class="hq-result"><div class="card hq-res"><h2 id="hq-res" tabindex="-1">' + msg + '</h2>' + starRow(s) +
      '<p class="hq-score">' + score + ' / ' + PER_STAGE + '</p><p>' + esc(sub) + '</p>' +
      '<div class="hq-actions"><button class="btn ghost" data-stage="' + S.stage + '">다시 하기</button>' +
      (nextOpen ? '<button class="btn" data-stage="' + (S.stage + 1) + '">다음 단계</button>' : '<button class="btn" data-action="home">단계 목록</button>') + '</div>' +
      '<p class="hq-guide">복습하기: <a href="' + guide + '">' + esc(st.guide[1]) + '</a></p></div>' +
      (mistakes ? '<div class="card"><h2>틀린 문제 다시 보기</h2><ul class="hq-review">' + mistakes + '</ul></div>' : '') + '</div>';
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
    if (live) live.textContent = (S.picked === q.answer ? '정답. ' : '오답. ') + explain(STAGES[S.stage], q.item);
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
    else if (a === 'say' || a === 'say-answer') speak(S.qs[S.i].item.k);
    else if (a === 'stroke' && window.KanaStroke) KanaStroke.open(S.qs[S.i].item.k);
    else if (a === 'home') { S = { screen: 'home' }; render('hq-title'); scrollToApp(); }
  });
  document.addEventListener('keydown', function (e) {
    if (S.screen !== 'quiz' || e.altKey || e.ctrlKey || e.metaKey || document.querySelector('dialog[open]')) return;
    if (/^[1-4]$/.test(e.key)) { e.preventDefault(); pick(+e.key - 1); }
    else if (e.key === 'Enter' && S.picked != null && !(e.target.closest && e.target.closest('button'))) { e.preventDefault(); next(); }
  });
  if ('speechSynthesis' in window) {
    checkVoices();
    if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', checkVoices);
  }

  window.jaSpeak = speak;  // the stroke order dialog's listen button

  // Links from the guides open a stage directly: /ko/japanese/kana-quiz/#stage-3 (locked or not, for practice)
  var m = /^#stage-([1-9]|10)$/.exec(location.hash);
  if (m) {
    if (history.replaceState) history.replaceState(null, '', location.pathname);
    start(+m[1] - 1);
  } else {
    render();
  }

  // test hook
  window.__kana = { stages: STAGES, makeQuestions: makeQuestions, state: function () { return S; }, pick: pick, next: next, start: start };
})();
