"""Record a chapter's narration with Fish Audio.

Usage (on a computer with the Fish Audio API key in the FISH_API_KEY environment variable):
    python open-text/narrate.py ch07-chemical-quantities
    python open-text/ch07-chemical-quantities/source/build.py
    python open-text/build_book.py

What it does
  * Reads the chapter's slides and Listen conversation from source/content.json.
  * Professor lines and slide narration use the instructor's own trained voice ("Wise Professor",
    found by title among the account's own voices). Student lines use a licensed Fish Audio library
    voice ("Luminous Expressive Female", found by title). Set PROF_VOICE_ID or STUDENT_VOICE_ID to
    use a different voice.
  * Writes one MP3 per clip into <chapter>/audio/ and records the text of each in audio/manifest.json,
    so a later run only re-records clips whose text changed. The page plays a clip only when its
    recording matches the current text; otherwise the device's built-in voice reads it.

Standard library only, so it runs on Windows, macOS or Linux with no installs.
"""
import hashlib, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.fish.audio"
ROOT = Path(__file__).resolve().parent

def clips(content):
    out = []
    for i, s in enumerate(content["slides"], 1):
        out.append({"id": f"s{i:02d}", "role": "prof", "text": s["say"]})
    for i, d in enumerate(content["dialogue"], 1):
        out.append({"id": f"d{i:02d}", "role": "prof" if d["who"] == "T" else "student", "text": d["text"]})
    return out

def text_hash(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]

def request(method, path, key, body=None, query=None):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def find_voice(key, title, own):
    q = {"title": title, "page_size": 20}
    if own: q["self"] = "true"
    items = json.loads(request("GET", "/model", key, query=q))["items"]
    exact = [m for m in items if m["title"].strip().lower() == title.lower()]
    if not exact:
        sys.exit(f"Could not find the voice titled '{title}'. Set its ID in "
                 f"{'PROF_VOICE_ID' if own else 'STUDENT_VOICE_ID'} and run again.")
    return exact[0]["_id"]

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python open-text/narrate.py <chapter folder>, for example ch07-chemical-quantities")
    key = os.environ.get("FISH_API_KEY")
    if not key:
        sys.exit("Set the FISH_API_KEY environment variable to your Fish Audio API key first.")
    chap = ROOT / sys.argv[1]
    content = json.loads((chap / "source" / "content.json").read_text(encoding="utf-8"))
    audio = chap / "audio"; audio.mkdir(exist_ok=True)
    man_path = audio / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    voices = {
        "prof": os.environ.get("PROF_VOICE_ID") or find_voice(key, "Wise Professor", own=True),
        "student": os.environ.get("STUDENT_VOICE_ID") or find_voice(key, "Luminous Expressive Female", own=False),
    }
    todo = [c for c in clips(content) if manifest.get(c["id"], {}).get("hash") != text_hash(c["text"]) or not (audio / f"{c['id']}.mp3").exists()]
    print(f"{len(todo)} clip(s) to record, {len(clips(content)) - len(todo)} already up to date.")
    for c in todo:
        body = {"text": c["text"], "reference_id": voices[c["role"]], "format": "mp3",
                "mp3_bitrate": 64, "normalize": True, "latency": "normal", "language": "en"}
        for attempt in range(3):
            try:
                mp3 = request("POST", "/v1/tts", key, body=body)
                break
            except Exception as e:
                if attempt == 2: raise
                print(f"  {c['id']}: {e}; retrying"); time.sleep(3)
        (audio / f"{c['id']}.mp3").write_bytes(mp3)
        manifest[c["id"]] = {"hash": text_hash(c["text"]), "role": c["role"], "voice": voices[c["role"]], "text": c["text"]}
        man_path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
        print(f"  {c['id']} ({c['role']}): {len(mp3) / 1024:.0f} KB")
    keep = {c["id"] for c in clips(content)}
    for f in audio.glob("*.mp3"):          # clips that no longer exist in the chapter
        if f.stem not in keep:
            f.unlink(); manifest.pop(f.stem, None)
    man_path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print("Done. Now rebuild the chapter and the book, then commit and push.")

if __name__ == "__main__":
    main()
