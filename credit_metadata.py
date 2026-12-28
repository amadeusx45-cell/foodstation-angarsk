"""Refresh attribution information from the Wikimedia Commons file pages."""
import concurrent.futures
import html
import json
import re
import urllib.request
from pathlib import Path

root = Path(__file__).parent
path = root / "assets/credits.json"
credits = json.loads(path.read_text(encoding="utf-8"))

def fetch(entry):
    key, info = entry
    if info.get("author") and info.get("license"):
        return key, info
    try:
        req = urllib.request.Request(info["source"], headers={"User-Agent":"FoodstationWebsite/1.0"})
        page = urllib.request.urlopen(req, timeout=30).read().decode()
        match = re.search(r">Author</td>\s*<td[^>]*>(.*?)</td>", page, re.S)
        if match:
            info["author"] = html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip()
        license_section = page.split('id="Licensing"', 1)[-1].split('id="filehistory"', 1)[0]
        licenses = re.findall(r'https?://creativecommons.org/(?:licenses|publicdomain)/[^"\s<>]+', html.unescape(license_section))
        if licenses:
            info["license"] = licenses[0].rstrip("/")
        else:
            info["license"] = "См. условия на странице файла"
        print(key, info.get("author"), info["license"], flush=True)
    except Exception as error:
        print(key, error, flush=True)
    return key, info

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    credits = dict(pool.map(fetch, credits.items()))
path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
