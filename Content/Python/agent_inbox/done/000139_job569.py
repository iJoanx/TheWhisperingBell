import unreal, sys
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump569.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    import importlib
    sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python")
    import hlod_full_precision_uvs as h; importlib.reload(h)
    h.run(log)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
