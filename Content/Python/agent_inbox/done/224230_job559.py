import unreal
from collections import Counter, defaultdict
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump559.txt", "w", encoding="utf-8").write("\n".join(out))
KEEP_CLASSES = ('PostProcessVolume', 'RuntimeVirtualTextureVolume', 'PlayerStart', 'WorldDataLayers', 'WorldPartitionMiniMap', 'BP_DayNightCycle_C')
KEEP_LABELS = ('WaterdeepWater', 'OutsideWaterdeeptest', 'Dirt_Mask_000', 'Grass_Mask_00', 'Cloud')
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    # A) spatial loading
    flipped = Counter(); kept = []
    for a in acts:
        top = str(a.get_folder_path()).split('/')[0]
        if top in ('Sewers', 'Sky', 'Water'): continue
        try:
            if a.get_editor_property('is_spatially_loaded'): continue
        except Exception: continue
        cls = a.get_class().get_name(); lbl = a.get_actor_label()
        if cls in KEEP_CLASSES or lbl in KEEP_LABELS:
            kept.append(lbl); continue
        a.modify(); a.set_editor_property('is_spatially_loaded', True)
        flipped[top if top != 'None' else '(no folder)'] += 1
    log("made spatially loaded: %s" % dict(flipped))
    log("left always-loaded on purpose: %s" % kept)
    # B) how much do meshes repeat?
    per_mesh = Counter(); per_folder = defaultdict(Counter)
    for a in acts:
        if a.get_class().get_name() != 'StaticMeshActor': continue
        if not a.get_editor_property('enable_auto_lod_generation'): continue
        sm = a.static_mesh_component.get_editor_property('static_mesh')
        if not sm: continue
        top = str(a.get_folder_path()).split('/')[0]
        per_mesh[sm.get_name()] += 1; per_folder[top][sm.get_name()] += 1
    total = sum(per_mesh.values())
    log("\nHLOD static meshes: %d actors, %d unique meshes, avg %.1f uses per mesh" % (total, len(per_mesh), total / max(len(per_mesh), 1)))
    log("used once: %d meshes ; used 10+ times: %d meshes covering %d actors" % (sum(1 for v in per_mesh.values() if v == 1), sum(1 for v in per_mesh.values() if v >= 10), sum(v for v in per_mesh.values() if v >= 10)))
    log("most repeated: %s" % per_mesh.most_common(12))
    for f, c in per_folder.items():
        log("  %s: %d actors / %d unique" % (f, sum(c.values()), len(c)))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
