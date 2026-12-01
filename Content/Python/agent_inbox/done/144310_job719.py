import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump719.txt"
L = []
try:
    for cn in ("ToolsetRegistrySubsystem", "ToolsetRegistry", "ToolsetLibrary"):
        c = getattr(unreal, cn)
        L.append("%s: %s" % (cn, [x for x in dir(c) if not x.startswith("_") and x not in dir(unreal.Object)]))
    sub = None
    for getter in (lambda: unreal.get_editor_subsystem(unreal.ToolsetRegistrySubsystem),
                   lambda: unreal.get_engine_subsystem(unreal.ToolsetRegistrySubsystem)):
        try:
            sub = getter()
            if sub: break
        except Exception as e:
            L.append("getter: %s" % e)
    L.append("subsystem: %s" % sub)
    if sub:
        for fn in dir(sub):
            if fn.startswith(("list", "get", "find", "call", "invoke", "execute")):
                L.append("  fn " + fn)
        for fn in ("list_toolsets", "get_toolsets", "list_tools", "get_all_toolsets"):
            if hasattr(sub, fn):
                try:
                    r = getattr(sub, fn)()
                    L.append("%s -> %s" % (fn, str(r)[:3000]))
                except Exception as e:
                    L.append("%s err %s" % (fn, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
