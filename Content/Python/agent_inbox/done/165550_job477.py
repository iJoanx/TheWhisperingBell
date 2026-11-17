import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
src = os.path.abspath(unreal.Paths.engine_source_dir())
for f in (r"Runtime\Engine\Classes\GameFramework\CharacterMovementComponent.h", r"Runtime\Engine\Classes\GameFramework\Character.h"):
    L = open(os.path.join(src, f), encoding='utf-8', errors='ignore').read().split('\n')
    for i, l in enumerate(L):
        if 'TickCharacterPose' in l or 'UpdateMeshAllowAutonomousTickPose' in l:
            out.append("---- %s:%d" % (f.split('\\')[-1], i + 1)); out.extend(L[max(0, i - 3):i + 2])
open(D + "dump477.txt", "w", encoding="utf-8").write("\n".join(out))
