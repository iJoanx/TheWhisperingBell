import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox"
OUT = D + r"\dump828.txt"
L = []
try:
    mf = unreal.load_asset("/Game/Weather/MF_WeatherSurface")
    e = unreal.load_object(None, "/Game/Weather/MF_WeatherSurface.MF_WeatherSurface:MaterialExpressionCustom_0")
    old = e.get_editor_property("code")
    open(D + r"\bak828_MF_WeatherSurface_Custom0.hlsl", "w", encoding="utf-8").write(old)
    new = open(D + r"\weather_surface_828.hlsl", encoding="utf-8").read()
    mf.modify()
    e.modify()
    e.set_editor_property("code", new)
    unreal.MaterialEditingLibrary.update_material_function(mf)
    L.append("code replaced (%d -> %d chars), function updated" % (len(old), len(new)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
