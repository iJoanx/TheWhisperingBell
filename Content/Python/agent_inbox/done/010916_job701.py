import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump701.txt"
L = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = [a for a in sub.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)]
    target = [a for a in acts if a.static_mesh_component.static_mesh and
              a.static_mesh_component.static_mesh.get_name() == "SM_Houses_Field_1818"]
    L.append("actors using SM_Houses_Field_1818: %d" % len(target))
    for t in target:
        c, e = t.get_actor_bounds(False)
        L.append(" %s tags=%s folder=%s" % (t.get_actor_label(), [str(x) for x in t.tags], t.get_folder_path()))
        for a in acts:
            if a == t: continue
            c2, e2 = a.get_actor_bounds(False)
            if abs(c2.x - c.x) < e.x + e2.x and abs(c2.y - c.y) < e.y + e2.y and abs(c2.z - c.z) < e.z + e2.z:
                d = ((c2.x - c.x) ** 2 + (c2.y - c.y) ** 2 + (c2.z - c.z) ** 2) ** 0.5
                if d < 400:
                    L.append("   overlaps %s mesh=%s centre dist %.1f cm tags=%s folder=%s" % (
                        a.get_actor_label(), a.static_mesh_component.static_mesh.get_name() if a.static_mesh_component.static_mesh else None,
                        d, [str(x) for x in a.tags], a.get_folder_path()))
    # ward-wide: Field actors whose bounds centre coincides (< 5 cm) with another Field actor
    field = [a for a in acts if "Field" in str(a.get_folder_path())]
    from collections import defaultdict
    grid = defaultdict(list)
    for a in field:
        c = a.get_actor_bounds(False)[0]
        grid[(round(c.x / 5), round(c.y / 5), round(c.z / 5))].append(a)
    dups = [v for v in grid.values() if len(v) > 1]
    L.append("Field actors: %d; spots with 2+ actors on the same bounds centre: %d" % (len(field), len(dups)))
    for v in dups[:8]:
        L.append("   " + ", ".join("%s(%s)" % (a.get_actor_label(), a.static_mesh_component.static_mesh.get_name()) for a in v))
    from collections import Counter
    L.append("Field actors by tag: %s" % Counter(str(a.tags[0]) if a.tags else "none" for a in field).most_common(6))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
