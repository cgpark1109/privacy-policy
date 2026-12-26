# Builds the studio site (English at /, Korean at /ko/) from content.py.
# Run from the repository root: python _src/build.py
# Jekyll on GitHub Pages skips folders starting with "_", so _src stays private.
import hashlib
import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(__file__))
import timeline_build  # noqa: E402
from content import ABOUT, FAQ, GAMES, GUIDES, NEWS, PLAY_DETAILS, PLAY_REFERENCE, STUDIO, TERMS, TERMS_DATE, UI, WEB_GAMES  # noqa: E402
from qr import qr_svg  # noqa: E402

# Scheduled publishing: a guide, article or news item dated after today is left out of the build until that
# day comes. The scheduled GitHub Actions workflow rebuilds the site every day just after midnight Korean time.
TODAY = os.environ.get("BUILD_DATE") or date.today().isoformat()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_VERSION = hashlib.sha1(open(os.path.join(ROOT, "assets", "site.css"), "rb").read()).hexdigest()[:10]
SHOTS = json.load(open(os.path.join(os.path.dirname(__file__), "screenshots.json"), encoding="utf-8"))
LANGS = ["en", "ko"]
PREFIX = {"en": "", "ko": "/ko"}
e = html.escape

ICON_YT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2zm0 4.7a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zm0 8.4a3.3 3.3 0 1 1 0-6.6 3.3 3.3 0 0 1 0 6.6zm5.3-9.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/></svg>'
ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.6 1.8 14 12 3.6 22.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1zm11.5 11.3 2.6 2.6-12 6.9 9.4-9.5zm3.6-3.6 3 1.7c.8.5.8 1.6 0 2.1l-3 1.7-2.8-2.9 2.8-2.6zM5.7 1.4l12 6.9-2.6 2.6-9.4-9.5z"/></svg>'
ICON_WEB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 6h-2.9a15.7 15.7 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8zM12 4c.8 1.2 1.5 2.5 1.9 4h-3.8c.4-1.5 1.1-2.8 1.9-4zM4.3 14a8.2 8.2 0 0 1 0-4h3.4a16.5 16.5 0 0 0 0 4H4.3zm.8 2h2.9c.3 1.3.8 2.5 1.4 3.6A8 8 0 0 1 5.1 16zM8 8H5.1a8 8 0 0 1 4.3-3.6C8.8 5.5 8.3 6.7 8 8zm4 12c-.8-1.2-1.5-2.5-1.9-4h3.8c-.4 1.5-1.1 2.8-1.9 4zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 0 4zm.3 5.6c.6-1.1 1.1-2.3 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6zm1.7-5.6a16.5 16.5 0 0 0 0-4h3.4a8.2 8.2 0 0 1 0 4h-3.4z"/></svg>'
ICON_CALC = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 2h10a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V5a3 3 0 0 1 3-3zm0 2a1 1 0 0 0-1 1v3h12V5a1 1 0 0 0-1-1H7zm-1 6v9a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1v-9H6z'
             'm2 2h2v2H8v-2zm3 0h2v2h-2v-2zm3 0h2v2h-2v-2zm-6 3h2v2H8v-2zm3 0h2v2h-2v-2zm3 0h2v2h-2v-2z"/></svg>')
ICON_MENU ='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'


def url(lang, path=""):
    return f"{PREFIX[lang]}/{path}" if path else f"{PREFIX[lang]}/"


def play_url(game, medium=None, content=None):
    """Google Play link. With a medium, it carries UTM tags in the install referrer, so Play Console
    (Store listing acquisition > tracked channels) shows installs that came from this site."""
    link = f"https://play.google.com/store/apps/details?id={game['package']}"
    if medium:
        utm = f"utm_source=kysystemstudio&utm_medium={medium}&utm_campaign=game_page"
        if content:
            utm += f"&utm_content={content}"
        link += "&referrer=" + quote(utm, safe="")
    return link


def go_url(game):
    """Short link on this site for the QR code; it forwards to Google Play (see build_go)."""
    return f"{STUDIO['domain']}/go/{game['slug']}/"


def ld_json(data):
    """A JSON-LD <script> block (structured data for search engines)."""
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{text}</script>'


ICON_SPEAK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4z'
              'M14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>')
# Plays {{say:...}} words with the browser's Korean voice ({{ja:...}}: Japanese voice); buttons are hidden where speech
# isn't available, and Japanese ones where the browser has no Japanese voice.
# Listening speed ("kys_say_speed" in localStorage: slow, normal or fast), shared by the listen buttons and both Japanese
# quizzes: [speech synthesis rate, playback rate of recordings]. SPEED_SCRIPT draws the 느리게/보통/빠르게 buttons into
# every .say-speed element.
SAY_SCRIPT = """<script>(function(){var d=document.documentElement;
if(!('speechSynthesis' in window)){d.classList.add('no-tts');}else{
function v(){var l=speechSynthesis.getVoices();if(l.length)d.classList.toggle('no-ja-tts',!l.some(function(x){return /^ja/i.test(x.lang);}));}
v();if(speechSynthesis.addEventListener)speechSynthesis.addEventListener('voiceschanged',v);}
function sp(){var k='normal';try{k=localStorage.getItem('kys_say_speed')||k;}catch(e){}return {slow:[0.6,0.75],normal:[0.8,1],fast:[1,1.2]}[k]||[0.8,1];}
document.addEventListener('click',function(ev){var b=ev.target.closest('.say');if(!b)return;
var f=b.getAttribute('data-audio');if(f){if(window.__sayAudio)window.__sayAudio.pause();window.__sayAudio=new Audio(f);window.__sayAudio.playbackRate=sp()[1];window.__sayAudio.play();return;}
if(!('speechSynthesis' in window))return;
var u=new SpeechSynthesisUtterance(b.getAttribute('data-say'));u.lang=b.getAttribute('data-lang')||'ko-KR';u.rate=sp()[0];
speechSynthesis.cancel();speechSynthesis.speak(u);});})();</script>"""
SPEED_SCRIPT = """<script>(function(){var K='kys_say_speed',L=[['slow','느리게'],['normal','보통'],['fast','빠르게']];
function get(){try{return localStorage.getItem(K)||'normal';}catch(e){return 'normal';}}
function draw(){var c=get();document.querySelectorAll('.say-speed').forEach(function(box){box.innerHTML='<span>듣기 속도</span>'+L.map(function(x){
return '<button type="button" data-speed="'+x[0]+'" aria-pressed="'+(x[0]===c)+'">'+x[1]+'</button>';}).join('');});}
document.addEventListener('click',function(e){var b=e.target.closest('.say-speed [data-speed]');if(!b)return;
try{localStorage.setItem(K,b.getAttribute('data-speed'));}catch(err){}draw();});
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',draw);else draw();})();</script>"""
# Japanese text on the Japanese guides and Kana Quiz uses Noto Sans JP (Japanese glyph shapes for kanji).
JA_FONT = ('<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700&display=swap" rel="stylesheet">')


# Eras of the World History Quiz, used to group the history reading list: (anchor, name, range, last year).
ERAS = [("ancient", "고대", "476년까지", 476), ("medieval", "중세", "476~1453년", 1453),
        ("early-modern", "근대", "1453~1800년", 1800), ("modern-1", "현대 1", "1800~1945년", 1945),
        ("modern-2", "현대 2", "1945년 이후", float("inf"))]
LEARN_TOPICS = ["hangul", "grammar", "situations", "words"]
NEWS_PER_PAGE = 20


def era_of(a):
    """The quiz era of a history article, from its order (the year it is about)."""
    return next(era for era in ERAS if a["order"] <= era[3])


def breadcrumbs(lang, trail):
    """A visible breadcrumb trail plus its BreadcrumbList JSON-LD. trail: [(label, path or None for the current page)]."""
    t = UI[lang]
    links = [f'<a href="{url(lang)}">{e(t["home"])}</a>'] + [f'<a href="{p}">{e(label)}</a>' for label, p in trail if p]
    nav = (f'<nav class="crumbs" aria-label="{e(t["breadcrumb"])}">'
           + '<span aria-hidden="true">›</span>'.join(links) + "</nav>")
    items = [(t["home"], url(lang))] + [(label, p) for label, p in trail]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": label,
                               **({"item": STUDIO["domain"] + p} if p else {})}
                              for i, (label, p) in enumerate(items)]}
    return nav, ld_json(ld)


def related(items, a, n=3):
    """Up to n other articles from items, nearest to a in reading order."""
    others = [x for x in items if x is not a]
    return sorted(others, key=lambda x: (abs(x["order"] - a["order"]), x["order"]))[:n]


def related_section(title, cards):
    return f"""<section class="section container">
  <div class="section-head"><h2>{e(title)}</h2></div>
  <div class="guide-list">
{cards}
  </div>
</section>"""


def list_search(placeholder, empty):
    """A search box that filters the article cards on a list page (hidden until the script runs)."""
    return f"""<div class="list-search" id="list-search-box" hidden><input type="search" id="list-search" placeholder="{e(placeholder)}" aria-label="{e(placeholder)}" autocomplete="off"></div>
<p class="list-empty" id="list-empty" hidden>{e(empty)}</p>
<script>(function(){{var b=document.getElementById('list-search-box'),q=document.getElementById('list-search'),m=document.getElementById('list-empty');
b.hidden=false;
q.addEventListener('input',function(){{var cards=[].slice.call(document.querySelectorAll('[data-group] .guide-card')),groups=[].slice.call(document.querySelectorAll('[data-group]'));
var v=q.value.trim().toLowerCase(),any=false;cards.forEach(function(c){{var hit=!v||c.textContent.toLowerCase().indexOf(v)>-1;c.hidden=!hit;if(hit)any=true;}});
groups.forEach(function(g){{g.hidden=!g.querySelector('.guide-card:not([hidden])');}});m.hidden=any;}});}})();</script>"""


def build_feed(path, title, description, link, items, lang):
    """RSS 2.0 feed of articles, newest first. items: [(title, absolute url, description, yyyy-mm-dd)]."""
    kst = timezone(timedelta(hours=9))
    stamp = lambda d: format_datetime(datetime.strptime(d, "%Y-%m-%d").replace(hour=9, tzinfo=kst))
    entries = "".join(f"""
  <item><title>{e(t)}</title><link>{u}</link><guid isPermaLink="true">{u}</guid><pubDate>{stamp(d)}</pubDate><description>{e(desc)}</description></item>"""
                      for t, u, desc, d in items)
    last = stamp(max(d for *_, d in items)) if items else stamp(TODAY)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{e(title)}</title>
  <link>{link}</link>
  <description>{e(description)}</description>
  <language>{lang}</language>
  <lastBuildDate>{last}</lastBuildDate>
  <atom:link href="{STUDIO['domain']}{path}" rel="self" type="application/rss+xml"/>{entries}
</channel>
</rss>
"""
    with open(os.path.join(ROOT, path.lstrip("/")), "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)


# Recorded Japanese audio: _src/japanese/audio/<key>.mp3, made by _src/japanese/make_audio.py (Google Cloud
# Text-to-Speech). A {{ja:...}} button plays its file when there is one, and the browser's Japanese voice otherwise.
JA_AUDIO_SRC = os.path.join(os.path.dirname(__file__), "japanese", "audio")
JA_AUDIO_USED = set()


def ja_audio_key(text):
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12]


def ja_audio(text):
    """ data-audio="..." for a Japanese listen button, if its recording exists (and remember it for copying)."""
    key = ja_audio_key(text)
    if not os.path.exists(os.path.join(JA_AUDIO_SRC, key + ".mp3")):
        return ""
    JA_AUDIO_USED.add(key)
    return f' data-audio="/ko/japanese/audio/{key}.mp3"'


def load_articles(section="learn", lang="en"):
    """Hangul guides: _src/learn/<slug>.html, each starting with an HTML comment holding JSON metadata
    (title, description, date, updated, order). {{say:한글}} becomes a listen button."""
    folder = os.path.join(os.path.dirname(__file__), section)
    articles = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".html"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        m = re.match(r"\s*<!--(.*?)-->(.*)", text, re.S)
        if not m:
            sys.exit(f"_src/{section}/{name} has no metadata comment")
        meta = json.loads(m.group(1))
        if meta["date"] > TODAY:
            continue
        listen = "Listen" if lang == "en" else "듣기"
        body = re.sub(r"\{\{say:([^}]+)\}\}",
                      lambda k: f'<button type="button" class="say" data-say="{e(k.group(1))}" aria-label="{listen}: {e(k.group(1))}">{ICON_SPEAK}</button>',
                      m.group(2))
        body = re.sub(r"\{\{ja:([^}]+)\}\}",
                      lambda k: f'<button type="button" class="say" data-say="{e(k.group(1))}" data-lang="ja-JP" lang="ja"{ja_audio(k.group(1))} '
                                f'aria-label="{listen}: {e(k.group(1))}">{ICON_SPEAK}</button>',
                      body)
        text = re.sub(r"<[^>]+>", " ", body)
        # Reading time: about 200 words a minute in English, about 500 characters a minute in Korean.
        size = len(re.sub(r"\s", "", text)) / 500 if lang == "ko" else len(text.split()) / 200
        articles.append({**meta, "slug": name[:-5], "body": body, "minutes": max(1, round(size))})
    return sorted(articles, key=lambda a: a["order"])


ARTICLES = load_articles()          # Hangul guides, English, /learn/
HISTORY = load_articles("history", "ko")  # world history reading, Korean, /ko/history/
JAPANESE = load_articles("japanese", "ko")  # Japanese basics for Korean speakers, /ko/japanese/


def published_news():
    return [n for n in NEWS if not n.get("draft") and n["date"] <= TODAY]


def privacy_url(lang):
    """The English policy stays at /privacy.html (linked from Google Play); the Korean one is /ko/privacy/."""
    return "/privacy.html" if lang == "en" else url(lang, "privacy/")


def web_href(w, lang):
    """Link to a browser-only game: site-page games have a page per language (unless English only), the others one
    page at /play/<slug>/."""
    if w.get("path"):
        return url("ko", w["path"])
    if w.get("ko_only"):
        return url("ko", f"play/{w['slug']}/")
    localized = (w.get("site_page") and not w.get("en_only")) or w.get("ko_page")
    return url(lang, f"play/{w['slug']}/") if localized else f"/play/{w['slug']}/"


def game_by_slug(slug):
    return next(g for g in GAMES if g["slug"] == slug)


STAMPED = []  # pages with the footer's "Last updated" line, filled in by stamp_updated() at the end of the build


def stamp_updated(day):
    """Writes the site's last real change into every footer: the newest lastmod in the sitemap, so a build that
    changes nothing leaves the date (and the pages) alone."""
    for path in STAMPED:
        text = open(path, encoding="utf-8").read()
        text = re.sub(r'(<p class="updated">[^<]*)<time datetime="[^"]*">[^<]*</time>',
                      rf'\g<1><time datetime="{day}">{day}</time>', text)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def page(lang, path, title, description, body, active=None, head_extra="", og_image=None, translated=True,
         show_updated=True):
    """Wraps a page body in the shared head, header and footer and writes it.
    translated=False is for pages that exist in one language only: the language switch goes to the other home.
    show_updated=False leaves out the footer's "Last updated" line (the privacy policies carry their own date)."""
    t = UI[lang]
    other = "ko" if lang == "en" else "en"
    full_title = f"{title} – {STUDIO['name']}" if title else f"{STUDIO['name']} – {t['tagline']}"
    alt = ""
    if translated:
        alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{STUDIO["domain"]}{url(l, path)}">' for l in LANGS)
        alt += f'<link rel="alternate" hreflang="x-default" href="{STUDIO["domain"]}{url("en", path)}">'
    image = og_image or "/assets/logo.png"
    image = image if image.startswith("http") else STUDIO["domain"] + image
    card = "summary_large_image" if "/assets/og-" in image or image.endswith("/og-image.png") else "summary"  # wide images
    feed = (f'<link rel="alternate" type="application/rss+xml" title="{e(t["feed_learn"] if lang == "en" else t["feed_history"])}" '
            f'href="{"/learn/feed.xml" if lang == "en" else url("ko", "history/feed.xml")}">')
    nav_items = [("play", t["nav_play"], url(lang, "play/")), ("games", t["nav_games"], url(lang) + "#games"),
                 ("learn", t["nav_learn"], "/learn/"),
                 *([("history", t["nav_history"], url(lang, "history/"))] if lang == "ko" else []),
                 *([("japanese", t["nav_japanese"], url(lang, "japanese/"))] if lang == "ko" and JAPANESE else []),
                 *([("calc", t["nav_calc"], STUDIO["calc"])] if STUDIO["calc_linked"] else []),
                 ("news", t["nav_news"], url(lang, "news/")),
                 ("about", t["nav_about"], url(lang, "about/")), ("support", t["nav_support"], url(lang, "support/"))]
    calc_footer = (f'      <a href="{STUDIO["calc"]}" hreflang="ko">{e(t["calc_link"])}</a>\n'
                   if STUDIO["calc_linked"] else "")
    nav = "".join(f'<a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{e(label)}</a>'
                  for key, label, href in nav_items)
    updated = (f'    <p class="updated">{e(t["last_updated"])}: '
               f'<time datetime="{TODAY}">{TODAY}</time></p>\n') if show_updated else ""  # real date: stamp_updated()
    nav += f'<a class="lang" href="{url(other, path) if translated else url(other)}" hreflang="{other}" lang="{other}">{UI[other]["lang_name"]}</a>'
    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="google-adsense-account" content="{STUDIO['adsense']}">
