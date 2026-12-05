"""Build narration/script.json: id -> spoken text, for every caption and section title."""
import json, os, re
from spoken import spoken
from overrides import SAY, SECTIONS
HERE = os.path.dirname(os.path.abspath(__file__))
KEEP_CAPS = {"I", "II", "A", "B", "X", "H-R", "A-G-B"}
def decap(s):   # emphasis CAPS would be spelled out letter by letter by the TTS
    return re.sub(r"\b[A-Z]{3,}\b", lambda m: m.group(0) if m.group(0) in KEEP_CAPS else m.group(0).lower(), s)
items = json.load(open(os.path.join(HERE, "captions.json")))
ids = {d["id"] for d in items}
stale = [k for k in list(SAY) + list(SECTIONS) if k not in ids]
assert not stale, f"overrides for captions that no longer exist: {stale}"
out, auto = {}, []
for d in items:
    if d["kind"] == "section":
        out[d["id"]] = SECTIONS[d["id"]]
    elif d["id"] in SAY:
        out[d["id"]] = SAY[d["id"]]
    else:
        out[d["id"]] = decap(spoken(d["text"])); auto.append(d["id"])
json.dump(out, open(os.path.join(HERE, "script.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "lines;", len(auto), "automatic:")
for k in auto: print(" ", k, out[k])
