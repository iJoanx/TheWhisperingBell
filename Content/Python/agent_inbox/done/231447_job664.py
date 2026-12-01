import unreal, re
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump664.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen = {}; stack = []
    for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL'):
        n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
        if n: stack.append(n)
    while stack:
        e = stack.pop()
        if e.get_name() in seen: continue
        seen[e.get_name()] = e
        stack += [x for x in lib.get_inputs_for_material_expression(mat, e) if x]
    for e in seen.values():
        if isinstance(e, unreal.MaterialExpressionCustom):
            code = e.get_editor_property('code')
            d = e.get_editor_property('description')
            lines = [l.strip() for l in code.split("\n") if re.search(r"cls|class|Barn|10\.|== *10|> *9", l, re.I)]
            log("== custom %s (%d lines)" % (d, code.count("\n")))
            for l in lines[:25]: log("   " + l[:160])
    open(D + "zz_pixel_code.hlsl", "w", encoding="utf-8").write("\n\n//////\n\n".join(e.get_editor_property('code') for e in seen.values() if isinstance(e, unreal.MaterialExpressionCustom)))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
