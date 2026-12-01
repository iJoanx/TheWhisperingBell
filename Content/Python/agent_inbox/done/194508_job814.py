import unreal, importlib
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump814.txt"
L = []
try:
    import walls_spline as ws
    m = ws._src(ws.WALL_MESH)
    L.append("tris %s" % ws.gs("get_num_triangle_i_ds")(m))
    b = ws.gs("get_mesh_bounding_box")(m)
    b = b[0] if isinstance(b, tuple) else b
    L.append("bounds min %s max %s" % (b.min, b.max))
    ups = {}
    for t in range(ws.gs("get_num_triangle_i_ds")(m)):
        r = ws.gs("get_triangle_positions")(m, t)
        vs = [x for x in r if isinstance(x, unreal.Vector)] if isinstance(r, tuple) else []
        if len(vs) != 3:
            continue
        a, b_, c = vs
        u, v = b_ - a, c - a
        n = unreal.Vector(u.y * v.z - u.z * v.y, u.z * v.x - u.x * v.z, u.x * v.y - u.y * v.x)
        ln = n.length()
        if ln < 1e-6 or n.z / ln < 0.9:
            continue
        z = round(sum(p.z for p in vs) / 3.0 / 10.0) * 10
        lo, hi, ar = ups.get(z, (1e9, -1e9, 0.0))
        ups[z] = (min(lo, min(p.y for p in vs)), max(hi, max(p.y for p in vs)), ar + ln * 0.5)
    for z in sorted(ups):
        lo, hi, ar = ups[z]
        if ar > 1000:
            L.append("up faces z=%s y %.0f..%.0f area %.0f" % (z, lo, hi, ar))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
