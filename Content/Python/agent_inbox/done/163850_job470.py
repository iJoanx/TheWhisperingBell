import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump470.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    vals = {'FoamStrength': 0.0, 'BodyStrength': 0.0, 'HugStrength': 0.0, 'Steps': 0.0, 'PixelSize': 0.1, 'LineStrength': 1.0, 'LineWidth': 3.0}
    for e in unreal.ObjectIterator(unreal.MaterialExpressionScalarParameter):
        if e.get_outer() == mat:
            n = str(e.get_editor_property('parameter_name'))
            if n in vals: e.set_editor_property('default_value', vals[n])
    unreal.MaterialEditingLibrary.recompile_material(mat)
    log("rim only: halo/body/hug foam 0, pixel grid + steps off, line width 3 cm (recompiled, not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1200:])
print("ok")
