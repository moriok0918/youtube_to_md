#!/usr/bin/env python3
"""Wave youtube-transcript internal API client (prototype, verified 2026-12-31).

POST https://wave.co/api/tools/youtube-transcript
body: {"url": <youtube url>, "lang": <ja|en|original>, "locale": <ja>}
response: {"videoId", "language", "available": [{"lang","name"}],
           "segments": [{"start","duration","text"}]}
No login, cookie, token or CSRF was required in the verification run.
"""
import argparse, json, sys, urllib.request, urllib.error

ENDPOINT = "https://wave.co/api/tools/youtube-transcript"

def fetch_transcript(url: str, lang: str = "ja", locale: str = "ja") -> dict:
    body = json.dumps({"url": url, "lang": lang, "locale": locale}).encode()
    req = urllib.request.Request(
        ENDPOINT, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0",
                 "Origin": "https://wave.co",
                 "Referer": "https://wave.co/ja/tools/youtube-transcript"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def fmt_ts(sec: float) -> str:
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--lang", default="ja")
    ap.add_argument("--locale", default="ja")
    ap.add_argument("--json", action="store_true", help="print raw JSON")
    args = ap.parse_args()
    try:
        data = fetch_transcript(args.url, args.lang, args.locale)
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode()[:300]}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, ensure_ascii=False))
    else:
        for seg in data.get("segments", []):
            print(f"[{fmt_ts(float(seg['start']))}] {seg['text']}")
    print(f"# videoId={data.get('videoId')} language={data.get('language')} "
          f"segments={len(data.get('segments', []))}", file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
