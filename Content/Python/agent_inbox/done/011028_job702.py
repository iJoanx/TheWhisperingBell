import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump702.txt"
L = []
def tris(name):
    sm = unreal.load_asset("/Game/Houses/Meshes/" + name)
    md = sm.get_static_mesh_description(0)
    out = []
    for ti in range(md.get_triangle_count()):
        vis = md.get_triangle_vertex_instances(unreal.TriangleID(ti))
        pts = [md.get_vertex_position(md.get_vertex_instance_vertex(vi)) for vi in vis]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        ln = n.length()
        if ln < 1e-6: continue
        n = n / ln
        out.append((ti, pts, n, n.dot(pts[0])))
    return out
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    mi = unreal.load_asset("/Game/Houses/MI_Houses_Master")
    L.append("M_Houses_Master two_sided=%s blend=%s" % (mat.get_editor_property("two_sided"), mat.get_editor_property("blend_mode")))
    try:
        ov = mi.get_editor_property("base_property_overrides")
        L.append("MI override two_sided: override=%s value=%s" % (ov.get_editor_property("override_two_sided"), ov.get_editor_property("two_sided")))
    except Exception as e:
        L.append("MI overrides ? %s" % e)
    a = tris("SM_Houses_Field_1818")
    for other in ["SM_Houses_Field_1823", "SM_Houses_Field_1816"]:
        b = tris(other)
        hits = 0
        for ta in a:
            if abs(ta[2].z) > 0.2: continue          # walls only
            for tb in b:
                if abs(tb[2].z) > 0.2: continue
                if abs(abs(ta[2].dot(tb[2])) - 1.0) < 1e-3 and abs(abs(ta[3]) - abs(tb[3]) if ta[2].dot(tb[2]) < 0 else ta[3] - tb[3]) < 2.0:
                    # same plane (within 2 cm); do their extents overlap?
                    ax = [p.x for p in ta[1]]; ay = [p.y for p in ta[1]]; az = [p.z for p in ta[1]]
                    bx = [p.x for p in tb[1]]; by = [p.y for p in tb[1]]; bz = [p.z for p in tb[1]]
                    if min(ax) < max(bx) - 1 and min(bx) < max(ax) - 1 or min(ay) < max(by) - 1 and min(by) < max(ay) - 1:
                        if min(az) < max(bz) - 1 and min(bz) < max(az) - 1:
                            hits += 1
                            if hits <= 3:
                                L.append("  %s tri %d  vs %s tri %d: normals dot %.2f, z %0.f..%0.f / %0.f..%0.f" % (
                                    "1818", ta[0], other, tb[0], ta[2].dot(tb[2]), min(az), max(az), min(bz), max(bz)))
        L.append("%s: coplanar overlapping wall triangle pairs with 1818: %d" % (other, hits))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
