import urllib.request
import json
import re

INGEST_URL = "https://vercel.app"

SEEDS = [
    "https://wikipedia.org",
    "https://wikipedia.org",
    "https://wikipedia.org",
    "https://wikipedia.org",
    "https://wikipedia.org",
    "https://wikipedia.org",
    "https://wikipedia.org",
]

def clean_html(text):
    text = re.sub(r"(?is)<style.*?</style>|<script.*?</script>|<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def run():
    visited = set()
    queue = list(SEEDS)
    batch = []

    while queue and len(visited) < 120:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "NexaCrawler/1.0"})
            html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")

            t_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
            title = clean_html(t_match.group(1)).replace(" - Wikipedia", "") if t_match else url

            paras = re.findall(r"<p[^>]*>(.*?)</p>", html, re.I | re.S)
            snippet = ""
            for p in paras:
                txt = clean_html(p)
                if len(txt) > 70:
                    snippet = txt[:220]
                    break

            if title and snippet:
                batch.append({"title": title, "url": url, "snippet": snippet})

            for href in re.findall(r'href="(/wiki/[^":#?]+)"', html):
                full = "https://wikipedia.org" + href
                if full not in visited and len(queue) < 200:
                    queue.append(full)

            if len(batch) >= 35:
                send_batch(batch)
                batch = []
        except Exception:
            pass

    if batch:
        send_batch(batch)

def send_batch(items):
    data = json.dumps({"items": items}).encode("utf-8")
    req = urllib.request.Request(
        INGEST_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    res = urllib.request.urlopen(req, timeout=10)
    print("Sent", len(items), "pages ->", res.status)

if __name__ == "__main__":
    run()
  
