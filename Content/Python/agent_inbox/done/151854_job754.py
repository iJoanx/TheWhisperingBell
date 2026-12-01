import unreal, os, re
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump754.txt"
L = []
try:
    import editor_toolset
    root = os.path.dirname(editor_toolset.__file__)
    L.append("root " + root)
    up = os.path.abspath(os.path.join(root, "..", "..", ".."))
    L.append("up " + up)
    hits = []
    for base in (root, up):
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.endswith((".py", ".md", ".txt")):
                    p = os.path.join(dp, f)
                    try:
                        t = open(p, encoding="utf-8", errors="ignore").read()
                    except Exception:
                        continue
                    if "multiple output" in t.lower() or ("dsl" in f.lower()):
                        hits.append(p)
        if hits:
            break
    L.append("hits: %s" % hits[:30])
    for p in hits[:30]:
        t = open(p, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"(?i)(output pin|multiple output|:[A-Z][A-Za-z]+ pin|\(get |\(pin )", t):
            L.append("%s @%d: %s" % (os.path.basename(p), m.start(), t[max(0, m.start() - 300):m.start() + 500].replace("\n", " | ")))
            if len(L) > 60:
                break
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:60000])
