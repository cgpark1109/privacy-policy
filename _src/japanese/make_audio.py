"""Makes the recorded Japanese audio for the Japanese guides (/ko/japanese/), Kana Quiz and Travel Japanese Quiz with Google Cloud
Text-to-Speech, as _src/japanese/audio/<key>.mp3 (key = first 12 hex digits of the SHA-1 of the text, the same as
ja_audio_key() in build.py). Only texts without a file yet are sent, so re-running it costs nothing.

    GOOGLE_TTS_API_KEY=... python _src/japanese/make_audio.py           # make the missing files
    python _src/japanese/make_audio.py --list                           # show what would be made

Then run python _src/build.py: every {{ja:...}} button with a file plays it, the others keep using the browser's
Japanese voice. In a Claude cloud session the key is added by the network proxy, so GOOGLE_TTS_API_KEY can be left out.
"""
import base64
import glob
import hashlib
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio")
VOICE = {"languageCode": "ja-JP", "name": "ja-JP-Neural2-B"}
AUDIO = {"audioEncoding": "MP3", "speakingRate": 0.9}


def key(text):
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12]


def texts():
    found = []
    for path in sorted(glob.glob(os.path.join(HERE, "*.html"))):
        found += re.findall(r"\{\{ja:([^}]+)\}\}", open(path, encoding="utf-8").read())
    found += quiz_texts() + travel_texts()
    seen, out = set(), []
    for t in found:
        t = t.strip()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def quiz_texts():
    """Every kana and word Kana Quiz can ask about (see _src/kana_quiz/app.js)."""
    src = open(os.path.join(HERE, "..", "kana_quiz", "app.js"), encoding="utf-8").read()
    items = re.findall(r"'([぀-ヿー]+)'", src)
    youon = [b + s for b in "きしちにひみりぎじびぴ" for s in "ゃゅょ"]
    return [t for t in items if t not in ("ゃ", "ゅ", "ょ")] + youon


def travel_texts():
    """Every phrase in Travel Japanese Quiz (_src/travel_quiz/data.js), without the furigana."""
    src = open(os.path.join(HERE, "..", "travel_quiz", "data.js"), encoding="utf-8").read()
    return [re.sub(r"\{([^{}|]+)\|[^{}]+\}", r"\1", j) for j in re.findall(r"j: '([^']+)'", src)]


def synthesize(text):
    body = json.dumps({"input": {"text": text}, "voice": VOICE, "audioConfig": AUDIO}).encode("utf-8")
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8",
                                          "X-Goog-Api-Key": os.environ.get("GOOGLE_TTS_API_KEY", "set-by-proxy")})
    with urllib.request.urlopen(req, timeout=60) as r:
        return base64.b64decode(json.load(r)["audioContent"])


def main():
    todo = [t for t in texts() if not os.path.exists(os.path.join(OUT, key(t) + ".mp3"))]
    print(f"{len(todo)} to make, {sum(len(t) for t in todo)} characters")
    if "--list" in sys.argv:
        for t in todo:
            print(key(t), t)
        return
    os.makedirs(OUT, exist_ok=True)
    for i, t in enumerate(todo, 1):
        with open(os.path.join(OUT, key(t) + ".mp3"), "wb") as f:
            f.write(synthesize(t))
        print(f"{i}/{len(todo)} {t}")


if __name__ == "__main__":
    main()
