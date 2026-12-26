#!/usr/bin/env -S uv run -q --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["youtube-transcript-api>=1.0"]
# ///
"""Print a compact YouTube transcript: title line, then paragraphs prefixed with [m:ss] every ~N seconds.
A long transcript is saved to a file instead, and only the title line and file path are printed.

Usage: yt.py <url-or-id> [--lang en,de] [--every 30] [--out file.txt]
"""
import argparse, json, re, sys, tempfile, urllib.request
from pathlib import Path

from youtube_transcript_api import NoTranscriptFound, YouTubeTranscriptApi

MAX_PRINT_CHARS = 25_000


def video_id(s):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([\w-]{11})", s)
    return m.group(1) if m else s.strip()


def title(vid):
    try:
        u = f"https://www.youtube.com/oembed?format=json&url=https://youtu.be/{vid}"
        d = json.load(urllib.request.urlopen(u, timeout=10))
        return f"{d['title']} — {d['author_name']}"
    except Exception:
        return vid


def ts(s):
    s = int(s)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def base(code):
    return code.split("-")[0]


def fetch(vid, langs):
    api = YouTubeTranscriptApi()
    try:
        fetched = api.fetch(vid, languages=langs)
        return fetched.snippets, ["auto-generated captions"] if fetched.is_generated else []
    except NoTranscriptFound:
        tracks = list(api.list(vid))
    wanted = [base(lang) for lang in [*langs, "en"]]
    source = min(tracks, key=lambda t: wanted.index(base(t.language_code)) if base(t.language_code) in wanted else len(wanted))
    notes = ["auto-generated captions"] if source.is_generated else []
    if base(source.language_code) not in map(base, langs):
        if source.is_translatable:
            return source.translate(langs[0]).fetch().snippets, notes + [f"machine-translated from {source.language_code}"]
        notes.append(f"captions in {source.language_code}")
    return source.fetch().snippets, notes


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--lang", default="en")
    p.add_argument("--every", type=int, default=30)
    p.add_argument("--out")
    a = p.parse_args()

    vid = video_id(a.video)
    snippets, notes = fetch(vid, a.lang.split(","))

    paras, cur, mark, last = [], [], None, ""
    for sn in snippets:
        text = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]|>>", " ", sn.text)).strip()
        if not text or text == last:
            continue
        last = text
        if mark is None or sn.start - mark >= a.every:
            if cur:
                paras.append(f"[{ts(mark)}] " + " ".join(cur))
            cur, mark = [], sn.start
        cur.append(text)
    if cur:
        paras.append(f"[{ts(mark)}] " + " ".join(cur))

    body = "\n".join(paras)
    details = ", ".join([f"https://youtu.be/{vid}", f"{len(body.split())} words", *notes])
    header = f"# {title(vid)} ({details})\n"
    out = f"{header}{body}\n"
    path = a.out
    if not path and len(out) > MAX_PRINT_CHARS:
        with tempfile.NamedTemporaryFile(prefix=f"yt-{vid}-", suffix=".txt", delete=False) as f:
            path = f.name
    if path:
        Path(path).write_text(out, encoding="utf-8")
    if len(out) > MAX_PRINT_CHARS:
        sys.stdout.write(f"{header}Too long to print. Read the whole file before writing: {Path(path).resolve()}\n")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        reason = str(getattr(e, "cause", e)).strip().splitlines()
        line = reason[0] if reason else type(e).__name__
        if line.endswith(":"):
            line = line.rsplit(". ", 1)[0] + "."
        sys.exit(f"yt.py: {line}")
