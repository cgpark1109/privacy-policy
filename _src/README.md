# Site source

The pages at the repository root (index.html, ko/, games/, news/, about/, support/, 404.html,
sitemap.xml, robots.txt) are generated. Edit `content.py` (text in English and Korean, games, news,
FAQ) or `../assets/site.css`, then from the repository root run:

    python _src/build.py

Adding a game: add an entry to `GAMES` in content.py and its Play screenshot URLs to
`screenshots.json`. News entries with `"draft": True` stay off the site. Game pages get a
"scan to install" QR code (drawn by `qr.py`, shown to desktop visitors only) and structured data.

Privacy policies: privacy.html (English) and ko/privacy/index.html (Korean). The policy text between
`<!-- policy:start -->` and `<!-- policy:end -->` is edited by hand (the build keeps it as is); the build
regenerates the site header, footer and game list around it. Keep the two languages in step.
The app KorPass opens its part of the policy by the ids korpass-en, korpass-ar, korpass-vi: keep them. How to delete a
KorPass account (/korpass/delete-account/, linked from Google Play) is `_src/korpass/delete-account.html`.
Terms of Service (terms/, ko/terms/) and the About page are generated from TERMS and ABOUT in content.py.

Hangul guides (/learn/, English only): one file per article in `_src/learn/<slug>.html`. Each starts with an
HTML comment holding JSON metadata (title, description, date, optional updated, order) followed by the article
HTML. Write `{{say:한글}}` to add a listen button that reads the Korean with the browser's voice. The guide list,
reading time, previous/next links, sitemap entries and Article structured data are generated.
Game page guides (how to play, tips, FAQ) live in GUIDES in content.py.

World history reading (/ko/history/, Korean only): one file per article in `_src/history/<slug>.html`, in the same
format as the Hangul guides. It appears in the Korean menu and on the Korean home page. Set each article's
"order" to the year it is about, so the series lists in date order.

Japanese basics (/ko/japanese/, Korean only, for Korean speakers): one file per article in `_src/japanese/<slug>.html`, in
the same format as the Hangul guides; "order" sets the list order and "topic" the group on the list page ("kana" or
"talk", named in UI["ko"]["japanese_topics"]). Furigana is plain `<ruby>` HTML. Write `{{ja:かな}}` for a listen
button: it plays `_src/japanese/audio/<key>.mp3` when that recording exists (copied to /ko/japanese/audio/ by the
build), and otherwise reads the Japanese with the browser's Japanese voice (hidden where the browser has none).
Recordings are made with Google Cloud Text-to-Speech by `python _src/japanese/make_audio.py` (it only makes the
missing ones, also for every kana and word in Kana Quiz); commit the mp3 files, then rebuild. It appears in the Korean menu ("일본어")
and as a card on the Korean home page. Articles with a future "date" are published by the scheduled build.

Kana Quiz (/ko/japanese/kana-quiz/, Korean only; /ko/play/kana-quiz/ redirects there): script `_src/kana_quiz/app.js`, styles = the Hangul Quiz `quiz.css` plus
`_src/kana_quiz/kana.css`, all copied to `ko/japanese/kana-quiz/` by `build_kana_quiz()`. Its stage list must match `KQ_STAGES`
in build.py, and `KQ_GUIDE_STAGES` links each guide to its stages. `"ko_only": True` in WEB_GAMES keeps it off the
English pages. After changing the look, run `node _src/kana_quiz/make_images.js` to redraw og-image.png and
apple-touch-icon.png.

Travel Japanese Quiz (/ko/japanese/travel-quiz/, Korean only; /ko/play/travel-japanese-quiz/ redirects there): phrases in `_src/travel_quiz/data.js` (one list per
situation; within a stage every meaning and situation must differ), engine `_src/travel_quiz/app.js` (same structure as
Kana Quiz), styles quiz.css + kana.css + `_src/travel_quiz/travel.css`, built by `build_travel_quiz()`. `TQ_GUIDE_STAGES`
in build.py links each guide to its stages; stage names are read from data.js. Images: `node _src/travel_quiz/make_images.js`.

Stroke order (가나 쓰는 순서): `_src/japanese/stroke.js` (dialog with the stroke animation and a tracing pad) and
`_src/japanese/stroke-data.js` (every kana's strokes, from KanjiVG, CC BY-SA 3.0 — keep the credit in the dialog and on
Kana Quiz). Both are copied to /ko/japanese/ and loaded on guides with `class="kana"` text (each such kana opens the
dialog) and on Kana Quiz ("쓰는 순서" after an answer). Rebuild the data with `python _src/japanese/make_strokes.py`.
Listening speed: 느리게/보통/빠르게 is stored as `kys_say_speed` in localStorage; SAY_SCRIPT (listen buttons) and both
quizzes read it, SPEED_SCRIPT draws the buttons into `.say-speed` on the Japanese guides.

sitemap.xml lastmod: each build hashes every page in the sitemap (ignoring the stylesheet version and the footer's
site-wide date) and compares it with `_src/lastmod.json`. Pages whose content changed get today's date; the rest keep
their recorded date. Commit `_src/lastmod.json` together with the rebuilt site.
The footer's "Last updated" date is the newest of these dates (stamp_updated() in build.py); nothing to edit by hand.

Browser games: `play/<slug>/` (except the generated list page `play/index.html`) are copies of the
web repos korean_word_quiz_web, korean_challenge_web and world_history_quiz_web, with their
github.io URLs rewritten to this domain. Don't edit them here: change the web repo, push it, then run

    python _src/sync_webapps.py
    python _src/build.py

`webapps.json` records which commit of each web repo is copied. The github.io versions stay online
(the Learn Korean app reads korean_challenge_web/notice.json there), so when that notice changes,
re-sync so the copy on this site shows the same notice.

Not generated, edit by hand: privacy-policy/ (an older copy of the policy kept for old app listings,
marked noindex), app-ads.txt, ads.txt, CNAME.
AdSense: every page carries the google-adsense-account tag (STUDIO["adsense"] in content.py; sync_webapps.py
adds it to the web games). ads.txt and app-ads.txt hold the same publisher line.
GitHub Pages (Jekyll) does not publish folders starting with "_", so this folder stays private.

## History Timeline (browser game)

`/play/history-timeline/` is built by `python _src/build.py` (through `_src/timeline_build.py`): one event per
article in `_src/history/`, listed in `_src/timeline.py` (year range, display year and card label in Korean and
English, and whether it belongs to the Korean history deck). The game script and styles are `_src/timeline/app.js`
and `_src/timeline/extra.css` (appended to the shared web game stylesheet). After changing the look, run
`node _src/timeline/make_images.js` to redraw `og-image.png` and `apple-touch-icon.png`. When you add history
articles, add their events to `_src/timeline.py` and update the event counts ("83") in `_src/content.py`.

## Articles with sources

An article (`_src/history/`, `_src/japanese/`, `_src/learn/`) can carry a `"sources"` list in its metadata:
`{"title", "by", "url", "for"}` (page title, publisher, link, what it was used for). The build then adds the source list, an
"about this article" box and the writer's name (`STUDIO["author"]`), and names the writer in the structured data. Set
`"updated"` to the day the text changed. Figures go in `<figure>`; `<ul class="bars">` draws a simple bar list. Only list
pages that were actually used to check the text.
