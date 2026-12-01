import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump626.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for p, n in (('/Game/Houses/HouseArray', 17), ('/Game/Houses/MaskArray', 13)):
        st = unreal.load_asset(p).get_editor_property('source_textures')
        log("%s first set: %s" % (p.split('/')[-1], [(i, t.get_name()) for i, t in enumerate(st[:n])]))
        log("   second set starts: %s" % [t.get_name() for t in st[n:n + 3]])
    st = unreal.load_asset('/Game/Houses/MaskArray').get_editor_property('source_textures')
    for i in (2, 11, 12):
        t = st[i]
        log("mask slice %d %s: path %s" % (i, t.get_name(), t.get_path_name()))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
