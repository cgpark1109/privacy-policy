"""Makes _src/japanese/stroke-data.js: stroke order data for every hiragana and katakana (and ー), taken from KanjiVG
(https://kanjivg.tagaini.net, by Ulrich Apel and contributors, CC BY-SA 3.0). The data file keeps that license.

    python _src/japanese/make_strokes.py            # download from GitHub
    python _src/japanese/make_strokes.py DIR        # or read 0xxxx.svg files from a local KanjiVG checkout

Each character becomes {"p": [stroke path, ...], "n": [[x, y], ...]} in KanjiVG's 109×109 box: the strokes in writing
order and where to draw each stroke's number.
"""
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{}"
CHARS = [chr(c) for c in list(range(0x3041, 0x3097)) + list(range(0x30A1, 0x30FB)) + [0x30FC]]


def svg_for(ch, folder):
    name = f"{ord(ch):05x}.svg"
    if folder:
        return open(os.path.join(folder, name), encoding="utf-8").read()
    with urllib.request.urlopen(URL.format(name), timeout=30) as r:
        return r.read().decode("utf-8")


def parse(svg):
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', svg)
    nums = [(float(x), float(y)) for x, y in re.findall(r'<text transform="matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)">\d+</text>', svg)]
    if len(nums) != len(paths):
        raise ValueError("stroke numbers and paths differ")
    return {"p": [re.sub(r"\s+", " ", d).strip() for d in paths], "n": [[round(x, 1), round(y, 1)] for x, y in nums]}


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else None
    data = {ch: parse(svg_for(ch, folder)) for ch in CHARS}
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    out = os.path.join(HERE, "stroke-data.js")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* Kana stroke order data from KanjiVG (https://kanjivg.tagaini.net), copyright Ulrich Apel and the KanjiVG\n"
                "   contributors, licensed under CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). This file is\n"
                "   shared under the same license. Made by _src/japanese/make_strokes.py. */\n")
        f.write(f"window.KANA_STROKES={body};\n")
    print(f"{len(data)} characters, {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
