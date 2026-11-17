import os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
S = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source\TheWhisperingBell\\"
out = []
for f, needle in (("Private\\TWBCharacterMovementComponent.cpp", "swim code v5"), ("Private\\TWBWaterFoamComponent.cpp", "NM_DedicatedServer")):
    p = S + f
    data = open(p, 'rb').read()
    out.append("%s size=%d mtime=%s has_fix=%s" % (f, len(data), os.path.getmtime(p), needle.encode() in data))
open(D + "dump472.txt", "w").write("\n".join(out))