<link rel="canonical" href="{STUDIO['domain']}{url(lang, path)}">
{alt}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(STUDIO['name'])}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{STUDIO['domain']}{url(lang, path)}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="{card}">
{feed}
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Noto+Sans+KR:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={CSS_VERSION}">
{head_extra}
</head>
<body>
<header class="site-header">
  <div class="container">
    <a class="brand" href="{url(lang)}"><img src="/assets/logo-256.png" alt="" width="34" height="34">{e(STUDIO['name'])}</a>
    <button class="menu-toggle" aria-label="Menu" aria-expanded="false" onclick="var n=document.getElementById('nav');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))">{ICON_MENU}</button>
    <nav class="nav" id="nav">{nav}</nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="container">
    <nav>
      <a href="{privacy_url(lang)}">{e(t['privacy'])}</a>
      <a href="{url(lang, 'terms/')}">{e(t['terms'])}</a>
      <a href="{url(lang, 'play/')}">{e(t['play_title'])}</a>
{calc_footer}      <a href="{url(lang, 'support/')}">{e(t['support'])}</a>
      <a href="mailto:{STUDIO['email']}">{e(t['contact'])}</a>
      <a href="{"/learn/feed.xml" if lang == "en" else url("ko", "history/feed.xml")}">RSS</a>
      <a href="{STUDIO['youtube']}" target="_blank" rel="noopener">YouTube</a>
      <a href="{STUDIO['instagram']}" target="_blank" rel="noopener">Instagram</a>
    </nav>
    <p>© 2026 {e(STUDIO['name'])}. {e(t['rights'])}</p>
{updated}  </div>
</footer>
</body>
</html>
"""
    out = os.path.join(ROOT, url(lang, path).lstrip("/"), "index.html") if not path.endswith(".html") \
        else os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    if show_updated:
        STAMPED.append(out)
    return url(lang, path)


def game_card(lang, g):
    t, c = UI[lang], g[lang]
    badge = f' <span class="badge">{t["new"]}</span>' if g["new"] else ""
    kind = t["kind_game"] if g["kind"] == "game" else t["kind_learning"]
    return f"""<a class="card game-card" href="{url(lang, f'games/{g["slug"]}/')}">
  <img src="{g['icon']}=s192" alt="" width="76" height="76" loading="lazy">
  <div><div class="title">{e(c['name'])}{badge}</div><div class="desc">{e(c['short'])}</div>
  <div class="tags"><span class="tag">{e(kind)}</span><span class="tag">Android</span></div></div>
</a>"""


def news_item(lang, n, link_game=True):
    t, c = UI[lang], n[lang]
    more = ""
    if n.get("link"):
        more = f'<a class="more" href="{n["link"]["href"]}">{e(n["link"][lang])} →</a>'
    elif link_game and n.get("game"):
        web = next((w for w in WEB_GAMES if w["slug"] == n["game"]), None)
        if web and (n.get("web") or not any(g["slug"] == n["game"] for g in GAMES)):  # browser game: link straight to it
            more = f'<a class="more" href="{web_href(web, lang)}">{e(web[lang]["name"])} →</a>'
        else:
            g = game_by_slug(n["game"])
            more = f'<a class="more" href="{url(lang, f"games/{g["slug"]}/")}">{e(g[lang]["name"])} →</a>'
    return f"""<article class="card news-item"><time datetime="{n['date']}">{n['date']}</time>
  <h3>{e(c['title'])}</h3><p>{e(c['body'])}</p>{more}</article>"""


def build_home(lang):
    t = UI[lang]
    cards = "\n".join(game_card(lang, g) for g in GAMES)
    # game news first: the home page shows the latest updates about games and apps
    news = "\n".join(news_item(lang, n) for n in [n for n in published_news() if n.get("game")][:2])
    # Teaser card under the game list: the 계산만물상 calculators site.
    teasers = []
    if STUDIO["calc_linked"]:
        teasers.append(f"""<div class="card play-teaser">
  <p>{ICON_CALC} {e(t['calc_teaser'])}</p>
  <a class="btn light" href="{STUDIO['calc']}" hreflang="ko">{e(t['calc_teaser_cta'])} →</a>
</div>""")
    teaser_section = f'<section class="section container teasers">\n{chr(10).join(teasers)}\n</section>' if teasers else ""
    # What the site offers, with live counts, then the most recent guides.
    counts = {"games": len(GAMES), "guides": len(ARTICLES), "history": len(HISTORY),
              "web": sum(1 for g in GAMES if g.get("web")) + sum(1 for w in WEB_GAMES if not (w.get("ko_only") and lang == "en"))}
    links = {"games": "#games", "guides": "/learn/", "history": url("ko", "history/"), "web": url(lang, "play/")}
    points = "".join(f'<li><a href="{links[key]}"><strong>{e(label)}</strong></a>: {e(text.format(**counts))}</li>'
                     for key, label, text in t["home_points"])
    intro = f"""<section class="section container"><div class="card prose home-intro">
  <h2>{e(t['home_intro_title'])}</h2><p>{e(t['home_intro'])}</p><ul>{points}</ul>
</div></section>"""
    # Learning content is secondary on the home page: one card each, under the games
    more = [f'''<a class="card guide-card" href="/learn/" hreflang="en"><span class="title">{e(t['nav_learn'])}</span>
    <span class="desc">{e(t['home_more_learn'])}</span></a>''']
    if HISTORY:
        more.append(f'''<a class="card guide-card" href="{url('ko', 'history/')}" hreflang="ko"><span class="title">{e(UI['ko']['history_title'])}</span>
    <span class="desc">{e(t['home_more_history'])}</span></a>''')
    if JAPANESE and lang == "ko":
        more.append(f'''<a class="card guide-card" href="{url('ko', 'japanese/')}"><span class="title">{e(t['japanese_title'])}</span>
    <span class="desc">{e(t['home_more_japanese'])}</span></a>''')
    body = f"""<section class="hero container">
  <img class="logo" src="/assets/logo-256.png" alt="{e(STUDIO['name'])} logo" width="116" height="116">
  <h1>{e(STUDIO['name'])}</h1>
  <p class="tagline">{e(t['tagline'])}</p>
  <p class="lead">{e(t['hero_text'])}</p>
  <div class="hero-cta"><a class="btn" href="{url(lang, 'play/')}">{ICON_WEB} {e(t['hero_play'])}</a>
  <a class="btn light" href="#games">{e(t['hero_apps'])}</a></div>
  <div class="social">
    <a href="{STUDIO['youtube']}" target="_blank" rel="noopener">{ICON_YT} YouTube</a>
    <a href="{STUDIO['instagram']}" target="_blank" rel="noopener">{ICON_IG} Instagram</a>
  </div>
</section>
<section class="section container" id="play">
  <div class="section-head"><h2>{e(t['nav_play'])}</h2><a href="{url(lang, 'play/')}">{e(t['play_all'])} →</a></div>
  <div class="games">
{web_game_cards(lang, details=False)}
  </div>
</section>
<section class="section container" id="games">
  <div class="section-head"><h2>{e(t['games_title'])}</h2><p>{e(t['games_lead'])}</p></div>
  <div class="games">
{cards}
  </div>
</section>
<section class="section container">
  <div class="section-head"><h2>{e(t['news_latest'])}</h2><a href="{url(lang, 'news/')}">{e(t['news_all'])} →</a></div>
  <div class="news-list">
{news}
  </div>
</section>
{intro}
<section class="section container">
  <div class="section-head"><h2>{e(t['home_more_title'])}</h2></div>
  <div class="guide-list">
{chr(10).join(more)}
  </div>
</section>
{teaser_section}"""
    org = {"@context": "https://schema.org", "@type": "Organization", "name": STUDIO["name"],
           "url": STUDIO["domain"] + "/", "logo": f"{STUDIO['domain']}/assets/logo-256.png",
           "email": STUDIO["email"], "sameAs": [STUDIO["youtube"], STUDIO["instagram"]]}
    site = {"@context": "https://schema.org", "@type": "WebSite", "name": STUDIO["name"],
            "url": STUDIO["domain"] + url(lang), "inLanguage": lang}
    naver = f'<meta name="naver-site-verification" content="{STUDIO["naver"]}">'
    page(lang, "", None, t["home_desc"], body, active=None, head_extra=naver + ld_json(org) + ld_json(site))


def build_game(lang, g):
    t, c = UI[lang], {**g[lang], **GUIDES.get(g["slug"], {}).get(lang, {})}
    path = f"games/{g['slug']}/"
    shots = "".join(f'<img src="{s}=h720" alt="" loading="lazy" height="360">' for s in SHOTS.get(g["shots_key"], []))
    paras = "".join(f"<p>{e(p)}</p>" for p in c["body"])
    feats = "".join(f"<li>{e(f)}</li>" for f in c["features"])
    video = ""
    if g.get("youtube"):
        video = f"""<section class="section container">
  <div class="section-head"><h2>{e(t['trailer'])}</h2></div>
  <div class="video{" wide" if g.get("video_wide") else ""}"><iframe src="https://www.youtube-nocookie.com/embed/{g['youtube']}" title="{e(c['name'])}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>
</section>"""
    others = "\n".join(game_card(lang, o) for o in GAMES if o is not g)
    web_game = next((w for w in WEB_GAMES if w.get("app") == g["slug"]), None)  # a browser version of this app
    web_link = g.get("web") or (web_href(web_game, lang) if web_game else None)
    web_btn = (f' <a class="btn light" href="{web_link}">{ICON_WEB} {e(t["play_now_web"])}</a>'
               if web_link else "")
    guide = ""
    if c.get("howto") or c.get("tips"):
        steps = "".join(f"<li>{e(s)}</li>" for s in c.get("howto", []))
        tips = "".join(f"<li>{e(s)}</li>" for s in c.get("tips", []))
        guide = f"""<section class="section container">
  <div class="two-col">
    <div class="card prose guide"><h2>{e(t['how_to_play'])}</h2><ol class="steps">{steps}</ol></div>
    <div class="card prose guide"><h2>{e(t['tips'])}</h2><ul class="tips">{tips}</ul></div>
  </div>
</section>"""
    faq_ld = ""
    if c.get("faq"):
        faq_ld = ld_json({"@context": "https://schema.org", "@type": "FAQPage",
                          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                         for q, a in c["faq"]]})
        faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in c["faq"])
        guide += f"""
<section class="section container"><div class="card faq"><h2>{e(t['faq_title'])}</h2>{faq}</div></section>"""
    body = f"""<section class="container">
  <div class="game-hero">
    <img src="{g['icon']}=s256" alt="{e(c['name'])} icon" width="120" height="120">
    <div><h1>{e(c['name'])}</h1><p>{e(c['short'])}</p>
    <div class="hero-actions"><a class="btn" href="{e(play_url(g, "website", lang))}" target="_blank" rel="noopener">{ICON_PLAY} {e(t['get_play'])}</a>{web_btn}</div></div>
    <div class="qr">{qr_svg(go_url(g), e(t['qr_label']))}<span>{e(t['scan_qr'])}</span></div>
  </div>
</section>
<section class="section container">
  <div class="section-head"><h2>{e(t['screenshots'])}</h2></div>
  <div class="shots">{shots}</div>
</section>
{video}
<section class="section container">
  <div class="two-col">
    <div class="card prose"><h2>{e(t['about_game'])}</h2>{paras}</div>
    <div class="card"><h2>{e(t['features'])}</h2><ul class="features">{feats}</ul>
      <h2 style="margin-top:20px">{e(t['game_links'])}</h2>
      <ul class="link-list"><li><a href="{privacy_url(lang)}">{e(t['privacy'])}</a></li><li><a href="{url(lang, 'support/')}">{e(t['support'])}</a></li></ul>
    </div>
  </div>
</section>
{guide}
<section class="section container">
  <div class="section-head"><h2>{e(t['more_games'])}</h2></div>
  <div class="games">
{others}
  </div>
</section>"""
    app = {"@context": "https://schema.org", "@type": "MobileApplication", "name": c["name"],
           "description": c["short"], "url": STUDIO["domain"] + url(lang, path), "inLanguage": lang,
           "operatingSystem": "Android",
           "applicationCategory": "GameApplication" if g["kind"] == "game" else "EducationalApplication",
           "image": f"{g['icon']}=s512", "screenshot": [f"{s}=h720" for s in SHOTS.get(g["shots_key"], [])],
           "installUrl": play_url(g), "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
    # Title: the Korean page gets "앱 소개" so it differs from the English one; description: the short line plus
    # the start of the description, about 150 characters
    title = c["name"] if lang == "en" else f"{c['name']} – {t['app_page']}"
    desc = c["short"]
    for sentence in re.split(r"(?<=[.!?다요])\s+", " ".join(c["body"])):
        if len(desc) + len(sentence) + 1 > 160:
            break
        desc += " " + sentence
    page(lang, path, title, desc, body, active="games", head_extra=ld_json(app) + faq_ld,
         og_image=f"{g['icon']}=s512")


def web_game_cards(lang, exclude=None, details=True):
    """Cards for the browser games (the /play/ page, the home page and "more games" under each game)."""
    t = UI[lang]

    def detail(g):
        if not details:
            return ""
        d = PLAY_DETAILS.get(g["slug"], {}).get(lang)
        return f'<p class="detail">{e(d)}</p>' if d else ""

    cards = ""
    for g in (g for g in GAMES if g.get("web")):  # app games with a browser version (none at the moment)
        c = g[lang]
        cards += f"""<div class="card play-card">
  <img src="{g['icon']}=s192" alt="" width="76" height="76" loading="lazy">
  <div><a class="title" href="{url(lang, f'games/{g["slug"]}/')}">{e(c['name'])}</a><div class="desc">{e(c['short'])}</div>{detail(g)}
  <div class="play-actions"><a class="btn" href="{e(g['web'])}">{ICON_WEB} {e(t['play_now'])}</a>
  <a class="text-link" href="{e(play_url(g, "website", lang))}" target="_blank" rel="noopener">{ICON_PLAY} {e(t['play_get_app'])}</a></div></div>
</div>
"""
    for g in (w for w in WEB_GAMES if w["slug"] != exclude and not (w.get("ko_only") and lang == "en")):
        c = g[lang]
        cards += f"""<div class="card play-card">
  <img src="{g['icon']}" alt="" width="76" height="76" loading="lazy">
  <div><a class="title" href="{web_href(g, lang)}">{e(c['name'])}</a><div class="desc">{e(c['short'])}</div>{detail(g)}
  <div class="play-actions"><a class="btn" href="{web_href(g, lang)}">{ICON_WEB} {e(t['play_now'])}</a></div></div>
