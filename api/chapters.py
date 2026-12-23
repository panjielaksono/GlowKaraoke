import json
import re
from http.server import BaseHTTPRequestHandler
from os import getenv
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen


def fetch_text(url):
    request = Request(url, headers={"Accept-Language": "en", "User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=7) as response:
        return response.read(8_000_000).decode("utf-8")


def description_chapters(description):
    pattern = r"^[ \t]*\[?((?:\d{1,2}:)?\d{1,3}:[0-5]\d)\]?(?:[ \t]+|(?=[–—-]))(?:[-–—][ \t]*)?(\S[^\r\n]*)"
    chapters = {}
    for timestamp, title in re.findall(pattern, description, re.MULTILINE):
        start = 0
        for part in timestamp.split(":"):
            start = start * 60 + int(part)
        chapters.setdefault(start, title.strip()[:200])
    return chapters


def public_chapters(video_id):
    page = fetch_text("https://www.youtube.com/watch?" + urlencode({"v": video_id, "hl": "en"}))
    decoder = json.JSONDecoder()
    chapters = {}
    for match in re.finditer(r'"chapterRenderer"\s*:\s*(?=\{)', page):
        chapter, _ = decoder.raw_decode(page, match.end())
        title = chapter.get("title", {})
        label = title.get("simpleText") or "".join(run.get("text", "") for run in title.get("runs", []))
        start = chapter.get("timeRangeStartMillis")
        if isinstance(start, int) and start >= 0 and label.strip():
            chapters.setdefault(start / 1000, label.strip()[:200])
    if chapters:
        return chapters
    match = re.search(r'"shortDescription"\s*:\s*(?=")', page)
    if match:
        description, _ = decoder.raw_decode(page, match.end())
        return description_chapters(description)
    return {}


def get_chapters(video_id):
    api_key = getenv("YOUTUBE_API_KEY")
    if api_key:
        query = urlencode({"part": "snippet", "id": video_id, "key": api_key})
        try:
            data = json.loads(fetch_text("https://www.googleapis.com/youtube/v3/videos?" + query))
        except (URLError, OSError, ValueError):
            data = {}
        for item in data.get("items", []):
            chapters = description_chapters(item.get("snippet", {}).get("description", ""))
            if chapters:
                return chapters
    return public_chapters(video_id)


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        video_id = parse_qs(urlsplit(self.path).query).get("v", [""])[0]
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            return self.send_json(400, {"error": "Invalid YouTube video ID."})
        try:
            chapters = get_chapters(video_id)
        except (URLError, OSError, ValueError):
            return self.send_json(502, {"error": "YouTube chapter lookup unavailable."})
        self.send_json(200, {"chapters": [
            {"start": start, "title": chapters[start]} for start in sorted(chapters)[:500]
        ]})

    def send_json(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        if status == 200:
            self.send_header("Cache-Control", "public, max-age=300, s-maxage=3600")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
