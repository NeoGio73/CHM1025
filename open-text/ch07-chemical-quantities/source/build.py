"""Build ../index.html, one self-contained file that also works offline.

Inlines shared.css, embed.js, content.json and masses.json into page.template.html.
Run:  python3 compute_values.py && python3 build.py
"""
import hashlib, json
from pathlib import Path
src = Path(__file__).resolve().parent
html = (src / "page.template.html").read_text()
html = html.replace("/*SHARED_CSS*/", (src / "shared.css").read_text())
html = html.replace("/*EMBED*/", (src / "embed.js").read_text())
for name in ["content.json", "masses.json"]:
    text = (src / name).read_text()
    assert "</script" not in text
    html = html.replace(f"/*DATA:{name}*/", text)
# recorded narration (made by open-text/narrate.py): list only clips whose text still matches
content = json.loads((src / "content.json").read_text())
texts = {f"s{i:02d}": s["say"] for i, s in enumerate(content["slides"], 1)}
texts.update({f"d{i:02d}": d["text"] for i, d in enumerate(content["dialogue"], 1)})
man_path = src.parent / "audio" / "manifest.json"
manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
ok = {k: 1 for k, t in texts.items() if manifest.get(k, {}).get("hash") == hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]
      and (src.parent / "audio" / f"{k}.mp3").exists()}
html = html.replace("/*AUDIO*/", json.dumps(ok))
html = html.replace("/*VOICE_NOTE*/", "Recorded narration uses an AI voice trained on the instructor's own voice (Fish Audio); the student in the conversation is a licensed Fish Audio library voice. " if ok else "")
print(f"recorded narration: {len(ok)} of {len(texts)} clips")
(src.parent / "index.html").write_text(html)
print(f"built index.html ({len(html) / 1024:.0f} KB)")
