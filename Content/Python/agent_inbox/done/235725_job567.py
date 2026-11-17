import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump567.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    src = os.path.abspath(unreal.Paths.engine_source_dir())
    targets = []
    for sub in (r"Developer\MeshMergeUtilities", r"Editor\WorldPartitionEditor", r"Runtime\Engine\Classes\Engine\EngineTypes.h", r"Runtime\Engine\Private\WorldPartition\HLOD", r"Runtime\Engine\Classes\WorldPartition\HLOD", r"Runtime\Engine\Public\WorldPartition\HLOD", r"Editor\UnrealEd\Private\HLOD", r"Developer\MeshUtilities"):
        p = os.path.join(src, sub)
        if os.path.isfile(p): targets.append(p)
        elif os.path.isdir(p):
            for dp, dn, fn in os.walk(p):
                for f in fn:
                    if f.endswith(('.h', '.cpp')): targets.append(os.path.join(dp, f))
    log("searched %d files under %s" % (len(targets), src))
    for t in targets:
        L = open(t, encoding='utf-8', errors='ignore').read().split('\n')
        for i, l in enumerate(L):
            if 'FullPrecisionUV' in l or 'bUseHighPrecision' in l or 'HighPrecisionUV' in l:
                log("---- %s:%d" % (t.replace(src, ''), i + 1))
                for x in L[max(0, i - 4):i + 4]: log("    " + x.rstrip()[:180])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
