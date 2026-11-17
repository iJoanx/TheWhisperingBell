import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump458.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    cu = [e for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom) if e.get_outer() == mat][0]
    code = cu.get_editor_property('code')
    code = code.replace('float line =', 'float contactLine =').replace('max(line, hug)', 'max(contactLine, hug)')
    cu.set_editor_property('code', code)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    log("renamed line -> contactLine, recompiled (not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1200:])
print("ok")
