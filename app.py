import json, os, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "daily-ai-brief/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def brief():
    items = []
    try:
        q = urllib.parse.quote("AI OR LLM OR agent")
        data = fetch(f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage=15")
        for h in data.get("hits", []):
            items.append({"title": h.get("title"), "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}", "points": h.get("points"), "source": "Hacker News"})
    except Exception as e:
        items.append({"title": f"HN fetch failed: {e}", "url": "", "source": "error"})
    try:
        data = fetch("https://api.github.com/search/repositories?q=topic:ai-agent+stars:>500&sort=updated&order=desc&per_page=10")
        for r in data.get("items", []):
            items.append({"title": r.get("full_name") + " - " + (r.get("description") or ""), "url": r.get("html_url"), "points": r.get("stargazers_count"), "source": "GitHub skills/tools"})
    except Exception as e:
        items.append({"title": f"GitHub fetch failed: {e}", "url": "", "source": "error"})
    return {"generated_at": datetime.now(timezone.utc).isoformat(), "topic": "Daily AI news + skills/tools", "items": items}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/health"):
            self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(b"ok"); return
        data = brief()
        if self.path.startswith("/api"):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers(); self.wfile.write(body); return
        rows = "".join(f'<li>[{i["source"]}] <a href="{i["url"]}">{i["title"]}</a> ({i.get("points") or ""})</li>' for i in data["items"])
        html = f"<html><head><meta charset='utf-8'><title>Daily AI Brief</title></head><body><h1>Daily AI Brief - news + skills/tools</h1><p>{data['generated_at']}</p><ul>{rows}</ul></body></html>"
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html.encode())
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    HTTPServer(("0.0.0.0", port), H).serve_forever()
