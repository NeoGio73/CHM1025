"""Build the CHM 1025 open text's offline pieces.

Run after building each chapter (python3 <chapter>/source/build.py), and after
recording narration with narrate.py:
    python3 open-text/build_book.py

Writes, in open-text/:
  index.html               contents page: chapters, install-as-app, whole-book download
  manifest.webmanifest     lets students install the book as an app
  sw.js                    service worker: keeps the book on the device for offline use
  (recorded narration: see NARRATION.md and narrate.py)
  icons/                   app icons
  download/CHM1025-open-text.zip   the whole book, to unzip and open offline
"""
import hashlib, json, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
TEAL, INK = "#0d6e77", "#17232a"
chapters = []
for d in sorted(ROOT.glob("ch*/")):
    c = json.loads((d / "source" / "content.json").read_text())
    chapters.append({"dir": d.name, "chapter": c["chapter"], "title": c["title"],
                     "parts": [p["title"] for p in c["parts"]],
                     "sources": c["sources"]})

# ---- icons ----
(ROOT / "icons").mkdir(exist_ok=True)
def icon(size, path, pad=0.0):
    if path.exists():   # draw once; redrawing changes the file bytes even when the picture is identical
        return
    im = Image.new("RGB", (size, size), TEAL)
    dr = ImageDraw.Draw(im)
    try:
        big = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", int(size * 0.34))
        small = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", int(size * 0.13))
    except OSError:
        big = small = ImageFont.load_default()
    dr.text((size / 2, size * 0.46), "mol", font=big, fill="white", anchor="mm")
    dr.text((size / 2, size * 0.73), "CHM 1025", font=small, fill="#cfeff1", anchor="mm")
    im.save(path)
icon(192, ROOT / "icons" / "icon-192.png")
icon(512, ROOT / "icons" / "icon-512.png")

# ---- manifest ----
manifest = {
    "name": "CHM 1025 Open Text", "short_name": "CHM 1025",
    "description": "Introductory chemistry chapters adapted from OpenStax Chemistry 2e, for offline study.",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#f3f6f7", "theme_color": TEAL,
    "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
}
(ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=1) + "\n")

# ---- contents page ----
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
cards = "".join(
    f'<li class="ch"><a href="{c["dir"]}/index.html"><span class="n">{esc(c["chapter"])}</span><span class="t">{esc(c["title"])}</span></a>'
    f'<ol>{"".join(f"<li>{esc(t)}</li>" for t in c["parts"])}</ol></li>' for c in chapters)
