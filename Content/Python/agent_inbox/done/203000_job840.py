import unreal, re, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump840.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    bps = [str(x.package_name) for x in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game/ThirdPerson"], recursive_paths=True))]
    for p in bps:
        try:
            d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(p, "EventGraph")})
        except Exception:
            continue
        blocks = re.split(r"\n(?=\(event )", d)
        for b in blocks:
            head = b.split("\n")[0]
            if re.search(r"EnhancedInputAction|\(event [A-Z][A-Za-z0-9]* \(Key\)|\(event (Caps|Tab|Back|One|Two|Three|[0-9])", head):
                L.append("[%s] %s" % (p.split("/")[-1], b[:420].replace("\n", " | ")))
    # C++ input bindings hint: search module sources for BindAction
    import os, glob
    src = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source"
    for f in glob.glob(src + r"\**\*.cpp", recursive=True):
        t = open(f, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"(BindAction|BindKey|EKeys::\w+|IA_\w+|Slide|Sprint|CapsLock)", t):
            L.append("CPP %s: %s" % (os.path.basename(f), t[max(0, m.start() - 80):m.start() + 120].replace("\n", " ")))
            if len(L) > 400:
                break
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L)[:90000])