</div>
"""
    return cards


def build_play(lang):
    """The browser games."""
    t = UI[lang]
    cards = web_game_cards(lang)
    intro = "".join(f"<p>{e(p)}</p>" for p in t["play_intro"])
    refs = "".join(f'<li><a href="{r.get("href_" + lang, r["href"])}">{e(r[lang])}</a></li>' for r in PLAY_REFERENCE)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["play_faq"])
    body = f"""<section class="container"><h1 class="page-title">{e(t['play_title'])}</h1><p class="page-lead">{e(t['play_lead'])}</p></section>
<section class="section container"><div class="card prose">{intro}</div></section>
<section class="section container"><div class="games">
{cards}</div>
<p class="play-note">{e(t['play_note'])}</p></section>
<section class="section container"><div class="card prose guide"><h2>{e(t['play_reference'])}</h2><p>{e(t['play_reference_lead'])}</p><ul>{refs}</ul></div></section>
<section class="section container"><div class="card faq"><h2>{e(t['faq_title'])}</h2>{faq}</div></section>"""
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                             for q, a in t["play_faq"]]}
    page(lang, "play/", t["play_title"], t["play_desc"], body, active="play",
         head_extra=ld_json(faq_ld) + breadcrumbs(lang, [(t["play_title"], None)])[1])


def build_news(lang):
    """/news/ shows the latest items in full; everything older is listed compactly on /news/archive/."""
    t = UI[lang]
    news = published_news()
    latest, older = news[:NEWS_PER_PAGE], news[NEWS_PER_PAGE:]
    items = "\n".join(news_item(lang, n) for n in latest)
    more = (f'<p class="more-link"><a class="btn light" href="{url(lang, "news/archive/")}">{e(t["news_earlier"])} →</a></p>'
            if older else "")
    body = f"""<section class="container"><h1 class="page-title">{e(t['news_title'])}</h1></section>
<section class="section container"><div class="news-list">
{items}
</div>{more}</section>"""
    page(lang, "news/", t["news_title"], t["news_desc"], body, active="news")
    if not older:
        return []
    rows = []
    for n in older:
        title = e(n[lang]["title"])
        if n.get("link"):
            title = f'<a href="{n["link"]["href"]}">{title}</a>'
        elif n.get("game"):
            web = next((w for w in WEB_GAMES if w["slug"] == n["game"]), None)
            if web and not n.get("web") and any(g["slug"] == n["game"] for g in GAMES):
                web = None  # news about the app links to the app page
            href = web_href(web, lang) if web else url(lang, f"games/{n['game']}/")
            title = f'<a href="{href}">{title}</a>'
        rows.append(f'<li><time datetime="{n["date"]}">{n["date"]}</time> {title}</li>')
    nav, ld = breadcrumbs(lang, [(t["news_title"], url(lang, "news/")), (t["news_archive_title"], None)])
    body = f"""<section class="container article-head">
  {nav}
  <h1 class="page-title">{e(t['news_archive_title'])}</h1>
  <p class="page-lead">{e(t['news_archive_lead'])}</p>
</section>
<section class="section container"><div class="card prose"><ul class="archive">
{chr(10).join(rows)}
</ul></div></section>"""
    page(lang, "news/archive/", t["news_archive_title"], t["news_archive_desc"], body, active="news", head_extra=ld)
    return [url(lang, "news/archive/")]


def build_about(lang):
    t = UI[lang]
    sections = "".join((f"<h2>{e(h)}</h2>" if h else "") + "".join(f"<p>{e(p)}</p>" for p in paras)
                       for h, paras in ABOUT[lang])
    body = f"""<section class="container"><h1 class="page-title">{e(t['about_title'])}</h1></section>
<section class="section container"><div class="card prose about">{sections}
  <div class="actions">
    <a class="btn" href="mailto:{STUDIO['email']}">{e(t['contact'])}</a>
    <a class="btn" href="{STUDIO['youtube']}" target="_blank" rel="noopener">{ICON_YT} YouTube</a>
    <a class="btn" href="{STUDIO['instagram']}" target="_blank" rel="noopener">{ICON_IG} Instagram</a>
  </div>
</div></section>"""
    page(lang, "about/", t["about_title"], ABOUT[lang][0][1][0], body, active="about")


def build_terms(lang):
    t = UI[lang]
    sections = "\n".join(f"<section><h2>{e(h)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in paras) + "</section>"
                         for h, paras in TERMS[lang])
    body = f"""<section class="container"><h1 class="page-title">{e(t['terms'])}</h1></section>
<section class="section container"><div class="card policy">
<p class="updated">{e(t['terms_date'])}: {e(TERMS_DATE[lang])}</p>
{sections}
</div></section>"""
    page(lang, "terms/", t["terms"], t["terms_desc"], body, show_updated=False)


def build_support(lang):
    t = UI[lang]
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ[lang])
    body = f"""<section class="container"><h1 class="page-title">{e(t['nav_support'])}</h1></section>
<section class="section container"><div class="card faq"><h2>{e(t['faq_title'])}</h2>{faq}</div></section>
<section class="section container" id="contact"><div class="card prose"><h2>{e(t['contact_title'])}</h2>
  <p>{e(t['contact_text'])}</p>
  <p><a class="btn" href="mailto:{STUDIO['email']}">{e(STUDIO['email'])}</a></p>
  <p>{e(t['contact_tip'])}</p>
</div></section>"""
    page(lang, "support/", t["nav_support"], t["contact_text"], body, active="support")


def article_card(a, lang="en", base="/learn/", article_lang="en"):
    """An article card. On Korean pages an English guide shows its one-line Korean summary ("ko" in its metadata)."""
    desc = a.get("ko", a["description"]) if lang == "ko" and article_lang == "en" else a["description"]
    hreflang = f' hreflang="{article_lang}"' if lang != article_lang else ""
    read_time = UI[lang]["read_time"] if article_lang != lang else UI[lang]["read_time_same"]
    return f"""<a class="card guide-card" href="{base}{a['slug']}/"{hreflang}>
  <span class="title" lang="{article_lang}">{e(a['title'])}</span><span class="desc">{e(desc)}</span>
  <span class="meta">{e(read_time.format(n=a['minutes']))}</span></a>"""


# Guides that teach what a Hangul Quiz stage tests: guide slug -> stage numbers (1-based, see HQ_STAGES)
QUIZ_STAGES = {"korean-vowels": [1, 4], "korean-consonants": [2], "plain-aspirated-tense": [3],
               "how-hangul-works": [5], "batchim": [6], "two-week-plan": [7], "korean-numbers": [9],
               "days-and-dates": [10], "korean-family-terms": [11], "korean-greetings": [12]}


def quiz_cta(slug):
    """'Test yourself' card under a Hangul guide, linking straight to the matching Hangul Quiz stage(s)."""
    stages = QUIZ_STAGES.get(slug)
    if not stages:
        return ""
    t = UI["en"]
    buttons = "".join(f'<a class="btn" href="/play/hangul-quiz/#stage-{n}">{e(t["quiz_cta_stage"].format(n=n, name=HQ_STAGES[n - 1][0]))} →</a>'
                      for n in stages)
    return (f'<section class="section container"><div class="card prose guide quiz-cta"><h2>{e(t["quiz_cta_title"])}</h2>'
            f'<p>{e(t["quiz_cta_text"])}</p><div class="hero-actions" style="margin-top:14px">{buttons}</div></div></section>\n')


def learn_apps():
    """'Practice with our apps' links under the guides: the Hangul Quiz browser game and the two Korean learning apps."""
    t = UI["en"]
    hq = next((w for w in WEB_GAMES if w["slug"] == "hangul-quiz"), None)
    items = [f'<li><a href="/play/hangul-quiz/"><strong>{e(hq["en"]["name"])}</strong></a>: {e(t["learn_quiz_text"])}</li>'] if hq else []
    for slug in ("learn-korean-hangul", "korean-word-quiz"):
        g = game_by_slug(slug)
        web = f' · <a href="{g["web"]}">{e(t["play_now_web"])}</a>' if g.get("web") else ""
        items.append(f'<li><a href="{url("en", f"games/{slug}/")}"><strong>{e(g["en"]["name"])}</strong></a>: '
                     f'{e(g["en"]["short"])}{web}</li>')
    return f"""<div class="card prose guide"><h2>{e(t['learn_practice'])}</h2><ul>{''.join(items)}</ul></div>"""


def article_byline(a, lang):
    """Last part of the line under an article title: the writer for articles with sources, otherwise the studio."""
    if not a.get("sources"):
        return e(STUDIO["name"])
    return f'<a href="{url(lang, "about/")}" rel="author">{e(UI[lang]["written_by"].format(name=STUDIO["author"]))}</a>'


def article_author(a, lang):
    """Structured data for the writer (see article_byline)."""
    if not a.get("sources"):
        return {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}
    return {"@type": "Person", "name": STUDIO["author"], "url": STUDIO["domain"] + url(lang, "about/")}


def article_dates(a, lang):
    dates = f'<time datetime="{a["date"]}">{a["date"]}</time>'
    if a.get("updated") and a["updated"] != a["date"]:
        label = UI["en"]["last_updated"] if lang == "en" else UI["ko"]["article_updated"]
        dates += f' · {e(label)} <time datetime="{a["updated"]}">{a["updated"]}</time>'
    return dates


def article_sources(a, lang):
    """References and "about this article" at the end of an article, from the "sources" list in its metadata:
    {"title", "by" (publisher), "url", "for" (what it was used for)}."""
    if not a.get("sources"):
        return ""
    t = UI[lang]
    items = "".join(f'<li><a href="{e(s["url"])}" rel="noopener noreferrer" target="_blank">{e(s["title"])}</a> '
                    f'<span class="by">{e(s["by"])}</span><small>{e(s["for"])}</small></li>' for s in a["sources"])
    mail = f'<a href="mailto:{STUDIO["email"]}">{STUDIO["email"]}</a>'
    return (f'<section class="sources"><h2>{e(t["sources_title"])}</h2><ol>{items}</ol></section>'
            f'<aside class="about-article"><strong>{e(t["about_article_title"])}</strong>'
            f'<p>{e(t["about_article"].format(name=STUDIO["author"]))}</p>'
            f'<p>{e(t["about_article_fix"])} {mail}</p></aside>')


def build_learn():
    t = UI["en"]
    for a in ARTICLES:
        if a.get("topic") not in LEARN_TOPICS:
            sys.exit(f"_src/learn/{a['slug']}.html needs a \"topic\": one of {', '.join(LEARN_TOPICS)}")
    groups = [(k, [a for a in ARTICLES if a["topic"] == k]) for k in LEARN_TOPICS]
    groups = [(k, items) for k, items in groups if items]
    jump = "".join(f'<a href="#topic-{k}">{e(t["learn_topic_names"][k])} <span>{len(items)}</span></a>'
                   for k, items in groups)
    sections = "".join(f"""
<section class="section container" id="topic-{k}" data-group>
  <div class="section-head"><h2>{e(t['learn_topic_names'][k])}</h2><p>{e(t['guide_count'].format(n=len(items)))}</p></div>
  <p class="group-lead">{e(t['learn_topic_leads'][k])}</p>
  <div class="guide-list">
{chr(10).join(article_card(a) for a in items)}
  </div>
</section>""" for k, items in groups)
    paras = "".join(f"<p>{e(p)}</p>" for p in t["learn_intro"])
    body = f"""<section class="container"><h1 class="page-title">{e(t['learn_title'])}</h1>
<p class="page-lead">{e(t['learn_lead'])}</p></section>
<section class="section container"><div class="card prose">{paras}</div></section>
<section class="section container"><nav class="jump" aria-label="{e(t['learn_topics'])}">{jump}</nav>
{list_search(t['search_learn'], t['search_empty'])}</section>{sections}
<section class="section container">{learn_apps()}</section>"""
    page("en", "learn/", t["learn_title"], t["learn_lead"], body, active="learn", translated=False,
         og_image="/assets/og-learn.png")
    newest = sorted(ARTICLES, key=lambda a: (a["date"], a["order"]), reverse=True)
    build_feed("/learn/feed.xml", f"{t['learn_title']} – {STUDIO['name']}", t["learn_lead"], f"{STUDIO['domain']}/learn/",
               [(a["title"], f"{STUDIO['domain']}/learn/{a['slug']}/", a["description"], a["date"]) for a in newest], "en")
    for i, a in enumerate(ARTICLES):
        prev = ARTICLES[i - 1] if i > 0 else None
        nxt = ARTICLES[i + 1] if i + 1 < len(ARTICLES) else None
        pager = ""
        if prev:
            pager += f'<a class="prev" href="/learn/{prev["slug"]}/"><span>← {e(t["learn_prev"])}</span>{e(prev["title"])}</a>'
        if nxt:
            pager += f'<a class="next" href="/learn/{nxt["slug"]}/"><span>{e(t["learn_next"])} →</span>{e(nxt["title"])}</a>'
        nav, crumbs_ld = breadcrumbs("en", [(t["learn_title"], "/learn/"),
                                             (t["learn_topic_names"][a["topic"]], f"/learn/#topic-{a['topic']}"),
                                             (a["title"], None)])
        body = f"""<section class="container article-head">
  {nav}
  <h1 class="page-title">{e(a['title'])}</h1>
  <p class="article-meta">{article_dates(a, "en")} · {a['minutes']} {e(t['min_read'])} · {article_byline(a, "en")}</p>
</section>
<section class="section container"><article class="card article" lang="en">
{a['body']}{article_sources(a, "en")}
</article></section>
<section class="section container"><nav class="pager">{pager}</nav></section>
{quiz_cta(a["slug"])}{related_section(t["related_learn"], chr(10).join(article_card(x) for x in related([x for x in ARTICLES if x["topic"] == a["topic"]], a)))}
<section class="section container">{learn_apps()}</section>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
              "description": a["description"], "inLanguage": "en",
              "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
              "mainEntityOfPage": f"{STUDIO['domain']}/learn/{a['slug']}/",
              "author": article_author(a, "en"),
              "publisher": {"@type": "Organization", "name": STUDIO["name"],
                            "logo": {"@type": "ImageObject", "url": f"{STUDIO['domain']}/assets/logo-256.png"}}}
        page("en", f"learn/{a['slug']}/", a["title"], a["description"], body, active="learn", translated=False,
             head_extra=ld_json(ld) + crumbs_ld + SAY_SCRIPT, og_image="/assets/og-learn.png")


def history_quiz_card():
    """'Test yourself' card under the history articles: the World History Quiz app and browser version, and History Timeline."""
    t, g = UI["ko"], game_by_slug("world-history-quiz")
    web = f' · <a href="{g["web"]}">{e(t["play_now_web"])}</a>' if g.get("web") else ""
    tl = next((w for w in WEB_GAMES if w["slug"] == "history-timeline"), None)
    timeline = (f'<li><a href="{web_href(tl, "ko")}"><strong>{e(tl["ko"]["name"])}</strong></a>: '
                f'{e(t["history_timeline_text"])}</li>') if tl else ""
    return (f'<div class="card prose guide"><h2>{e(t["history_practice"])}</h2><ul><li>'
            f'<a href="{url("ko", "games/world-history-quiz/")}"><strong>{e(g["ko"]["name"])}</strong></a>: '
            f'{e(t["history_practice_text"])}{web}</li>{timeline}</ul></div>')


