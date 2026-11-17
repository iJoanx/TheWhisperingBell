import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump561.txt", "w", encoding="utf-8").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary
SUSPECT = ('VertexColor', 'ObjectPositionWS', 'ObjectBounds', 'ObjectLocalBounds', 'LocalPosition', 'ObjectOrientation', 'PerInstanceRandom', 'PreSkinnedLocalPosition', 'PreSkinnedNormal', 'ObjectRadius', 'WorldPosition', 'TextureCoordinate', 'VertexNormalWS', 'PixelNormalWS')
def scan(mat, seen, depth=0):
    base = mat
    while isinstance(base, unreal.MaterialInstance):
        base = base.get_editor_property('parent')
    if base is None or base.get_path_name() in seen: return seen.get(base.get_path_name() if base else '', [])
    found = Counter()
    try:
        for p in [x for x in dir(unreal.MaterialProperty) if x.startswith('MP_')]:
            pass
        # walk all expressions reachable from outputs via the editing library
        stack = []
        for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY_MASK', 'MP_SPECULAR', 'MP_METALLIC'):
            n = MEL.get_material_property_input_node(base, getattr(unreal.MaterialProperty, p))
            if n: stack.append(n)
        visited = set()
        while stack:
            e = stack.pop()
            if e is None or e.get_name() in visited: continue
            visited.add(e.get_name())
            cn = e.get_class().get_name().replace('MaterialExpression', '')
            if cn in SUSPECT:
                extra = ''
                if cn == 'TextureCoordinate':
                    try: extra = '(UV%d)' % e.get_editor_property('coordinate_index')
                    except Exception: pass
                found[cn + extra] += 1
            if cn == 'MaterialFunctionCall':
                f = e.get_editor_property('material_function'); found['fn:' + (f.get_name() if f else '?')] += 1
            try: stack.extend(MEL.get_inputs_for_material_expression(base, e))
            except Exception: pass
    except Exception as ex: found['ERR ' + str(ex)[:60]] += 1
    seen[base.get_path_name()] = dict(found)
    return seen[base.get_path_name()]
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    towers = []
    for a in acts:
        if a.get_class().get_name() != 'StaticMeshActor': continue
        sm = a.static_mesh_component.get_editor_property('static_mesh')
        if not sm: continue
        if 'tower' in (a.get_actor_label() + sm.get_name()).lower(): towers.append((a, sm))
    log("tower-like actors: %d ; meshes: %s" % (len(towers), Counter(sm.get_name() for _, sm in towers).most_common(15)))
    seen = {}
    mats = Counter()
    for a, sm in towers:
        comp = a.static_mesh_component
        for i in range(comp.get_num_materials()):
            m = comp.get_material(i)
            if m: mats[m.get_path_name()] += 1
    for mp, n in mats.most_common(12):
        m = unreal.load_object(None, mp)
        base = m
        while isinstance(base, unreal.MaterialInstance): base = base.get_editor_property('parent')
        log("\n%s (used %dx) base=%s" % (mp.split('.')[-1], n, base.get_name() if base else None))
        log("   uses: %s" % scan(m, seen))
    # UV channel counts of tower meshes
    for name, sm in list({sm.get_name(): sm for _, sm in towers}.items())[:8]:
        try: log("mesh %s: UV channels LOD0=%d, LODs=%d" % (name, sm.get_num_uv_channels(0), sm.get_num_lods()))
        except Exception as e: log("mesh %s: %s" % (name, str(e)[:80]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
