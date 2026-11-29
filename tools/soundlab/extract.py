# Reads _build_sfx in audio.gd and writes recipes.json: each sound's recipe as a tree, its group and its comment.
import re, json, sys
src = open(sys.argv[1]).read()
body = src[src.index("func _build_sfx()"):]
body = body[:body.index("\n\trandomize()")]
TOK = re.compile(r'\s*(?:(\d+\.\d*|\d+)|("[^"]*")|([A-Za-z_]\w*)|(.))')
def parse(s):
    toks = [m for m in TOK.findall(s) if any(m)]
    i = 0
    def peek():
        return toks[i] if i < len(toks) else None
    def expr():
        nonlocal i
        num, st, ident, ch = toks[i]; i += 1
        if num:
            return {"n": float(num), "int": "." not in num}
        if st:
            return {"s": st[1:-1]}
        if ch == "[":
            items = []
            while toks[i][3] != "]":
                items.append(expr())
                if toks[i][3] == ",": i += 1
            i += 1
            return {"list": items}
        if ident:
            assert toks[i][3] == "(", ident
            i += 1
            args = []
            while toks[i][3] != ")":
                args.append(expr())
                if toks[i][3] == ",": i += 1
            i += 1
            return {"fn": ident.lstrip("_"), "args": args}
        raise ValueError(ch)
    e = expr()
    assert i == len(toks), (s, i, len(toks))
    return e
group = "Other"
notes = []
out = []
for line in body.split("\n")[1:]:
    t = line.strip()
    m = re.match(r'# ---- (.*) ----', t)
    if m:
        group = m.group(1); notes = []; continue
    if t.startswith("#"):
        notes.append(t[1:].strip()); continue
    m = re.match(r'sfx\["(\w+)"\] = _wav\((.*)\)$', t)
    if m:
        out.append({"name": m.group(1), "group": group, "note": " ".join(notes), "tree": parse(m.group(2))})
        notes = []
    elif t.startswith("sfx[") or t.startswith("seed("):
        notes = []
json.dump(out, open(sys.argv[2], "w"))
print(len(out), "sounds;", sorted({o["group"] for o in out}))
fns = set()
def walk(n):
    if isinstance(n, dict):
        if "fn" in n: fns.add(n["fn"])
        for v in n.get("args", []) + n.get("list", []): walk(v)
for o in out: walk(o["tree"])
print(sorted(fns))
