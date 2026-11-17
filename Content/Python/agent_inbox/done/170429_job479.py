import os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
S = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source\TheWhisperingBell\\"
out = []
for f, needles in (("Private\\TWBCharacterMovementComponent.cpp", ["swim code v6", "ShouldTickRemoteAnimLocally", "Result.SizeSquared() > FMath::Square(1.01f)"]), ("Public\\TWBCharacterMovementComponent.h", ["bSmoothRemoteAnimOnListenServer", "TickCharacterPose"])):
    data = open(S + f, 'rb').read()
    out.append("%s size=%d %s" % (f, len(data), [(n, n.encode() in data) for n in needles]))
open(D + "dump479.txt", "w").write("\n".join(out))