def build_history():
    """Korean world history reading at /ko/history/, from _src/history/<slug>.html (same format as the guides)."""
    if not HISTORY:
        return []
    t = UI["ko"]
    groups = [(era, [a for a in HISTORY if era_of(a) is era]) for era in ERAS]
    groups = [(era, items) for era, items in groups if items]
    jump = "".join(f'<a href="#era-{era[0]}">{e(era[1])} <span>{len(items)}</span></a>' for era, items in groups)
    sections = "".join(f"""
<section class="section container" id="era-{era[0]}" data-group>
  <div class="section-head"><h2>{e(era[1])}</h2><p>{e(era[2])} · {e(t['history_era_count'].format(n=len(items)))}</p></div>
  <div class="guide-list">
{chr(10).join(article_card(a, "ko", url("ko", "history/"), "ko") for a in items)}
  </div>
</section>""" for era, items in groups)
    paras = "".join(f"<p>{e(p)}</p>" for p in t["history_intro"])
    body = f"""<section class="container"><h1 class="page-title">{e(t['history_title'])}</h1>
<p class="page-lead">{e(t['history_lead'])}</p></section>
<section class="section container"><div class="card prose">{paras}</div></section>
<section class="section container"><nav class="jump" aria-label="{e(t['history_eras'])}">{jump}</nav>
{list_search(t['search_history'], t['search_empty'])}</section>{sections}
<section class="section container">{history_quiz_card()}</section>"""
    page("ko", "history/", t["history_title"], t["history_desc"].format(n=len(HISTORY)), body, active="history", translated=False,
         og_image="/assets/og-history.png")
    newest = sorted(HISTORY, key=lambda a: (a["date"], a["order"]), reverse=True)
    build_feed(url("ko", "history/feed.xml"), f"{t['history_title']} – {STUDIO['name']}", t["history_lead"],
               f"{STUDIO['domain']}{url('ko', 'history/')}",
               [(a["title"], f"{STUDIO['domain']}{url('ko', 'history/' + a['slug'] + '/')}", a["description"], a["date"])
                for a in newest], "ko")
    urls = [url("ko", "history/")]
    for i, a in enumerate(HISTORY):
        prev = HISTORY[i - 1] if i > 0 else None
        nxt = HISTORY[i + 1] if i + 1 < len(HISTORY) else None
        pager = ""
        if prev:
            prev_href = url("ko", "history/" + prev["slug"] + "/")
            pager += f'<a class="prev" href="{prev_href}"><span>← {e(t["prev_article"])}</span>{e(prev["title"])}</a>'
        if nxt:
            next_href = url("ko", "history/" + nxt["slug"] + "/")
            pager += f'<a class="next" href="{next_href}"><span>{e(t["next_article"])} →</span>{e(nxt["title"])}</a>'
        path = f"history/{a['slug']}/"
        era = era_of(a)
        nav, crumbs_ld = breadcrumbs("ko", [(t["history_title"], url("ko", "history/")),
                                            (era[1], url("ko", "history/") + f"#era-{era[0]}"), (a["title"], None)])
        body = f"""<section class="container article-head">
  {nav}
  <h1 class="page-title">{e(a['title'])}</h1>
  <p class="article-meta">{article_dates(a, "ko")} · {e(t['read_time_same'].format(n=a['minutes']))} · {article_byline(a, "ko")}</p>
</section>
<section class="section container"><article class="card article">
{a['body']}{article_sources(a, "ko")}
</article></section>
<section class="section container"><nav class="pager">{pager}</nav></section>
{related_section(t["related_history"], chr(10).join(article_card(x, "ko", url("ko", "history/"), "ko") for x in related([x for x in HISTORY if era_of(x) is era], a)))}
<section class="section container">{history_quiz_card()}</section>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
              "description": a["description"], "inLanguage": "ko",
              "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
              "mainEntityOfPage": f"{STUDIO['domain']}{url('ko', path)}",
              "author": article_author(a, "ko"),
              "publisher": {"@type": "Organization", "name": STUDIO["name"],
                            "logo": {"@type": "ImageObject", "url": f"{STUDIO['domain']}/assets/logo-256.png"}}}
        page("ko", path, a["title"], a["description"], body, active="history", translated=False,
             head_extra=ld_json(ld) + crumbs_ld, og_image="/assets/og-history.png")
        urls.append(url("ko", path))
    return urls


def build_timeline():
    """The History Timeline game and its list of events, in both languages, as site pages (see timeline_build.py)."""
    tl = timeline_build.Timeline(ROOT, {a["slug"] for a in HISTORY})
    if tl.missing:
        print(f"timeline: {len(tl.missing)} events skipped (article not published): {', '.join(tl.missing)}")
    era_of_year = lambda y: next(era for era in ERAS if y <= era[3])  # noqa: E731
    urls = []
    for lang in LANGS:
        game, events = url(lang, "play/history-timeline/"), url(lang, "play/history-timeline/events/")
        name = tl.text(lang, "title")
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": name,
              "url": STUDIO["domain"] + game, "description": tl.text(lang, "description"),
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": lang,
              "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
              "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
        more = (f'<section class="section container tl-wrap"><div class="section-head"><h2>{e(UI[lang]["play_more"])}</h2>'
                f'<a href="{url(lang, "play/")}">{e(UI[lang]["play_all"])} →</a></div>'
                f'<div class="games">{web_game_cards(lang, exclude="history-timeline", details=False)}</div></section>')
        page(lang, "play/history-timeline/", name, tl.text(lang, "description"),
             tl.game_body(lang, url(lang, "play/"), events) + more, active="play",
             head_extra=tl.head_css + tl.head_js + ld_json(ld)
             + breadcrumbs(lang, [(UI[lang]["play_title"], url(lang, "play/")), (name, None)])[1],
             og_image="/play/history-timeline/og-image.png")
        page(lang, "play/history-timeline/events/", tl.text(lang, "list_h1") + " – " + name, tl.text(lang, "list_desc"),
             tl.list_body(lang, url(lang, "play/"), game, ERAS, era_of_year, url("ko", "history/")),
             active="play", og_image="/play/history-timeline/og-image.png",
             head_extra=tl.head_css + breadcrumbs(lang, [(UI[lang]["play_title"], url(lang, "play/")), (name, game),
                                                         (tl.text(lang, "list_h1"), None)])[1])
        urls += [game, events]
    return urls


HQ_STAGES = [("Basic vowels", "ㅏ, ㅑ, ㅓ, ㅕ, ㅗ, ㅛ, ㅜ, ㅠ, ㅡ, ㅣ", "korean-vowels", "Korean Vowels"),
             ("Basic consonants", "the 14 basic consonants, from ㄱ to ㅎ", "korean-consonants", "Korean Consonants"),
             ("Tense and aspirated", "ㄲ, ㄸ, ㅃ, ㅆ, ㅉ and ㅋ, ㅌ, ㅍ, ㅊ", "plain-aspirated-tense", "Plain, Aspirated and Tense"),
             ("Compound vowels", "ㅐ, ㅒ, ㅔ, ㅖ, ㅘ, ㅙ, ㅚ, ㅝ, ㅞ, ㅟ, ㅢ", "korean-vowels", "Korean Vowels"),
             ("First syllables", "a consonant and a vowel, like 가, 나, 도 and 휴", "how-hangul-works", "How Hangul Works"),
             ("Final consonants", "syllables with batchim, like 밥, 국, 맛 and 꽃", "batchim", "Batchim"),
             ("Reading words", "한국, 서울, 김치, 학교 and more, in romanization", "two-week-plan", "A Two-Week Plan to Learn Hangul"),
             ("Word meanings", "everyday words like 물, 집, 친구, 하늘", "", "All guides"),
             ("Numbers", "Sino-Korean 일, 이, 삼 and native 하나, 둘, 셋", "korean-numbers", "Korean Numbers"),
             ("Days and seasons", "월요일, 오늘, 내일, 주말, 봄 and more", "days-and-dates", "Days, Weeks and Dates"),
             ("Family", "엄마, 아빠, 형, 오빠, 누나, 언니 and more", "korean-family-terms", "Korean Family Terms"),
             ("Greetings", "안녕하세요, 감사합니다, 괜찮아요 and more", "korean-greetings", "Everyday Korean Greetings")]


# How many letters or words each stage draws its 8 questions from (the lists at the top of _src/hangul_quiz/app.js)
HQ_ITEMS = [10, 14, 9, 11, 22, 18, 20, 24, 24, 19, 19, 15]


def build_hangul_quiz():
    """The Hangul Quiz browser game: one English page (like the guides), with the script and styles from _src/hangul_quiz/."""
    src, out = os.path.join(ROOT, "_src", "hangul_quiz"), os.path.join(ROOT, "play", "hangul-quiz")
    os.makedirs(out, exist_ok=True)
    ver = {}
    for f in ("app.js", "quiz.css"):
        text = open(os.path.join(src, f), encoding="utf-8").read()
        with open(os.path.join(out, f), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        ver[f] = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    t = UI["en"]
    stages = "".join(
        f'<tr><td>{n}</td><td><a href="#stage-{n}"><strong>{e(name)}</strong></a><br>{e(what)}</td><td>{count}</td>'
        f'<td><a href="/learn/{slug + "/" if slug else ""}">{e(guide)}</a></td></tr>'
        for n, ((name, what, slug, guide), count) in enumerate(zip(HQ_STAGES, HQ_ITEMS), 1))
    more = (f'<section class="section container hq-wrap"><div class="section-head"><h2>{e(t["play_more"])}</h2>'
            f'<a href="/play/">{e(t["play_all"])} →</a></div>'
            f'<div class="games">{web_game_cards("en", exclude="hangul-quiz", details=False)}</div></section>')
    body = f"""<div class="hq">
<section class="container hq-wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/play/">{e(t['play_title'])}</a><span aria-hidden="true">›</span><span>Hangul Quiz</span></nav>
  <h1 class="page-title">Hangul Quiz: learn to read Korean</h1>
  <p class="page-lead">A free game that takes you from your first Korean letter to whole words, in twelve short stages. No sign-up and nothing to install.</p>
  <div id="hq-app" class="hq-app"><div class="card"><noscript><p>This quiz needs JavaScript. You can still learn the letters with our <a href="/learn/">Learn Hangul guides</a>.</p></noscript></div></div>
  <div id="hq-static" class="hq-static">
    <div class="card"><h2>How to play</h2><ol>
      <li>Each round has 8 questions with four choices. In stages 1 to 4 you match letters and sounds, in stages 5 to 7 you read syllables and words, and in stages 8 to 12 you pick the meaning.</li>
      <li>Get at least 5 right to clear a stage and open the next one. All 8 right earns 3 stars.</li>
      <li>Tap the speaker to hear the sound. Letters are read inside a syllable, so ㄱ is heard as 가 and ㅓ as 어.</li>
      <li>After every answer, a short note explains the sound. On a computer, use the keys 1 to 4 and Enter.</li></ol></div>
    <section class="card"><h2>How the stages build up a word</h2>
      <p>Korean looks like thousands of different characters, but every block is made of a few letters. Take 한, the first syllable of 한국 (Korea). You can read it once you know three things, and each has its own stage.</p>
      <figure class="hq-fig"><svg viewBox="0 0 400 190" role="img" aria-label="The syllable han taken apart: h from stage 2, a from stage 1 and the final n from stage 6."><g font-family="'Noto Sans KR', sans-serif" font-weight="700" fill="#2B3155" text-anchor="middle"><rect x="10" y="22" width="62" height="78" rx="9" fill="#FFD3CC"/><rect x="78" y="22" width="62" height="78" rx="9" fill="#CFDAFF"/><rect x="10" y="106" width="130" height="50" rx="9" fill="#C9ECDA"/><text x="41" y="77" font-size="42">ㅎ</text><text x="109" y="77" font-size="42">ㅏ</text><text x="75" y="145" font-size="36">ㄴ</text><text x="75" y="180" font-size="15">한 han</text></g><g font-family="Poppins, 'Noto Sans KR', sans-serif" font-size="15" fill="#2B3155"><circle cx="176" cy="42" r="8" fill="#FFB3A8"/><text x="194" y="47"><tspan font-weight="700">ㅎ h</tspan>: stage 2, consonants</text><circle cx="176" cy="82" r="8" fill="#A9BCFA"/><text x="194" y="87"><tspan font-weight="700">ㅏ a</tspan>: stage 1, vowels</text><circle cx="176" cy="132" r="8" fill="#8FD6B2"/><text x="194" y="137"><tspan font-weight="700">ㄴ n</tspan>: stage 6, finals</text></g></svg></figure>
      <p>Stage 5 teaches you to read the top half as one syllable (하, ha), stage 6 adds the bottom letter (한, han), and stage 7 puts blocks side by side (한국, hanguk).</p></section>
    <section class="card"><h2>Where should you start?</h2><ul>
      <li><strong>You have never seen Hangul:</strong> start at <a href="#stage-1">stage 1</a>. If the letters mean nothing yet, read <a href="/learn/how-hangul-works/">How Hangul Works</a> first. It takes a few minutes.</li>
      <li><strong>You know the letters but read slowly:</strong> go to <a href="#stage-5">stage 5</a> and work up to stage 7.</li>
      <li><strong>Final consonants confuse you:</strong> practice <a href="#stage-6">stage 6</a> next to our <a href="/learn/batchim/">batchim guide</a>.</li>
      <li><strong>You can already read:</strong> use stages 8 to 12 to learn words, starting with <a href="#stage-9">numbers</a> or <a href="#stage-12">greetings</a>.</li></ul>
      <p>The links on this page open any stage, even one that is still locked in the list above.</p></section>
    <section class="card"><h2>All twelve stages</h2>
      <p>Questions are picked at random from {sum(HQ_ITEMS)} letters and words, so a second round of the same stage is not the same quiz.</p>
      <div class="table-wrap hq-table"><table><thead><tr><th>Stage</th><th>What you practice</th><th>Items</th><th>Guide</th></tr></thead><tbody>{stages}</tbody></table></div></section>
    <section class="card"><h2>Letters that are easy to mix up</h2><ul>
      <li><strong>ㅓ and ㅗ:</strong> both sound a little like “o” in English. For ㅗ (o) your lips are round. For ㅓ (eo) they stay relaxed.</li>
      <li><strong>ㅡ and ㅜ:</strong> the same idea. ㅜ (u) has round lips and ㅡ (eu) has spread lips.</li>
      <li><strong>ㄱ, ㅋ and ㄲ:</strong> listen for the air. ㄱ is soft, ㅋ has a strong puff and ㄲ is tight with no puff. See <a href="/learn/plain-aspirated-tense/">Plain, Aspirated and Tense</a>.</li>
      <li><strong>ㅐ and ㅔ:</strong> most speakers today say them the same way. The quiz never asks you to choose between the two, because most people could not hear a difference.</li>
      <li><strong>ㅅ, ㅈ, ㅊ and ㅌ at the bottom of a block:</strong> they all end in the same “t” sound, so 맛 is mat and 꽃 is kkot.</li></ul></section>
    <section class="card"><h2>Common questions</h2>
      <h3>How long does it take to learn Hangul?</h3>
      <p>It depends on how often you practice. Our <a href="/learn/two-week-plan/">two-week plan</a> spreads the letters over 14 days. You can use the first seven stages here to check yourself as you go.</p>
      <h3>Why is 김치 written gimchi here?</h3>
      <p>Answers use the Revised Romanization of Korean, the system you see on Korean road signs. It only approximates the sounds, so treat it as a bridge: use the listen button, and stop leaning on the English letters as soon as you can.</p>
      <h3>Why can’t I hear anything?</h3>
      <p>The voice comes from your own phone or computer. If it has no Korean voice installed, the button may stay silent or sound wrong. Turn off silent mode first, then look for a Korean voice in your device’s text-to-speech settings.</p>
      <h3>Is my progress saved?</h3>
      <p>Yes, in this browser only. Your stars are not sent to us, and clearing your browser data removes them.</p></section>
  </div>
