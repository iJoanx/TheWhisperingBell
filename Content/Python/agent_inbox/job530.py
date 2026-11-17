import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
S = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source\TheWhisperingBell\\"
out = []
try:
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    blockers = [d for d in dirty if d.endswith('CBP_PC_Hope') or d.endswith('CBP_PC_GolKosh')]
    out.append("unsaved packages: %s" % dirty)
    others = []
    for dp, dn, fn in os.walk(S):
        for f in fn:
            if f.startswith('TWBWaterFoamComponent'): continue
            if f.endswith(('.h', '.cpp', '.cs')) and b'WaterFoam' in open(os.path.join(dp, f), 'rb').read(): others.append(f)
    out.append("other source files mentioning WaterFoam: %s" % others)
    if blockers:
        out.append("NOT deleted: save %s first" % blockers)
    elif others:
        out.append("NOT deleted: other code still uses it")
    else:
        for f in ('Public\\TWBWaterFoamComponent.h', 'Private\\TWBWaterFoamComponent.cpp'):
            p = S + f
            if os.path.exists(p): os.remove(p); out.append("deleted " + f)
            else: out.append("already gone: " + f)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump530.txt", "w").write("\n".join(out))
