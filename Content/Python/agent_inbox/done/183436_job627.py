import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump627.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ex = os.path.join(os.path.abspath(unreal.Paths.project_saved_dir()), 'AgentExport', 'masks'); os.makedirs(ex, exist_ok=True)
    st = unreal.load_asset('/Game/Houses/MaskArray').get_editor_property('source_textures')
    for i in (2, 11, 12, 13 * 5 + 2, 13 * 5 + 11):
        t = st[i]
        fn = os.path.join(ex, "%03d_%s_%s.png" % (i, t.get_path_name().split('/')[-2], t.get_name()))
        k = unreal.AssetExportTask(); k.object = t; k.filename = fn; k.automated = True; k.prompt = False; k.replace_identical = True
        log("%s -> %s" % (fn, unreal.Exporter.run_asset_export_task(k)))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
