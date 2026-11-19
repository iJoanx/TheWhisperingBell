import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump585.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    names = [n for n in dir(unreal) if 'geometryscript' in n.lower() and not n.lower().startswith('geometryscript_')]
    libs = [n for n in dir(unreal) if n.lower().startswith('geometryscript_')]
    log("libs: %s" % libs)
    base = set(dir(unreal.Object))
    for l in libs:
        fs = [f for f in dir(getattr(unreal, l)) if f not in base and not f.startswith('_')]
        if any(k in l.lower() for k in ('list', 'select', 'edit', 'decompos', 'query')) or any(('delete' in f or 'vector_list' in f or 'triangle' in f) for f in fs):
            log("%s: %s" % (l, fs))
    vl = unreal.GeometryScriptVectorList()
    log("VectorList dir: %s" % [x for x in dir(vl) if not x.startswith('_')])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