</section>
<div id="live" aria-live="polite" aria-atomic="true" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)"></div>
</div>
{more}"""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Hangul Quiz",
          "alternateName": "Learn to Read Korean: Hangul Quiz", "educationalUse": "practice", "teaches": "Reading Hangul, the Korean alphabet",
          "url": f"{STUDIO['domain']}/play/hangul-quiz/", "applicationCategory": "EducationalApplication",
          "description": "A free browser quiz for learning to read Korean, from single Hangul letters to whole words and everyday vocabulary, in twelve stages.",
          "operatingSystem": "Any", "inLanguage": "en", "isAccessibleForFree": True,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
          "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
    head = (f'<link rel="stylesheet" href="/play/hangul-quiz/quiz.css?v={ver["quiz.css"]}">'
            f'<script src="/play/hangul-quiz/app.js?v={ver["app.js"]}" defer></script>' + ld_json(ld)
            + breadcrumbs("en", [(t["play_title"], "/play/"), ("Hangul Quiz", None)])[1])
    page("en", "play/hangul-quiz/", "Hangul Quiz: Free Game to Learn to Read Korean",
         "Learn to read Korean with a free Hangul quiz: twelve short stages from single letters to real words, with sound "
         "and a note after every answer. No sign-up.",
         body, active="play", translated=False, head_extra=head, og_image="/play/hangul-quiz/og-image.png")
    return ["/play/hangul-quiz/"]


# The two Japanese quizzes live with the guides, under /ko/japanese/ (they were at /ko/play/... until 2026-12-04;
# build_moved() leaves a redirect at the old address).
KQ_PATH = "japanese/kana-quiz/"
TQ_PATH = "japanese/travel-quiz/"


def build_moved(old, target, title):
    """A page that sends visitors from an old address (relative to the site root) to its new one, keeping #stage-N."""
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{e(title)}</title>
<meta http-equiv="refresh" content="0; url={e(target)}">
<link rel="canonical" href="{STUDIO['domain']}{e(target)}">
</head>
<body>
<p><a href="{e(target)}">{e(title)}</a></p>
<script>location.replace({json.dumps(target)} + location.hash)</script>
</body>
</html>
"""
    path = os.path.join(ROOT, *old.strip("/").split("/"), "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)


# Kana Quiz stages (same order and names as STAGES in _src/kana_quiz/app.js): (name, what it covers, guide slug)
KQ_STAGES = [("히라가나 1", "あ행부터 さ행까지", "hiragana"), ("히라가나 2", "た행부터 は행까지", "hiragana"),
             ("히라가나 3", "ま행부터 ん까지", "hiragana"), ("가타카나 1", "ア행부터 サ행까지", "katakana"),
             ("가타카나 2", "タ행부터 ハ행까지", "katakana"), ("가타카나 3", "マ행부터 ン까지", "katakana"),
             ("탁음·반탁음", "が, ざ, だ, ば, ぱ행", "dakuon-youon"), ("요음", "きゃ, しゅ, ちょ처럼 작은 ゃ·ゅ·ょ가 붙은 소리", "dakuon-youon"),
             ("헷갈리는 글자", "さ·ち, ぬ·め, ね·れ·わ, シ·ツ, ソ·ン처럼 모양이 비슷한 글자", "katakana"),
             ("단어 읽기", "ねこ, さくら, テレビ, コーヒー 같은 기초 단어", "")]
# Japanese guides that teach what a Kana Quiz stage tests: guide slug -> stage numbers (1-based)
KQ_GUIDE_STAGES = {"japanese-scripts": [1], "hiragana": [1, 2, 3], "katakana": [4, 5, 6, 9], "dakuon-youon": [7, 8], "writing-kana": [1, 4, 9],
                   "sokuon-long-vowels": [10]}


def kana_quiz_card(slug=None):
    """'Test yourself' card under the Japanese guides: buttons to the matching Kana Quiz stages, or the quiz itself."""
    t = UI["ko"]
    stages = KQ_GUIDE_STAGES.get(slug, [])
    buttons = "".join(f'<a class="btn" href="{url("ko", KQ_PATH)}#stage-{n}">'
                      f'{e(t["japanese_quiz_cta"].format(n=n, name=KQ_STAGES[n - 1][0]))} →</a>' for n in stages)
    if not buttons:
        buttons = f'<a class="btn" href="{url("ko", KQ_PATH)}">{e(t["play_now"])} →</a>'
    return (f'<div class="card prose guide quiz-cta"><h2>{e(t["japanese_practice"])}</h2>'
            f'<p><strong>가나 퀴즈</strong>: {e(t["japanese_practice_text"])}</p>'
            f'<div class="hero-actions" style="margin-top:14px">{buttons}</div></div>')


# Travel Japanese Quiz stage names, read from its data file (title: '...' in the order of the stages)
TQ_STAGES = re.findall(r"\{ title: '([^']+)'", open(os.path.join(os.path.dirname(__file__), "travel_quiz", "data.js"),
                                                    encoding="utf-8").read())
# Japanese guides that teach what a Travel Japanese Quiz stage tests: guide slug -> stage numbers (1-based)
TQ_GUIDE_STAGES = {"greetings": [1], "core-patterns": [1, 2], "numbers-time-prices": [2], "self-introduction": [10],
                   "at-the-airport": [3], "bus-and-taxi": [4], "taking-the-train": [4], "at-a-hotel": [5],
                   "at-a-restaurant": [6], "ramen-izakaya": [6, 12], "convenience-store": [7], "cafe": [7],
                   "asking-directions": [8], "sightseeing": [8], "shopping": [9], "small-talk": [10], "when-in-trouble": [10],
                   "kanji-signs": [11], "reading-menus": [12]}


def travel_quiz_card(slug=None):
    """'Test yourself' card under the travel and conversation guides: Travel Japanese Quiz, at the matching stages."""
    t = UI["ko"]
    href = url("ko", TQ_PATH)
    stages = TQ_GUIDE_STAGES.get(slug, [])
    buttons = "".join(f'<a class="btn" href="{href}#stage-{n}">{e(t["japanese_quiz_cta"].format(n=n, name=TQ_STAGES[n - 1]))} →</a>'
                      for n in stages) or f'<a class="btn" href="{href}">{e(t["play_now"])} →</a>'
    return (f'<div class="card prose guide quiz-cta"><h2>{e(t["japanese_practice"])}</h2>'
            f'<p><strong>여행 회화 퀴즈</strong>: {e(t["travel_quiz_text"])}</p>'
            f'<div class="hero-actions" style="margin-top:14px">{buttons}</div></div>')


def japanese_quizzes_card():
    """The two Japanese quizzes as game cards, near the top of the list page of the Japanese guides."""
    t = UI["ko"]
    cards = ""
    for slug in ("travel-japanese-quiz", "kana-quiz"):
        g = next(w for w in WEB_GAMES if w["slug"] == slug)
        href = web_href(g, "ko")
        cards += f"""<div class="card play-card">
  <img src="{g['icon']}" alt="" width="76" height="76" loading="lazy">
  <div><a class="title" href="{href}">{e(g['ko']['name'])}</a><div class="desc">{e(g['ko']['short'])}</div>
  <div class="play-actions"><a class="btn" href="{href}">{ICON_WEB} {e(t['play_now'])}</a></div></div>
</div>
"""
    return f'<div class="section-head"><h2>{e(t["japanese_practice"])}</h2></div><div class="games">\n{cards}</div>'


# Stroke order viewer (_src/japanese/stroke.js with KanjiVG data in stroke-data.js), copied to /ko/japanese/ by
# copy_stroke_files(); loaded on guides with kana tables and on Kana Quiz.
STROKE_FILES = ("stroke.js", "stroke-data.js")
STROKE_VER = {f: hashlib.sha1(open(os.path.join(os.path.dirname(__file__), "japanese", f), "rb").read()).hexdigest()[:10]
              for f in STROKE_FILES}
STROKE_SCRIPTS = "".join(f'<script src="/ko/japanese/{f}?v={STROKE_VER[f]}" defer></script>' for f in ("stroke-data.js", "stroke.js"))


def copy_stroke_files():
    for f in STROKE_FILES:
        shutil.copyfile(os.path.join(ROOT, "_src", "japanese", f), os.path.join(ROOT, "ko", "japanese", f))


def has_kana(a):
    """Does a guide show kana the stroke viewer can open (class="kana")?"""
    return 'class="kana"' in a["body"]


def article_tools(a):
    """Bar at the top of a Japanese guide: listening speed, and on kana pages a note about the stroke viewer."""
    if "class=\"say\"" not in a["body"]:
        return ""
    note = '<p class="ks-hint">표의 글자를 누르면 쓰는 순서를 보고 따라 써 볼 수 있어요.</p>' if has_kana(a) else ""
    return f'<div class="article-tools"><div class="say-speed" role="group" aria-label="듣기 속도"></div>{note}</div>'


def build_japanese():
    """Japanese basics for Korean speakers at /ko/japanese/, from _src/japanese/<slug>.html (same format as the guides)."""
    if not JAPANESE:
        return []
    t = UI["ko"]
    base = url("ko", "japanese/")
    paras = "".join(f"<p>{e(p)}</p>" for p in t["japanese_intro"])
    topics = {k: (name, lead) for k, name, lead in t["japanese_topics"]}
    for a in JAPANESE:
        if a.get("topic") not in topics:
            sys.exit(f"_src/japanese/{a['slug']}.html needs a \"topic\": one of {', '.join(topics)}")
    groups = [(k, name, lead, [a for a in JAPANESE if a["topic"] == k]) for k, name, lead in t["japanese_topics"]]
    groups = [g for g in groups if g[3]]
    jump = "".join(f'<a href="#topic-{k}">{e(name)} <span>{len(items)}</span></a>' for k, name, lead, items in groups)
    sections = "".join(f"""
<section class="section container" id="topic-{k}" data-group>
  <div class="section-head"><h2>{e(name)}</h2><p>{e(t['japanese_count'].format(n=len(items)))}</p></div>
  <p class="group-lead">{e(lead)}</p>
  <div class="guide-list">
{chr(10).join(article_card(a, "ko", base, "ko") for a in items)}
  </div>
</section>""" for k, name, lead, items in groups)
    body = f"""<section class="container"><h1 class="page-title">{e(t['japanese_title'])}</h1>
<p class="page-lead">{e(t['japanese_lead'])}</p></section>
<section class="section container"><div class="card prose">{paras}</div></section>
<section class="section container">{japanese_quizzes_card()}</section>
<section class="section container"><nav class="jump" aria-label="{e(t['japanese_list'])}">{jump}</nav></section>{sections}"""
    og = "/" + "ko/" + KQ_PATH + "og-image.png"
    page("ko", "japanese/", t["japanese_title"], t["japanese_desc"].format(n=len(JAPANESE)), body, active="japanese",
         translated=False, og_image=og, head_extra=breadcrumbs("ko", [(t["japanese_title"], None)])[1] + JA_FONT)
    urls = [base]
    for i, a in enumerate(JAPANESE):
        prev = JAPANESE[i - 1] if i > 0 else None
        nxt = JAPANESE[i + 1] if i + 1 < len(JAPANESE) else None
        pager = ""
        if prev:
            pager += f'<a class="prev" href="{base}{prev["slug"]}/"><span>← {e(t["prev_article"])}</span>{e(prev["title"])}</a>'
        if nxt:
            pager += f'<a class="next" href="{base}{nxt["slug"]}/"><span>{e(t["next_article"])} →</span>{e(nxt["title"])}</a>'
        path = f"japanese/{a['slug']}/"
        nav, crumbs_ld = breadcrumbs("ko", [(t["japanese_title"], base), (topics[a["topic"]][0], f"{base}#topic-{a['topic']}"),
                                            (a["title"], None)])
        body = f"""<section class="container article-head">
  {nav}
  <h1 class="page-title">{e(a['title'])}</h1>
  <p class="article-meta">{article_dates(a, "ko")} · {e(t['read_time_same'].format(n=a['minutes']))} · {article_byline(a, "ko")}</p>
</section>
<section class="section container"><article class="card article">
{article_tools(a)}
{a['body']}{article_sources(a, "ko")}
</article></section>
<section class="section container">{kana_quiz_card(a["slug"]) if a["topic"] == "kana" else travel_quiz_card(a["slug"])}</section>
<section class="section container"><nav class="pager">{pager}</nav></section>
{related_section(t["related_japanese"], chr(10).join(article_card(x, "ko", base, "ko") for x in related([x for x in JAPANESE if x["topic"] == a["topic"]], a)))}"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
              "description": a["description"], "inLanguage": "ko",
              "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
              "mainEntityOfPage": f"{STUDIO['domain']}{url('ko', path)}",
              "author": article_author(a, "ko"),
              "publisher": {"@type": "Organization", "name": STUDIO["name"],
                            "logo": {"@type": "ImageObject", "url": f"{STUDIO['domain']}/assets/logo-256.png"}}}
        page("ko", path, a["title"], a["description"], body, active="japanese", translated=False,
             head_extra=ld_json(ld) + crumbs_ld + JA_FONT + SAY_SCRIPT + SPEED_SCRIPT + (STROKE_SCRIPTS if has_kana(a) else ""),
             og_image=og)
        urls.append(url("ko", path))
    return urls


def build_travel_quiz():
    """Travel Japanese Quiz: one Korean page. Script and phrases from _src/travel_quiz/, styles = Hangul Quiz quiz.css +
    Kana Quiz kana.css + travel.css."""
    out = os.path.join(ROOT, "ko", *TQ_PATH.strip("/").split("/"))
    os.makedirs(out, exist_ok=True)
    ver = {}
    for name, src in (("data.js", "travel_quiz/data.js"), ("app.js", "travel_quiz/app.js"), ("quiz.css", "hangul_quiz/quiz.css"),
                      ("kana.css", "kana_quiz/kana.css"), ("travel.css", "travel_quiz/travel.css")):
        text = open(os.path.join(ROOT, "_src", src), encoding="utf-8").read()
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        ver[name] = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    t = UI["ko"]
    jp = url("ko", "japanese/")
    data = open(os.path.join(ROOT, "_src", "travel_quiz", "data.js"), encoding="utf-8").read()
    phrases = {re.sub(r"\{([^{}|]+)\|[^{}]+\}", r"\1", j) for j in re.findall(r"j: '([^']+)'", data)}
    audio = {}
    for text in sorted(phrases):
        if ja_audio(text):
            audio[text] = f"/ko/japanese/audio/{ja_audio_key(text)}.mp3"
    audio_js = f"<script>window.JA_AUDIO={json.dumps(audio, ensure_ascii=False)};</script>" if audio else ""
    stage_list = "".join(f'<li><strong>{e(name)}</strong>{guide_ref(jp, slug)}</li>'
                         for name, slug in zip(TQ_STAGES, re.findall(r"guide: \['([^']+)'", data)))
    more = (f'<section class="section container hq-wrap"><div class="section-head"><h2>{e(t["play_more"])}</h2>'
            f'<a href="{url("ko", "play/")}">{e(t["play_all"])} →</a></div>'
            f'<div class="games">{web_game_cards("ko", exclude="travel-japanese-quiz", details=False)}</div></section>')
    body = f"""<div class="hq">
<section class="container hq-wrap">
  <nav class="crumbs" aria-label="이동 경로"><a href="{jp}">{e(t['japanese_title'])}</a><span aria-hidden="true">›</span><span>여행 회화 퀴즈</span></nav>
  <h1 class="page-title">여행 회화 퀴즈</h1>
  <p class="page-lead">공항, 교통, 호텔, 식당, 쇼핑, 표지판과 메뉴판까지 일본 여행에서 바로 쓰는 문장을 12가지 상황으로 연습해요.</p>
  <div id="hq-app" class="hq-app"><div class="card"><noscript><p>이 퀴즈는 자바스크립트가 필요해요. <a href="{jp}">일본어 기초 가이드</a>에서 문장을 먼저 익혀 보세요.</p></noscript></div></div>
  <div id="hq-static" class="hq-static">
    <div class="card"><h2>플레이 방법</h2><ol>
      <li>단계마다 4지선다 문제가 8개 나와요. 일본어 문장을 보고 뜻을 고르는 문제와, 상황을 보고 알맞은 일본어 문장을 고르는 문제가 번갈아 나와요.</li>
      <li>5개 이상 맞히면 단계를 통과하고 다음 단계가 열려요. 8개를 모두 맞히면 별 3개를 받아요.</li>
      <li>답을 고르면 일본어 문장, 한글 발음, 뜻이 함께 나와요. 한자 위에는 읽는 법이 작게 적혀 있어요.</li>
      <li>듣기 버튼이 보이면 눌러서 소리를 들어 보세요. 컴퓨터에서는 키보드 1~4로 답하고 Enter로 넘어가요.</li></ol></div>
    <div class="card"><h2>12가지 상황</h2><ol>{stage_list}</ol></div>
    <section class="card"><h2>여행 회화 퀴즈 소개</h2>
      <p>여행 회화 퀴즈는 일본 여행을 준비하는 한국어 사용자를 위한 무료 브라우저 게임이에요. 문제의 모든 문장은 <a href="{jp}">일본어 기초 가이드</a>의 상황별 회화에서 가져왔고, 단계마다 관련 가이드로 바로 복습할 수 있어요.</p>
      <p>처음이라면 <a href="{jp}three-day-trip-course/">3일 일본 여행 회화 코스</a>를 먼저 읽고, 하루에 두세 단계씩 풀어 보세요. 틀린 문장은 결과 화면에서 다시 볼 수 있어요.</p>
      <p>별 기록은 이 브라우저에만 저장되고, 저희에게 전송되지 않아요.</p></section>
  </div>
</section>
<div id="live" aria-live="polite" aria-atomic="true" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)"></div>
</div>
{more}"""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "여행 회화 퀴즈",
          "url": f"{STUDIO['domain']}{url('ko', TQ_PATH)}", "applicationCategory": "EducationalApplication",
          "description": "공항, 교통, 호텔, 식당, 쇼핑, 표지판, 메뉴판 등 일본 여행에서 바로 쓰는 일본어 회화 문장을 12가지 상황별로 연습하는 무료 퀴즈.",
          "operatingSystem": "Any", "inLanguage": "ko", "isAccessibleForFree": True,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
          "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
    base = url("ko", TQ_PATH)
    head = (JA_FONT + audio_js + f'<link rel="stylesheet" href="{base}quiz.css?v={ver["quiz.css"]}">'
            f'<link rel="stylesheet" href="{base}kana.css?v={ver["kana.css"]}">'
            f'<link rel="stylesheet" href="{base}travel.css?v={ver["travel.css"]}">'
            f'<script src="{base}data.js?v={ver["data.js"]}" defer></script>'
            f'<script src="{base}app.js?v={ver["app.js"]}" defer></script>' + ld_json(ld)
            + breadcrumbs("ko", [(t["japanese_title"], jp), ("여행 회화 퀴즈", None)])[1])
    page("ko", TQ_PATH, "여행 회화 퀴즈",
         "브라우저에서 바로 하는 무료 여행 일본어 퀴즈: 공항, 교통, 호텔, 식당, 편의점, 관광, 쇼핑, 곤란할 때, 표지판과 메뉴판까지 12가지 상황의 "
         "회화 문장을 뜻 고르기와 말하기 문제로 연습해요. 한글 발음과 후리가나가 함께 나와요.",
         body, active="japanese", translated=False, head_extra=head, og_image=base + "og-image.png")
    build_moved("ko/play/travel-japanese-quiz/", url("ko", TQ_PATH), "여행 회화 퀴즈")
    return [url("ko", TQ_PATH)]


