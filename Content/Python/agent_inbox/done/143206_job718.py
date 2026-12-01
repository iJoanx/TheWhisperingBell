import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump718.txt"
L = []
try:
    names = [n for n in dir(unreal) if n.endswith("Tools") or "Toolset" in n or n.startswith("ModelContextProtocol")]
    L.append("candidates: %s" % names)
    for n in names:
        c = getattr(unreal, n)
        fns = [x for x in dir(c) if not x.startswith("_") and x not in dir(unreal.Object)]
        L.append("%s: %s" % (n, fns[:80]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
