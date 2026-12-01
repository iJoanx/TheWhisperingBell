import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump644.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cx, cy = -45725.55, 45755.82
    rows = []
    for a in EAS.get_all_level_actors():
        try:
            o, e = a.get_actor_bounds(False)
        except Exception:
            continue
        if abs(o.x - cx) > 4000 or abs(o.y - cy) > 4000: continue
        mesh = ""
        try:
            for c in a.get_components_by_class(unreal.StaticMeshComponent)[:2]:
                sm = c.get_editor_property('static_mesh'); mesh += (sm.get_name() if sm else "-") + " "
        except Exception: pass
        if mesh.startswith("SM_Houses_") and "Block0629" not in mesh: continue
        rows.append((a.get_actor_label(), a.get_class().get_name(), mesh.strip(), [round(o.x), round(o.y), round(o.z)], [round(e.x), round(e.y), round(e.z)]))
    rows.sort(key=lambda r: (r[3][0]-cx)**2 + (r[3][1]-cy)**2)
    for r in rows[:60]: log(r)
    log("n=%d" % len(rows))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