def guide_ref(base, slug):
    """ ' · 복습: <title>' link to a Japanese guide, if it is published."""
    a = next((x for x in JAPANESE if x["slug"] == slug), None)
    return f' · 복습: <a href="{base}{slug}/">{e(a["title"])}</a>' if a else ""


def copy_ja_audio():
    """Copies the recordings used by the Japanese guides and Kana Quiz to /ko/japanese/audio/ (and removes old ones)."""
    out = os.path.join(ROOT, "ko", "japanese", "audio")
    if os.path.isdir(out):
        shutil.rmtree(out)
    if JA_AUDIO_USED:
        os.makedirs(out)
        for key in sorted(JA_AUDIO_USED):
            shutil.copyfile(os.path.join(JA_AUDIO_SRC, key + ".mp3"), os.path.join(out, key + ".mp3"))


def build_kana_quiz():
    """The Kana Quiz browser game: one Korean page (like the Japanese guides). Script from _src/kana_quiz/, styles from
    the Hangul Quiz (quiz.css) plus _src/kana_quiz/kana.css."""
    out = os.path.join(ROOT, "ko", *KQ_PATH.strip("/").split("/"))
    os.makedirs(out, exist_ok=True)
    ver = {}
    for name, src in (("app.js", "kana_quiz/app.js"), ("quiz.css", "hangul_quiz/quiz.css"), ("kana.css", "kana_quiz/kana.css")):
        text = open(os.path.join(ROOT, "_src", src), encoding="utf-8").read()
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        ver[name] = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    t = UI["ko"]
    jp = url("ko", "japanese/")
    # recordings for the kana and words in the quiz (same texts as quiz_texts() in _src/japanese/make_audio.py)
    quiz_src = open(os.path.join(ROOT, "_src", "kana_quiz", "app.js"), encoding="utf-8").read()
    quiz_texts = set(re.findall(r"'([\u3040-\u30ffー]+)'", quiz_src)) | {b + y for b in "きしちにひみりぎじびぴ" for y in "ゃゅょ"}
    audio = {}
    for text in sorted(quiz_texts):
        attr = ja_audio(text)
        if attr:
            audio[text] = f"/ko/japanese/audio/{ja_audio_key(text)}.mp3"
    audio_js = f"<script>window.KANA_AUDIO={json.dumps(audio, ensure_ascii=False)};</script>" if audio else ""

    def guide_link(slug):
        a = next((x for x in JAPANESE if x["slug"] == slug), None)
        return f' 복습: <a href="{jp}{slug}/">{e(a["title"])}</a>' if a else ""
    stages = "".join(f'<li><strong>{e(name)}</strong>: {e(what)}.{guide_link(slug)}</li>' for name, what, slug in KQ_STAGES)
    more = (f'<section class="section container hq-wrap"><div class="section-head"><h2>{e(t["play_more"])}</h2>'
            f'<a href="{url("ko", "play/")}">{e(t["play_all"])} →</a></div>'
            f'<div class="games">{web_game_cards("ko", exclude="kana-quiz", details=False)}</div></section>')
    body = f"""<div class="hq">
<section class="container hq-wrap">
  <nav class="crumbs" aria-label="이동 경로"><a href="{jp}">{e(t['japanese_title'])}</a><span aria-hidden="true">›</span><span>가나 퀴즈</span></nav>
  <h1 class="page-title">가나 퀴즈</h1>
  <p class="page-lead">히라가나와 가타카나부터 탁음, 요음, 단어 읽기까지 10단계로 일본어 문자를 익혀요.</p>
  <div id="hq-app" class="hq-app"><div class="card"><noscript><p>이 퀴즈는 자바스크립트가 필요해요. <a href="{jp}">일본어 기초 가이드</a>에서 글자를 먼저 익혀 보세요.</p></noscript></div></div>
  <div id="hq-static" class="hq-static">
    <div class="card"><h2>플레이 방법</h2><ol>
      <li>단계마다 4지선다 문제가 8개 나와요. 글자를 보고 읽는 법을 고르거나, 읽는 법을 보고 글자를 골라요.</li>
      <li>5개 이상 맞히면 단계를 통과하고 다음 단계가 열려요. 8개를 모두 맞히면 별 3개를 받아요.</li>
      <li>답을 고르면 한국어 사용자를 위한 짧은 발음 설명과 '쓰는 순서' 버튼이 나와요. 획이 그려지는 순서를 보고 바로 따라 써 볼 수 있어요.</li>
      <li>브라우저에 일본어 음성이 있으면 듣기 버튼으로 소리를 들을 수 있고, 퀴즈 위쪽에서 듣기 속도(느리게, 보통, 빠르게)를 고를 수 있어요.</li>
      <li>컴퓨터에서는 키보드 1~4로 답하고 Enter로 다음 문제로 넘어갈 수 있어요.</li></ol></div>
    <div class="card"><h2>10개 단계</h2><ol>{stages}</ol></div>
    <section class="card"><h2>가나 퀴즈 소개</h2>
      <p>가나 퀴즈는 일본어를 처음 배우는 한국어 사용자를 위한 무료 브라우저 게임이에요. <a href="{jp}">일본어 기초 가이드</a>와 같은 순서로 히라가나를 먼저 익히고, 가타카나, 탁음과 반탁음, 요음을 거쳐 단어 읽기까지 이어져요.</p>
      <p>읽는 법은 일본 역 이름 표지판에서 흔히 보는 헵번식 로마자와 대략적인 한글 소리로 함께 보여 줘요. 한글 표기는 소리를 짐작하기 위한 참고용이니, 실제 소리는 듣기 버튼이나 가이드의 설명으로 확인하세요.</p>
      <p>쓰는 순서는 <a href="https://kanjivg.tagaini.net" target="_blank" rel="noopener">KanjiVG</a>의 획순 데이터(CC BY-SA 3.0)를 바탕으로 그려요.</p>
      <p>별 기록은 이 브라우저에만 저장되고, 저희에게 전송되지 않아요.</p></section>
  </div>
</section>
<div id="live" aria-live="polite" aria-atomic="true" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)"></div>
</div>
{more}"""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "가나 퀴즈",
          "url": f"{STUDIO['domain']}{url('ko', KQ_PATH)}", "applicationCategory": "EducationalApplication",
          "description": "히라가나와 가타카나부터 탁음, 요음, 단어 읽기까지 10단계로 익히는 한국어 사용자를 위한 무료 일본어 문자 퀴즈.",
          "operatingSystem": "Any", "inLanguage": "ko", "isAccessibleForFree": True,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
          "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
    base = url("ko", KQ_PATH)
    head = (JA_FONT + audio_js + f'<link rel="stylesheet" href="{base}quiz.css?v={ver["quiz.css"]}">'
            f'<link rel="stylesheet" href="{base}kana.css?v={ver["kana.css"]}">'
            f'<script src="{base}app.js?v={ver["app.js"]}" defer></script>' + STROKE_SCRIPTS + ld_json(ld)
            + breadcrumbs("ko", [(t["japanese_title"], jp), ("가나 퀴즈", None)])[1])
    page("ko", KQ_PATH, "가나 퀴즈",
         "브라우저에서 바로 하는 무료 가나 퀴즈: 히라가나와 가타카나 46자, 탁음·반탁음, 요음, 헷갈리는 글자, 단어 읽기까지 "
         "10단계로 일본어 문자를 익혀요. 답할 때마다 한국어 사용자를 위한 발음 설명이 나와요.",
         body, active="japanese", translated=False, head_extra=head, og_image=base + "og-image.png")
    build_moved("ko/play/kana-quiz/", url("ko", KQ_PATH), "가나 퀴즈")
    return [url("ko", KQ_PATH)]


UD_TEXT = {
    "en": {
        "title": "Updraft: Paper Plane",
        "lead": "Aim, power up and launch your paper plane. Ride the updrafts and see how far it flies.",
        "description": "Play Updraft free in your browser: set the angle, stop the power gauge and launch a paper plane through "
                       "the park, the city, the sea, the mountains and above the clouds. Ride updrafts, dodge obstacles and buy "
                       "six upgrades.",
        "noscript": "This game needs JavaScript.",
        "how": "How to play",
        "how_steps": ["The angle line swings up and down. Tap (or press Space) to set your launch angle.",
                      "The power gauge fills and empties. Tap again to stop it: a fuller gauge throws harder.",
                      "Once the plane leaves your hand, there's no steering: the camera follows it from behind. Light columns with arrows "
                      "pointing up are updrafts that lift your plane; dark ones pointing down are downdrafts that push it down.",
                      "Collect coins and earn more for every 10 m you fly, then spend them on upgrades and fly again."],
        "zones": "Five zones",
        "zones_list": ["Park (from 0 m): low trees.", "City (from 300 m): tall buildings.",
                       "Sea (from 750 m): ship masts, and nowhere to land but the water.",
                       "Mountains (from 1,250 m): rising ground and rocky peaks.",
                       "Above the Clouds (from 1,900 m): storm clouds and strong updrafts over the cloud sea."],
        "tips": "Tips",
        "tips_list": ["A medium angle (about 25 to 35 degrees) with a full gauge is a good start; on a tailwind day, a lower angle can go farther.",
                      "Wide wings and Light paper keep you in the air longer, so they help every flight.",
                      "Sturdy fold lets you bounce off a tree or building instead of crashing, which matters most in the city.",
                      "The sky is the same for everyone on the same day, and changes at midnight: today's wind and today's goal are shown under the button."],
        "about": "About this version",
        "about_body": ["This is a browser version of our Android game Updraft: Paper Plane Launch, seen from behind the plane like the app, "
                       "with the same idea: one throw, no steering, and the air decides the rest. Your coins, upgrades and best distance are saved in this "
                       "browser only.",
                       "The app has more: daily rewards and missions, pre-launch skills and its own five-zone world."],
        "app_link": "About the Android app",
    },
    "ko": {
        "title": "Updraft: 종이비행기",
        "lead": "각도를 정하고, 힘을 모아 종이비행기를 날리세요. 상승기류를 타고 얼마나 멀리 갈까요?",
        "description": "브라우저에서 무료로 즐기는 Updraft: 각도를 정하고 힘 게이지를 멈춰 종이비행기를 날려 보세요. 공원, 도시, "
                       "바다, 산, 구름 위를 지나며 상승기류를 타고 장애물을 피하고, 업그레이드 6종으로 더 멀리 날 수 있어요.",
        "noscript": "이 게임은 자바스크립트가 필요해요.",
        "how": "하는 방법",
        "how_steps": ["각도 선이 위아래로 움직여요. 화면을 누르거나 스페이스 키를 눌러 발사 각도를 정하세요.",
                      "힘 게이지가 차올랐다 줄어들어요. 한 번 더 눌러 멈추세요. 게이지가 많이 찰수록 세게 던져요.",
                      "비행기가 손을 떠나면 조종할 수 없고, 카메라가 비행기 뒤를 따라가요. 위쪽 화살표가 있는 밝은 기둥은 비행기를 띄워 주는 상승기류, 아래쪽 화살표가 있는 어두운 기둥은 끌어내리는 하강기류예요.",
                      "코인을 모으고 10m마다 코인을 더 받아요. 코인으로 업그레이드하고 다시 날려 보세요."],
        "zones": "다섯 구역",
        "zones_list": ["공원(0m부터): 낮은 나무", "도시(300m부터): 높은 건물",
                       "바다(750m부터): 배 돛대, 내려앉을 곳은 바다뿐", "산(1,250m부터): 높아지는 땅과 바위 봉우리",
                       "구름 위(1,900m부터): 구름 바다 위의 먹구름과 강한 상승기류"],
        "tips": "요령",
        "tips_list": ["중간 각도(25~35도)에 게이지를 가득 채우는 것부터 시작해 보세요. 뒷바람이 부는 날에는 낮은 각도가 더 멀리 가기도 해요.",
                      "넓은 날개와 가벼운 종이는 오래 떠 있게 해 줘서 어떤 비행에도 도움이 돼요.",
                      "튼튼한 접기가 있으면 나무나 건물에 부딪혀도 튕겨 나와 계속 날 수 있어요. 도시 구역에서 특히 쓸모 있어요.",
                      "하늘은 같은 날이면 모두에게 같고, 자정에 바뀌어요. 오늘의 바람과 목표는 버튼 아래에 나와요."],
        "about": "이 버전에 대해",
        "about_body": ["Android 게임 Updraft: Paper Plane Launch를 앱처럼 비행기 뒤에서 보는 시점으로 옮긴 브라우저 버전이에요. 한 번 던지면 조종할 수 없고 바람이 나머지를 "
                       "결정한다는 규칙은 같아요. 코인, 업그레이드, 최고 기록은 이 브라우저에만 저장돼요.",
                       "앱에는 매일 출석 보상과 일일 미션, 발사 전 스킬, 앱만의 다섯 구역 월드가 더 있어요."],
        "app_link": "Android 앱 소개 보기",
    },
}


for _u in UD_TEXT.values():
    _u["app"] = "updraft"
    _u["sections"] = [(_u["how"], _u["how_steps"], "ol"), (_u["zones"], _u["zones_list"], "ul"), (_u["tips"], _u["tips_list"], "ul")]

