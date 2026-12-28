"""Build a static, read-only GitHub Pages preview in docs/."""
import json
import shutil
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / "docs"
out.mkdir(exist_ok=True)
(out / "assets" / "food").mkdir(parents=True, exist_ok=True)

html = (root / "index.html").read_text(encoding="utf-8-sig")
html = html.replace('"/', '"./')
html = html.replace('<script src="./app.js?v=20261228-7" defer>', '<script>window.FOODSTATION_DEMO = true;</script>\n  <script src="./app.js?v=20261228-7" defer>')
(out / "index.html").write_text(html, encoding="utf-8")
for name in ("app.js", "sky.js", "styles.css"):
    content = (root / name).read_text(encoding="utf-8-sig")
    content = content.replace("/assets/", "./assets/").replace("'/menu.json", "'./menu.json")
    (out / name).write_text(content, encoding="utf-8")
for name in ("menu.json", "assets/credits.json", "assets/favicon.svg"):
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / name, target)

menu = json.loads((root / "menu.json").read_text(encoding="utf-8-sig"))
names = {item["image"] + ".jpg" for group in menu for item in group["items"] if item.get("image")}
names.update(("night-sky.jpg", "burger-cutout-bright.png", "hero-cheeseburger-cutout.png"))
for i in range(1, 22):
    suffix = "-bright" if i in (1, 6, 7, 8) else ""
    names.add(f"gallery-photo-{i:02d}{suffix}.png")
for name in names:
    shutil.copy2(root / "assets" / "food" / name, out / "assets" / "food" / name)
(out / ".nojekyll").touch()