contents = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CHM 1025 Open Text</title>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="{TEAL}">
<link rel="icon" type="image/png" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/icon-192.png">
<style>
:root {{ color-scheme: light dark; --bg: #f3f6f7; --panel: #fff; --ink: {INK}; --muted: #55676f; --line: #d3dce0; --accent: {TEAL}; --accent-ink: #fff; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg: #0e1518; --panel: #161f24; --ink: #e4ecef; --muted: #9bafb7; --line: #293840; --accent: #5ec6ce; --accent-ink: #062a2e; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 "IBM Plex Sans", "Segoe UI", system-ui, sans-serif; padding: 24px 16px 40px; }}
main {{ max-width: 760px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }}
h1 {{ font-size: 30px; line-height: 1.1; margin: 0; }}
.sub {{ color: var(--muted); margin: 4px 0 0; }}
.box {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 16px 18px; }}
.box h2 {{ font-size: 16px; margin: 0 0 8px; }}
.box p {{ margin: 6px 0; }}
.btn {{ display: inline-block; font: 600 15px inherit; font-family: inherit; color: var(--accent-ink); background: var(--accent); border: 0; border-radius: 9px; padding: 10px 16px; text-decoration: none; cursor: pointer; margin: 4px 8px 4px 0; }}
.btn.ghost {{ color: var(--accent); background: transparent; border: 1px solid var(--accent); }}
.note {{ font-size: 13.5px; color: var(--muted); }}
ul.chs {{ list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 10px; }}
li.ch a {{ display: flex; gap: 12px; align-items: baseline; text-decoration: none; color: var(--ink); }}
li.ch .n {{ font-weight: 600; color: var(--accent); min-width: 88px; }}
li.ch .t {{ font-size: 19px; font-weight: 600; }}
li.ch ol {{ margin: 4px 0 0 100px; padding-left: 18px; color: var(--muted); font-size: 14px; }}
@media (max-width: 560px) {{ li.ch a {{ flex-direction: column; gap: 0; }} li.ch ol {{ margin-left: 0; }} }}
footer p {{ font-size: 12.5px; color: var(--muted); margin: 4px 0; }}
footer a, .box a:not(.btn) {{ color: var(--accent); }}
</style>
</head>
<body>
<main>
  <header>
    <h1>CHM 1025 Open Text</h1>
    <p class="sub">Introductory chemistry, adapted from OpenStax <i>Chemistry 2e</i> and arranged in this course's order. More chapters are on the way.</p>
  </header>

  <section class="box">
    <h2>Chapters</h2>
    <ul class="chs">{cards}</ul>
  </section>

  <section class="box">
    <h2>Use it without internet</h2>
    <p><b>Install it like an app.</b> <span id="inst-msg">On a phone or laptop, install the book and it opens offline, like any app. It updates itself the next time you are online.</span></p>
    <p><button class="btn" id="install" hidden>Install the book</button></p>
    <p class="note" id="ios" hidden>On an iPhone or iPad: tap the Share button in Safari, then <b>Add to Home Screen</b>.</p>
    <p class="note" id="other">If no Install button appears: in Chrome or Edge, open the browser menu and choose <b>Install</b> or <b>Add to Home screen</b>. On an iPhone or iPad, tap Share in Safari, then <b>Add to Home Screen</b>.</p>
    <p class="note" id="sw-status"></p>
    <p><b>Download the whole book.</b> Unzip it and open <code>index.html</code> in any browser, no internet needed.</p>
    <p><a class="btn ghost" href="download/CHM1025-open-text.zip" download>&#8595; Download the book (ZIP)</a></p>
    <p><b>Print it or save it as a PDF.</b> Open a chapter and use its <i>Print or save as PDF</i> button. The printout includes the reading, your chosen examples, and the quiz with an answer key.</p>
  </section>

  <footer>
    <p>Based on <i>Chemistry 2e</i> by Paul Flowers, Klaus Theopold, Richard Langley, and William R. Robinson, © OpenStax (Rice University), licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. Access for free at <a href="https://openstax.org/books/chemistry-2e/pages/1-introduction">https://openstax.org/books/chemistry-2e/pages/1-introduction</a>. Each chapter lists the sections it adapts or follows and what was changed or written new.</p>
    <p>Written and adapted by John Picione, Daytona State College, with the help of generative AI. Chapters with text adapted from <i>Chemistry 2e</i> (Chapter 7) are shared under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>, the same license as the book. Chapters written new for this course (Chapters 1 and 2) are shared under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Code MIT. Not affiliated with or endorsed by OpenStax.</p>
  </footer>
</main>
<script>
{{
  let deferred = null;
  const btn = document.getElementById("install");
  window.addEventListener("beforeinstallprompt", e => {{ e.preventDefault(); deferred = e; btn.hidden = false; document.getElementById("other").hidden = true; }});
  btn.addEventListener("click", async () => {{ if (!deferred) return; deferred.prompt(); try {{ await deferred.userChoice; }} catch (e) {{}} deferred = null; btn.hidden = true; }});
  window.addEventListener("appinstalled", () => {{ document.getElementById("inst-msg").textContent = "Installed. You can open the book from your home screen or apps list."; }});
  if (/iphone|ipad|ipod/i.test(navigator.userAgent)) {{ document.getElementById("ios").hidden = false; document.getElementById("other").hidden = true; }}
  if (matchMedia("(display-mode: standalone)").matches) document.getElementById("inst-msg").textContent = "You are using the installed book.";
  const st = document.getElementById("sw-status");
  if (location.protocol === "file:") st.textContent = "You are reading a downloaded copy; it already works without internet.";
  else if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").then(() => navigator.serviceWorker.ready).then(() => {{ st.textContent = "Saved on this device: every chapter here now opens without internet."; }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(contents)

# ---- service worker ----
assets = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png"]
audio_files = []
for c in chapters:
    assets += [f"{c['dir']}/", f"{c['dir']}/index.html"]
    audio_files += [f"{c['dir']}/audio/{p.name}" for p in sorted((ROOT / c["dir"] / "audio").glob("*.mp3"))]
assets += audio_files
h = hashlib.sha256()
for f in ["index.html", "manifest.webmanifest"] + [f"{c['dir']}/index.html" for c in chapters] + audio_files:
    h.update((ROOT / f).read_bytes())
version = h.hexdigest()[:12]
sw = f"""// Keeps the CHM 1025 open text on the device so it works offline. Built by build_book.py.
const CACHE = "chm1025-open-text-{version}";
const ASSETS = {json.dumps(assets)};
self.addEventListener("install", e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", e => {{
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("chm1025-open-text-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
}});
self.addEventListener("fetch", e => {{
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {{
    // pages: try the network first so updates arrive, fall back to the saved copy offline
    e.respondWith(fetch(req).then(res => {{ if (res.ok) {{ const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }} return res; }})
      .catch(() => caches.match(req, {{ ignoreSearch: true }}).then(r => r || caches.match("./"))));
  }} else if (/fonts\\.(googleapis|gstatic)\\.com$/.test(url.hostname)) {{
    // fonts: use the saved copy, refresh it in the background
    e.respondWith(caches.open(CACHE).then(c => c.match(req).then(hit => {{
      const net = fetch(req).then(res => {{ c.put(req, res.clone()); return res; }}).catch(() => hit);
      return hit || net;
    }})));
  }}
}});
"""
(ROOT / "sw.js").write_text(sw)

# ---- whole-book ZIP ----
(ROOT / "download").mkdir(exist_ok=True)
zpath = ROOT / "download" / "CHM1025-open-text.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("CHM1025-open-text/READ ME FIRST.txt",
               "CHM 1025 Open Text, for offline use\n\nOpen index.html in any web browser (double-click it).\n"
               "Everything works without internet. Fonts fall back to your computer's own fonts offline.\n"
               "For the newest version, visit https://neogio73.github.io/CHM1025/open-text/\n")
    for f in ["index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png"] + [f"{c['dir']}/index.html" for c in chapters] + audio_files:
        z.write(ROOT / f, f"CHM1025-open-text/{f}")
print(f"built contents page, manifest, sw.js (cache {version}), icons, and {zpath.name} "
      f"({zpath.stat().st_size / 1024:.0f} KB) for {len(chapters)} chapter(s)")