HR_TEXT = {
    "en": {
        "title": "Hilltop Roll",
        "page_title": "Hilltop Roll: Play Free in Your Browser",  # <title>; the app page is called just "Hilltop Roll"
        "app": "hilltop-roll",
        "lead": "A ball rolls down an endless road in the sky. Steer it through zigzags, tilted roads and forks, and land in the middle of the road for a PERFECT boost.",
        "description": "Play Hilltop Roll free in your browser: a ball rolls down an endless floating road, seen from behind. Steer it "
                       "through zigzag roads, tilted roads and forks, fly over the gaps from the ramps, and land in the middle of the "
                       "road for PERFECT boosts and combos.",
        "noscript": "This game needs JavaScript.",
        "sections": [
            ("How to play", ["Press Start (or tap the game). The camera follows the ball from behind as it rolls down the road on its own.",
                             "Steer to stay on the road: drag sideways on the game, or use the arrow keys (or A and D).",
                             "The road zigzags, tilts to one side and splits around holes. Follow its turns, lean against the tilt and pick a lane at each fork.",
                             "The ball flies off the hilltops by itself, and the ramps with a red lip throw it across the gaps. "
                             "Line it up with the road before it comes down.",
                             "Land in the middle of the road (or of your lane at a fork) for a PERFECT boost; chain them to build a combo.",
                             "The road speeds up every few seconds. Roll off the edge or fall into a gap and the run is over."], "ol"),
            ("Tips", ["Short, small moves steer best. Look ahead and start turning before the road does.",
                      "On a tilted road the ball slides toward the low side, so keep steering against it.",
                      "In the air you can still steer a little: use it to line up a PERFECT landing.",
                      "A PERFECT landing adds speed, and a longer combo adds more. Landing near the edge costs speed.",
                      "Sound effects are short tones; switch them off with the Sound button under the game."], "ul"),
        ],
        "about": "About this version",
        "about_body": ["This is a browser take on our Android game Hilltop Roll, seen from behind the ball like the app. Here the ball "
                       "rolls and jumps on its own and you only steer it, so the game plays well with a mouse, the keyboard or one finger. "
                       "Your best distance is saved in this browser only.",
                       "The Android app is the full game: you also hold to roll heavy and let go to fly, with music and its own worlds."],
        "app_link": "About the Android app",
    },
    "ko": {
        "title": "Hilltop Roll",
        "page_title": "Hilltop Roll 브라우저 게임: 설치 없이 바로 하기",
        "app": "hilltop-roll",
        "lead": "하늘 위 끝없는 길을 굴러가는 공을 조종하세요. 지그재그 길, 기울어진 길, 갈림길을 지나 길 한가운데에 착지하면 PERFECT 가속!",
        "description": "브라우저에서 무료로 즐기는 Hilltop Roll: 공 뒤에서 따라가는 시점으로 하늘 위 끝없는 길을 굴러가요. 지그재그 길, "
                       "기울어진 길, 갈림길을 조종하고, 점프대로 낭떠러지를 건너 길 한가운데에 착지해 PERFECT 가속과 콤보를 쌓아 보세요.",
        "noscript": "이 게임은 자바스크립트가 필요해요.",
        "sections": [
            ("하는 방법", ["시작하기를 누르거나 게임 화면을 누르세요. 공이 저절로 굴러가고, 카메라가 공 뒤를 따라가요.",
                       "길 위에 남도록 조종하세요. 게임 화면을 옆으로 드래그하거나 방향키(또는 A, D)를 쓰면 돼요.",
                       "길은 지그재그로 휘고, 한쪽으로 기울고, 구멍을 사이에 두고 갈라져요. 길을 따라가고, 기울어진 반대쪽으로 버티고, "
                       "갈림길에서는 한쪽 길을 고르세요.",
                       "공은 언덕 꼭대기에서 저절로 날아오르고, 끝이 빨간 점프대는 공을 낭떠러지 건너편으로 던져 줘요. 내려오기 전에 길에 맞춰 두세요.",
                       "길 한가운데(갈림길에서는 고른 길의 가운데)에 착지하면 PERFECT 가속을 받아요. 연속으로 성공하면 콤보가 쌓여요.",
                       "몇 초마다 길이 빨라져요. 길 밖으로 굴러떨어지거나 낭떠러지에 빠지면 게임이 끝나요."], "ol"),
            ("요령", ["짧고 작게 움직여야 잘 조종돼요. 앞을 보고 길이 꺾이기 전에 미리 움직이세요.",
                     "기울어진 길에서는 공이 낮은 쪽으로 미끄러지니 반대쪽으로 계속 버티세요.",
                     "공중에서도 조금은 조종할 수 있어요. PERFECT 착지를 노려 보세요.",
                     "PERFECT 착지는 속도를 올려 주고, 콤보가 길수록 더 빨라져요. 가장자리에 착지하면 속도가 줄어요.",
                     "효과음은 짧은 소리예요. 게임 아래 소리 버튼으로 끌 수 있어요."], "ul"),
        ],
        "about": "이 버전에 대해",
        "about_body": ["Android 게임 Hilltop Roll을 앱처럼 공 뒤에서 보는 시점으로 옮긴 브라우저 버전이에요. 여기서는 공이 저절로 구르고 "
                       "날아올라서 조종만 하면 돼요. 그래서 마우스, 키보드, 손가락 하나로 편하게 할 수 있어요. 최고 기록은 이 브라우저에만 저장돼요.",
                       "Android 앱은 누르면 무겁게, 떼면 날아오르는 조작까지 있고 음악과 앱만의 월드가 있는 완전한 게임이에요."],
        "app_link": "Android 앱 소개 보기",
    },
}


PS_TEXT = {
    "en": {
        "title": "Pass or Splash",
        "page_title": "Pass or Splash: Play Free in Your Browser",  # <title>; the app page is called just "Pass or Splash"
        "app": "pass-or-splash",
        "lead": "A wall full of holes is rushing toward you. Read the puzzle and slide in front of the right answer. Wrong hole? Splash!",
        "description": "Play Pass or Splash free in your browser: solve sums, find the biggest number, match shapes, count dots and "
                       "follow the shuffling cups, then slide your buddy in front of the right hole before the wall arrives. "
                       "30 stages in five worlds, each with its own silly splash.",
        "noscript": "This game needs JavaScript.",
        "sections": [
            ("How to play", ["Pick a stage. A wall with three or four holes starts far away and comes closer.",
                             "Read the puzzle at the top: each hole shows a possible answer.",
                             "Drag your buddy, tap a hole, or use the ← → keys (or 1 to 4) to stand in front of the right hole.",
                             "When the wall arrives, the right hole lets you pass. The wrong one pushes you in: splash!",
                             "Each stage has 6 walls and 3 tries. Pass with no mistakes for 3 stars; clearing a stage opens the next one."], "ol"),
            ("Five worlds", ["Pool: adding, taking away and counting dots.",
                             "Mud: bigger sums, and the biggest or smallest number.",
                             "Cream: times tables, matching shapes and three-digit numbers.",
                             "Ball pit: order of operations (multiply first!), shapes and counting.",
                             "Springs: follow the star as the cups shuffle, plus everything you've learned."], "ul"),
            ("Tips", ["Move early: the wall gets faster in later stages and worlds.",
                      "In order-of-operations walls, one hole always shows the answer you'd get by adding first. Don't fall for it.",
                      "For the cups, watch the cup with the star, not the star itself: it's hidden once the shuffling starts."], "ul"),
        ],
        "about": "About this version",
        "about_body": ["This is a browser take on our Android game Pass or Splash: the same rushing walls, puzzles and splashes, in 30 stages. "
                       "Your stars are saved in this browser only.",
                       "The Android app has 100 stages, more puzzle types and its own silly penalties in each world."],
        "app_link": "About the Android app",
    },
    "ko": {
        "title": "Pass or Splash",
        "page_title": "Pass or Splash 브라우저 게임: 설치 없이 바로 하기",
        "app": "pass-or-splash",
        "lead": "구멍 뚫린 벽이 다가와요. 문제를 읽고 정답 구멍 앞으로 이동하세요. 틀리면 풍덩!",
        "description": "브라우저에서 무료로 즐기는 Pass or Splash: 계산하고, 가장 큰 수를 찾고, 같은 도형을 고르고, 점을 세고, "
                       "섞이는 컵을 따라간 뒤 벽이 닥치기 전에 정답 구멍 앞으로 이동하세요. 5개 월드, 30개 스테이지.",
        "noscript": "이 게임은 자바스크립트가 필요해요.",
        "sections": [
            ("하는 방법", ["스테이지를 고르세요. 구멍이 3~4개 뚫린 벽이 멀리서 다가와요.",
                       "위쪽 문제를 읽으세요. 구멍마다 답이 하나씩 적혀 있어요.",
                       "캐릭터를 드래그하거나 구멍을 누르거나 ← → 키(또는 1~4)로 정답 구멍 앞에 서세요.",
                       "벽이 도착했을 때 정답 구멍이면 통과, 틀린 구멍이면 벽에 밀려 풍덩!",
                       "스테이지마다 벽 6개, 기회 3번이에요. 실수 없이 통과하면 별 3개, 클리어하면 다음 스테이지가 열려요."], "ol"),
            ("다섯 월드", ["수영장: 덧셈, 뺄셈, 점 세기",
                        "진흙탕: 더 큰 수의 계산, 가장 큰 수·작은 수",
                        "크림: 곱셈, 같은 도형 찾기, 세 자리 수",
                        "볼풀: 혼합 계산(곱셈 먼저!), 도형, 점 세기",
                        "스프링: 섞이는 컵 따라가기와 지금까지 배운 모든 문제"], "ul"),
            ("요령", ["일찍 움직이세요. 뒤 스테이지와 월드일수록 벽이 빨라져요.",
                     "혼합 계산 벽에는 덧셈을 먼저 한 오답이 꼭 하나 있어요. 속지 마세요.",
                     "컵 문제는 별이 아니라 별이 든 컵을 눈으로 쫓으세요. 섞이기 시작하면 별이 숨어요."], "ul"),
        ],
        "about": "이 버전에 대해",
        "about_body": ["Android 게임 Pass or Splash를 브라우저로 옮긴 버전이에요. 다가오는 벽, 문제, 풍덩 벌칙은 같고 스테이지는 30개예요. "
                       "별 기록은 이 브라우저에만 저장돼요.",
                       "Android 앱에는 100개 스테이지와 더 많은 문제 유형, 월드마다 다른 웃긴 벌칙이 있어요."],
        "app_link": "Android 앱 소개 보기",
    },
}


PM_TEXT = {
    "en": {
        "title": "Pin the Map",
        "lead": "A capital, a city or a landmark appears: drop your pin where you think it is on the world map. The closer you get, the more points you score.",
        "description": "Play Pin the Map free in your browser: find capitals, big cities and famous landmarks on a world map, see how "
                       "many kilometers off you were and learn a short fact about each place. Five new places every day, plus "
                       "practice sets by region.",
        "noscript": "This game needs JavaScript.",
        "sections": [
            ("How to play", ["A place appears at the top: a capital, a big city or a famous landmark, with the country it's in.",
                             "Tap or click the world map to drop your pin. Drag to move around, and pinch, scroll or use + and − to zoom in for a closer guess.",
                             "Press \"Pin it here\". The map shows the real spot, how many kilometers off you were and a short fact about the place.",
                             "Each place is worth up to 1,000 points: within 25 km scores the full 1,000, and the score drops the farther away you are."], "ol"),
            ("Today's challenge and practice", ["Today's challenge has five places, the same for everyone, and a new set arrives at midnight.",
                                                "It always mixes two capitals, a big city and two landmarks. Play every day to build a streak, then copy your result to share it.",
                                                "Practice gives you sets of ten: capitals of the whole world or of one region, big cities or landmarks. Your best score in each is saved."], "ul"),
            ("Tips", ["The country name is a big clue: find the country first, then zoom in.",
                      "Many capitals sit on a coast or a big river; landmarks can be far from any city.",
                      "On a keyboard, focus the map and use the arrow keys to move the pin, + and − to zoom and Enter to confirm."], "ul"),
        ],
        "about": "About Pin the Map",
        "about_body": ["Pin the Map is a geography game made for this site. It uses the same list of countries and capitals as our "
                       "Flag Quiz and Capital Quiz, plus 49 big cities and 50 landmarks from every continent, each with a short note. "
                       "Your streak and best scores are saved in this browser only.",
                       "The world map comes from Natural Earth (public domain), and the coordinates of capitals and cities from "
                       "GeoNames (CC BY 4.0). Distances are measured along the Earth's surface."],
    },
    "ko": {
        "title": "지도 핀 꽂기",
        "lead": "수도, 도시, 명소의 이름이 나오면 세계 지도에서 그곳이라고 생각하는 자리에 핀을 꽂으세요. 가까울수록 점수가 높아요.",
        "description": "브라우저에서 무료로 즐기는 지도 핀 꽂기: 세계 지도에서 수도, 큰 도시, 유명한 명소를 찾아 핀을 꽂고, 몇 km "
                       "차이였는지와 장소마다 짧은 이야기를 확인해 보세요. 매일 새로운 다섯 곳과 지역별 연습 문제가 있어요.",
        "noscript": "이 게임은 자바스크립트가 필요해요.",
        "sections": [
            ("하는 방법", ["위쪽에 장소가 나와요. 수도, 큰 도시, 유명한 명소 중 하나이고, 어느 나라에 있는지도 함께 나와요.",
                       "세계 지도를 누르거나 클릭해 핀을 꽂으세요. 끌어서 지도를 움직이고, 두 손가락이나 마우스 휠, + −로 확대하면 더 정확하게 꽂을 수 있어요.",
                       "\"여기로 정하기\"를 누르면 실제 위치, 몇 km 차이였는지, 그 장소의 짧은 이야기가 나와요.",
                       "장소마다 최대 1,000점이에요. 25km 안이면 1,000점을 모두 받고, 멀어질수록 점수가 줄어요."], "ol"),
            ("오늘의 도전과 연습", ["오늘의 도전은 다섯 곳이고, 같은 날에는 모두에게 같으며 자정에 바뀌어요.",
                              "수도 두 곳, 큰 도시 한 곳, 명소 두 곳이 섞여 나와요. 날마다 하면 연속 기록이 쌓이고, 결과를 복사해 공유할 수 있어요.",
                              "연습은 10문제씩이에요. 전 세계나 지역별 수도, 큰 도시, 명소 중에서 골라요. 모드마다 최고 점수가 저장돼요."], "ul"),
            ("요령", ["나라 이름이 큰 힌트예요. 먼저 나라를 찾고 확대해 보세요.",
                     "수도는 바닷가나 큰 강가에 있는 경우가 많고, 명소는 도시에서 멀리 떨어져 있기도 해요.",
                     "키보드에서는 지도를 선택한 뒤 방향키로 핀을 옮기고, + −로 확대·축소하고, Enter로 정해요."], "ul"),
        ],
        "about": "지도 핀 꽂기 소개",
        "about_body": ["지도 핀 꽂기는 이 사이트를 위해 만든 지리 게임이에요. 국기 퀴즈, 수도 퀴즈와 같은 나라·수도 목록에 "
                       "대륙마다 고른 큰 도시 49곳과 명소 50곳을 더했고, 장소마다 짧은 설명이 있어요. 연속 기록과 최고 점수는 이 브라우저에만 저장돼요.",
                       "세계 지도는 Natural Earth(퍼블릭 도메인), 수도와 도시의 좌표는 GeoNames(CC BY 4.0) 자료를 썼어요. "
                       "거리는 지구 표면을 따라 잰 거리예요."],
    },
}


