import unreal
from collections import Counter
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump690.txt"
L = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    field = [a for a in acts if isinstance(a, unreal.StaticMeshActor) and not a.actor_has_tag("HouseExport")
             and ("_Field" in a.get_actor_label())]
    L.append("non-HouseExport *_Field actors: %d" % len(field))
    meshes = Counter(); folders = Counter(); tags = Counter(); mats = Counter()
    for a in field[:4000]:
        sm = a.static_mesh_component.static_mesh
        meshes[(sm.get_path_name().rsplit("/", 1)[0] if sm else None)] += 1
        folders[str(a.get_folder_path())] += 1
        for t in a.tags: tags[str(t)] += 1
        if sm:
            m = sm.get_material(0)
            mats[m.get_name() if m else None] += 1
    L.append("mesh folders: %s" % meshes.most_common(5))
    L.append("outliner folders: %s" % folders.most_common(5))
    L.append("tags: %s" % tags.most_common(5))
    L.append("materials: %s" % mats.most_common(5))
    for a in field[:5]:
        sm = a.static_mesh_component.static_mesh
        b = a.get_actor_bounds(False)
        L.append("  %s mesh=%s loc=%s bounds_c=%s ext=%s" % (a.get_actor_label(), sm.get_path_name() if sm else None,
                 a.get_actor_location(), b[0], b[1]))
    # HouseExport field houses for comparison
    hf = [a for a in acts if a.actor_has_tag("HouseExport") and "Field" in str(a.get_folder_path())]
    L.append("HouseExport actors in a Field folder: %d" % len(hf))
    fc = Counter(str(a.get_folder_path()) for a in acts if a.actor_has_tag("HouseExport"))
    L.append("HouseExport folders: %s" % fc.most_common(12))
    for a in [x for x in acts if x.actor_has_tag("HouseExport")][:3]:
        L.append("  export %s mesh=%s" % (a.get_actor_label(), a.static_mesh_component.static_mesh.get_path_name()))
    # overlap: do field actors' bounds centres coincide with any HouseExport house centre?
    import math
    grid = {}
    for a in acts:
        if a.actor_has_tag("HouseExport"):
            c = a.get_actor_bounds(False)[0]
            grid.setdefault((int(c.x // 2000), int(c.y // 2000)), []).append(c)
    near = 0
    for a in field:
        c = a.get_actor_bounds(False)[0]
        k = (int(c.x // 2000), int(c.y // 2000))
        hit = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for q in grid.get((k[0] + dx, k[1] + dy), []):
                    if (q.x - c.x) ** 2 + (q.y - c.y) ** 2 < 300 ** 2:
                        hit = True; break
        near += hit
    L.append("field actors within 3 m of a HouseExport house centre: %d / %d" % (near, len(field)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
