import unreal, os, re
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
src = os.path.abspath(unreal.Paths.engine_source_dir())
out.append("src " + src)
files = [r"Runtime\Engine\Private\Components\CharacterMovementComponent.cpp", r"Runtime\Engine\Private\Character.cpp", r"Runtime\Engine\Private\Components\SkeletalMeshComponent.cpp"]
for f in files:
    p = os.path.join(src, f)
    if not os.path.exists(p): out.append("missing " + p); continue
    L = open(p, encoding='utf-8', errors='ignore').read().split('\n')
    for i, l in enumerate(L):
        if 'bOnlyAllowAutonomousTickPose' in l or 'TickCharacterPose(' in l:
            out.append("---- %s:%d" % (f.split('\\')[-1], i + 1))
            out.extend(L[max(0, i - 12):i + 6])
open(D + "dump476.txt", "w", encoding="utf-8").write("\n".join(out))