LN_TEXT = {
    "en": {
        "title": "Lantern Lights",
        "lead": "Turn the tiles so the light from the flame reaches every lantern. A new puzzle every day.",
        "description": "Play Lantern Lights free in your browser: a daily puzzle where you turn path tiles so the light from the "
                       "flame reaches every lantern, plus unlimited practice puzzles in three sizes. Keep your streak going.",
        "noscript": "This puzzle needs JavaScript.",
        "sections": [
            ("How to play", ["Each tile holds a piece of path: an end, a straight, a corner, a three-way or a crossing.",
                             "Click or tap a tile to turn it a quarter turn. (Right-click, or hold Shift, to turn it back.)",
                             "The flame in the middle sends out light. Any path connected to it glows.",
                             "Connect every tile so that no path ends in the dark and every lantern is lit."], "ol"),
            ("Today's puzzle and practice", ["Today's puzzle is a 6 × 6 board, the same for everyone, and a new one arrives at midnight.",
                                              "Solve it on consecutive days to build a streak, and copy your time to share it.",
                                              "Practice gives you as many puzzles as you like, in 5 × 5, 6 × 6 and 7 × 7."], "ul"),
            ("Tips", ["Start at the edges: a path can never point off the board, so edge and corner tiles often have only one way to turn.",
                      "Lanterns are dead ends: they connect to exactly one neighbor.",
                      "Paths never form a loop, so if two tiles would close a circle, one of them is turned the wrong way.",
                      "On a keyboard, use the arrow keys to move between tiles and Enter or Space to turn them."], "ul"),
        ],
        "about": "About Lantern Lights",
        "about_body": ["Lantern Lights is a small logic puzzle made for this site. Every board is a single network of paths with no loops, "
                       "so there is always a way to light every lantern. Your streak and best times are saved in this browser only."],
    },
    "ko": {
        "title": "랜턴 잇기",
        "lead": "칸을 돌려 불씨의 빛이 모든 랜턴에 닿게 하세요. 매일 새 퍼즐이 나와요.",
        "description": "브라우저에서 무료로 즐기는 랜턴 잇기: 길 조각을 돌려 가운데 불씨의 빛이 모든 랜턴에 닿게 하는 매일의 퍼즐과, "
                       "세 가지 크기의 연습 퍼즐이 있어요. 매일 풀어 연속 기록을 이어 가 보세요.",
        "noscript": "이 퍼즐은 자바스크립트가 필요해요.",
        "sections": [
            ("하는 방법", ["각 칸에는 길 조각이 있어요. 끝, 직선, 꺾인 길, 세 갈래 길, 네 갈래 길이 있어요.",
                       "칸을 누르면 90도 돌아가요. 마우스 오른쪽 버튼이나 Shift를 누르고 돌리면 반대로 돌아요.",
                       "가운데 불씨에서 빛이 나와요. 불씨와 이어진 길은 노랗게 빛나요.",
                       "모든 칸을 이어서 끊긴 길 없이 모든 랜턴에 불을 켜면 성공이에요."], "ol"),
            ("오늘의 퍼즐과 연습", ["오늘의 퍼즐은 6 × 6 크기이고, 같은 날에는 모두에게 같으며 자정에 바뀌어요.",
                              "날마다 풀면 연속 기록이 쌓이고, 기록 시간을 복사해 공유할 수 있어요.",
                              "연습 모드에서는 5 × 5, 6 × 6, 7 × 7 퍼즐을 원하는 만큼 풀 수 있어요."], "ul"),
            ("요령", ["가장자리부터 시작하세요. 길은 판 밖을 향할 수 없어서, 가장자리와 모서리 칸은 돌릴 방법이 하나뿐인 경우가 많아요.",
                     "랜턴은 막다른 끝이에요. 이웃 칸 하나와만 이어져요.",
                     "길은 고리를 만들지 않아요. 두 칸이 원을 닫게 된다면 그중 하나가 잘못 돌아간 거예요.",
                     "키보드에서는 방향키로 칸을 옮기고 Enter나 스페이스로 돌릴 수 있어요."], "ul"),
        ],
        "about": "랜턴 잇기 소개",
        "about_body": ["랜턴 잇기는 이 사이트를 위해 만든 작은 논리 퍼즐이에요. 모든 판은 고리 없이 하나로 이어진 길이라서, "
                       "언제나 모든 랜턴에 불을 켤 방법이 있어요. 연속 기록과 최고 기록은 이 브라우저에만 저장돼요."],
    },
}


def canvas_game(slug, src_name, files, text, p):
    """A canvas browser game as a site page in each language: copies its script and styles from _src/<src_name>/ to
    play/<slug>/ and wraps them in the site template. p is the CSS prefix of its elements (ud, hr)."""
    src, out = os.path.join(ROOT, "_src", src_name), os.path.join(ROOT, "play", slug)
    os.makedirs(out, exist_ok=True)
    ver = {}
    for f in files:
        content = open(os.path.join(src, f), encoding="utf-8").read()
        with open(os.path.join(out, f), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        ver[f] = hashlib.sha1(content.encode("utf-8")).hexdigest()[:10]
    css = next(f for f in files if f.endswith(".css"))
    urls = []
    for lang in LANGS:
        t, u = UI[lang], text[lang]
        game_url = url(lang, f"play/{slug}/")
        li = lambda items: "".join(f"<li>{e(x)}</li>" for x in items)  # noqa: E731
        more = (f'<section class="section container {p}-wrap"><div class="section-head"><h2>{e(t["play_more"])}</h2>'
                f'<a href="{url(lang, "play/")}">{e(t["play_all"])} →</a></div>'
                f'<div class="games">{web_game_cards(lang, exclude=slug, details=False)}</div></section>')
        sections = "".join(f'<div class="card"><h2>{e(h)}</h2><{tag}>{li(items)}</{tag}></div>' for h, items, tag in u["sections"])
        body = f"""<div class="{p}">
<section class="container {p}-wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{url(lang, 'play/')}">{e(t['play_title'])}</a><span aria-hidden="true">›</span><span>{e(u['title'])}</span></nav>
  <h1 class="page-title">{e(u['title'])}</h1>
  <p class="page-lead">{e(u['lead'])}</p>
  <div id="{p}-app" class="{p}-app"><div class="card"><noscript><p>{e(u['noscript'])}</p></noscript></div></div>
  <div class="{p}-static" id="{p}-static">
    {sections}
    <section class="card"><h2>{e(u['about'])}</h2>{''.join(f'<p>{e(x)}</p>' for x in u['about_body'])}
      {f'<p><a href="{url(lang, "games/" + u["app"] + "/")}">{e(u["app_link"])} →</a></p>' if u.get('app') else ''}</section>
  </div>
</section>
<div id="live" aria-live="polite" aria-atomic="true" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)"></div>
</div>
{more}"""
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": u["title"], "url": STUDIO["domain"] + game_url,
              "description": u["description"], "applicationCategory": "GameApplication", "operatingSystem": "Any",
              "inLanguage": lang, "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
              "publisher": {"@type": "Organization", "name": STUDIO["name"], "url": STUDIO["domain"] + "/"}}
        data = "".join(f'<script src="/play/{slug}/{f}?v={ver[f]}" defer></script>' for f in files if f.endswith(".js") and f != "app.js")
        head = (f'<link rel="stylesheet" href="/play/{slug}/{css}?v={ver[css]}">' + data +  # data scripts run before app.js
                f'<script src="/play/{slug}/app.js?v={ver["app.js"]}" defer></script>' + ld_json(ld)
                + breadcrumbs(lang, [(t["play_title"], url(lang, "play/")), (u["title"], None)])[1])
        page(lang, f"play/{slug}/", u.get("page_title", u["title"]), u["description"], body, active="play", head_extra=head)
        urls.append(game_url)
    return urls


def build_updraft():
    """The Updraft browser game (see canvas_game)."""
    return canvas_game("updraft", "updraft", ("app.js", "updraft.css"), UD_TEXT, "ud")


def build_pass_or_splash():
    """The Pass or Splash browser game (see canvas_game)."""
    return canvas_game("pass-or-splash", "pass-or-splash", ("app.js", "ps.css"), PS_TEXT, "ps")


def build_pin_the_map():
    """Pin the Map, a geography game made for the site (see canvas_game). data.js is generated by _src/mappin/make_data.mjs."""
    return canvas_game("pin-the-map", "mappin", ("data.js", "app.js", "pm.css"), PM_TEXT, "pm")


def build_lantern():
    """Lantern Lights, a puzzle game made for the site (see canvas_game)."""
    return canvas_game("lantern-lights", "lantern", ("app.js", "ln.css"), LN_TEXT, "ln")


def build_hilltop():
    """The Hilltop Roll browser game (see canvas_game)."""
    return canvas_game("hilltop-roll", "hilltop", ("app.js", "hilltop.css"), HR_TEXT, "hr")


def build_404():
    t = UI["en"]
    body = f"""<section class="container" style="text-align:center"><h1 class="page-title">{e(t['not_found_title'])}</h1>
<p class="page-lead">{e(t['not_found_text'])} / {e(UI['ko']['not_found_text'])}</p>
<p style="margin-top:22px"><a class="btn light" href="/">{e(t['back_home'])}</a> <a class="btn light" href="/ko/">{e(UI['ko']['back_home'])}</a></p></section>
<section class="section container"><div class="section-head"><h2>{e(t['not_found_try'])} · {e(UI['ko']['not_found_try'])}</h2></div>
<div class="guide-list">
  <a class="card guide-card" href="/play/"><span class="title">{e(t['play_title'])}</span><span class="desc">{e(t['not_found_play'])}</span></a>
  <a class="card guide-card" href="/learn/"><span class="title">{e(t['nav_learn'])}</span><span class="desc">{e(t['not_found_learn'])}</span></a>
  <a class="card guide-card" href="/ko/history/" lang="ko"><span class="title">{e(UI['ko']['history_title'])}</span><span class="desc">{e(UI['ko']['not_found_history'])}</span></a>
  <a class="card guide-card" href="/ko/play/" lang="ko"><span class="title">{e(UI['ko']['play_title'])}</span><span class="desc">{e(UI['ko']['not_found_play'])}</span></a>
</div></section>"""
    page("en", "404.html", t["not_found_title"], t["not_found_text"], body, translated=False)


POLICY_START, POLICY_END = "<!-- policy:start -->", "<!-- policy:end -->"


def build_privacy(lang):
    """The policy text between the policy markers is edited by hand (privacy.html for English,
    ko/privacy/index.html for Korean); everything around it (header, footer, game list) is regenerated."""
    t = UI[lang]
    out_path = "privacy.html" if lang == "en" else "privacy/"
    path = os.path.join(ROOT, privacy_url(lang).lstrip("/") + ("index.html" if lang != "en" else ""))
    m = re.search(re.escape(POLICY_START) + r"(.*?)" + re.escape(POLICY_END),
                  open(path, encoding="utf-8").read(), re.S)
    if not m:
        sys.exit(f"{path} has no {POLICY_START} ... {POLICY_END} section")
    cards = "\n".join(game_card(lang, g) for g in GAMES)
    body = f"""<section class="container"><h1 class="page-title">{e(t['privacy'])}</h1></section>
<section class="section container"><div class="card policy">{POLICY_START}{m.group(1)}{POLICY_END}</div></section>
<section class="section container">
  <div class="section-head"><h2>{e(t['games_title'])}</h2><p>{e(t['games_lead'])}</p></div>
  <div class="games">
{cards}
  </div>
</section>"""
    page(lang, out_path, t["privacy"], t["privacy_desc"], body, translated=False, show_updated=False,
         head_extra=KORPASS_STYLE)


# Subheadings and right-to-left text (Arabic), only used by the KorPass texts.
KORPASS_STYLE = """<style>
.korpass h3 { font-size: 16px; margin: 18px 0 8px; }
.korpass ol { color: var(--navy-soft); padding-left: 22px; margin-bottom: 10px; }
.korpass ul { margin-bottom: 10px; }
.korpass[dir="rtl"] h2 { padding: 0 12px 0 0; border-left: 0; border-right: 4px solid var(--coral); }
.korpass[dir="rtl"] ul, .korpass[dir="rtl"] ol { padding: 0 22px 0 0; }
</style>"""


def build_korpass_delete():
    """/korpass/delete-account/: how to delete a KorPass account, the page Google Play asks for. One page in every
    language of the app and Korean; the text is _src/korpass/delete-account.html. Not in the sitemap."""
    text = open(os.path.join(ROOT, "_src", "korpass", "delete-account.html"), encoding="utf-8").read()
    body = f"""<section class="container"><h1 class="page-title">Delete your KorPass account</h1></section>
<section class="section container"><div class="card policy">
{text}<p style="margin-top:26px"><a href="/privacy.html#korpass-en">{e(UI['en']['privacy'])}</a> · <a href="/ko/privacy/#korpass" lang="ko">{e(UI['ko']['privacy'])}</a></p>
</div></section>"""
    page("en", "korpass/delete-account/", "Delete your KorPass account",
         "How to delete your KorPass account and the data kept with it, in the app or by email.", body,
         translated=False, show_updated=False, head_extra=KORPASS_STYLE)


def build_go(g):
    """/go/<slug>/ forwards a scanned QR code to Google Play, tagged utm_medium=qr. Not in the sitemap."""
    target = play_url(g, "qr")
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{e(g['en']['name'])} – Google Play</title>
<meta http-equiv="refresh" content="0; url={e(target)}">
<link rel="canonical" href="{STUDIO['domain']}{url('en', f"games/{g['slug']}/")}">
</head>
<body>
<p><a href="{e(target)}">{e(g['en']['name'])} on Google Play</a></p>
<script>location.replace({json.dumps(target)})</script>
</body>
</html>
"""
    out = os.path.join(ROOT, "go", g["slug"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)


LASTMOD_FILE = os.path.join(os.path.dirname(__file__), "lastmod.json")


def page_fingerprint(u):
    """A hash of a built page, ignoring what changes on every page at once (the stylesheet version and the
    footer's site-wide "Last updated" date), so only real content changes give a page a new lastmod."""
    path = os.path.join(ROOT, u.lstrip("/"))
    if u.endswith("/"):
        path = os.path.join(path, "index.html")
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"site\.css\?v=[0-9a-f]+", "site.css", text)
    text = re.sub(r'<p class="updated">[^<]*<time datetime="[^"]*">[^<]*</time></p>', "", text)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def build_sitemap(urls):
    """Each URL gets a lastmod: the build date when its page content changed, otherwise the date already
    recorded in _src/lastmod.json (commit that file along with the site)."""
    old = json.load(open(LASTMOD_FILE, encoding="utf-8")) if os.path.exists(LASTMOD_FILE) else {}
    today = TODAY
    record = {}
    for u in urls:
        fp = page_fingerprint(u)
        prev = old.get(u)
        record[u] = prev if prev and prev["hash"] == fp else {"hash": fp, "date": today}
    with open(LASTMOD_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=1, sort_keys=True)
        f.write("\n")
    entries = "".join(f"<url><loc>{STUDIO['domain']}{u}</loc><lastmod>{record[u]['date']}</lastmod></url>" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {STUDIO['domain']}/sitemap.xml\n")
    return max(r["date"] for r in record.values())


def main():
    urls = []
    for lang in LANGS:
        build_home(lang)
        urls.append(url(lang))
        for g in GAMES:
            build_game(lang, g)
            urls.append(url(lang, f"games/{g['slug']}/"))
        for fn, path in [(build_play, "play/"), (build_news, "news/"), (build_about, "about/"), (build_support, "support/"),
                         (build_terms, "terms/")]:
            extra = fn(lang)
            urls.append(url(lang, path))
            if isinstance(extra, list):
                urls += extra
    urls += [g["web"] for g in GAMES if g.get("web", "").startswith("/play/")]
    urls += build_timeline()
    urls += build_hangul_quiz()
    urls += build_updraft()
    urls += build_hilltop()
    urls += build_pass_or_splash()
    urls += build_lantern()
    urls += build_pin_the_map()
    for g in WEB_GAMES:
        if not g.get("site_page"):  # games with their own pages; site-page games are added by their builder
            urls += [f"/play/{g['slug']}/"] + [f"/play/{g['slug']}/{p}" for p in g.get("pages", [])]
            if g.get("ko_page"):  # Korean copies written by _src/webgames/build.mjs
                urls += [f"/ko/play/{g['slug']}/"] + [f"/ko/play/{g['slug']}/{p}" for p in g.get("pages", [])]
    build_learn()
    urls += build_history()
    urls += build_japanese()
    urls += build_kana_quiz()
    urls += build_travel_quiz()
    copy_stroke_files()
    copy_ja_audio()
    urls += ["/learn/"] + [f"/learn/{a['slug']}/" for a in ARTICLES]
    build_404()
    for lang in LANGS:
        build_privacy(lang)
    build_korpass_delete()
    for g in GAMES:
        build_go(g)
    urls += [privacy_url(lang) for lang in LANGS]
    stamp_updated(build_sitemap(urls))
    print(f"built {len(urls) - 1} pages + 404, sitemap, robots")


main()
