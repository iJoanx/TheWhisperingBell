import re, glob, os
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump857.txt"
L = []
src = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source"
for f in glob.glob(src + r"\**\*.*", recursive=True):
    if not f.endswith((".cpp", ".h")):
        continue
    t = open(f, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"MOVE_Flying|Fly|SetMovementMode\(MOVE_Walking|MOVE_Falling", t):
        L.append("%s: ...%s..." % (os.path.basename(f), t[max(0, m.start() - 250):m.start() + 250].replace("\n", " | ")))
open(OUT, "w", encoding="utf-8").write("\n".join(L)[:40000])
