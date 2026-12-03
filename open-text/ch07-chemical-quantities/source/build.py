"""Build ../index.html, one self-contained file that also works offline.

Inlines shared.css, embed.js, content.json and masses.json into page.template.html.
Run:  python3 compute_values.py && python3 build.py
"""
from pathlib import Path
src = Path(__file__).resolve().parent
html = (src / "page.template.html").read_text()
html = html.replace("/*SHARED_CSS*/", (src / "shared.css").read_text())
html = html.replace("/*EMBED*/", (src / "embed.js").read_text())
for name in ["content.json", "masses.json"]:
    text = (src / name).read_text()
    assert "</script" not in text
    html = html.replace(f"/*DATA:{name}*/", text)
(src.parent / "index.html").write_text(html)
print(f"built index.html ({len(html) / 1024:.0f} KB)")
