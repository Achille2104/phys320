"""Collect every caption (self.say) and section title (self.section) from the scene files."""
import ast, json, glob, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.path.join(HERE, "..", "scenes")
def key(s): return hashlib.sha1(s.encode()).hexdigest()[:12]
items, bad = [], []
for f in sorted(glob.glob(os.path.join(SC, "s[0-9]*.py"))):
    tree = ast.parse(open(f).read())
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("say", "section"):
            if n.func.attr == "say":
                a = n.args[0]
                if isinstance(a, ast.Constant): txt = a.value
                else: bad.append((f, n.lineno)); continue
                items.append(dict(scene=os.path.basename(f), line=n.lineno, kind="say", text=txt))
            else:
                num, title = n.args[0].value, n.args[1].value
                items.append(dict(scene=os.path.basename(f), line=n.lineno, kind="section", text=f"{num}|{title}"))
for it in items: it["id"] = key(it["text"])
items.sort(key=lambda d: (d["scene"], d["line"]))
json.dump(items, open(os.path.join(HERE, "captions.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "items;", "non-constant:", bad)
