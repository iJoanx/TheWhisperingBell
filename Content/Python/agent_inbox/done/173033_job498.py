import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump498.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    P = '/Game/Menus/WB_Options.WB_Options'
    try: log("vars: %s" % call('list_variables', {'blueprint': {'refPath': P}}))
    except Exception as e: log("vars err %s" % str(e)[:150])
    wb = unreal.load_asset('/Game/Menus/WB_Options')
    try:
        tree = wb.get_editor_property('widget_tree')
        ws = tree.get_all_widgets() if hasattr(tree, 'get_all_widgets') else []
        log("widgets: %s" % [(w.get_name(), w.get_class().get_name()) for w in ws])
    except Exception as e: log("tree err %s" % str(e)[:200])
    for g in call('list_graphs', {'blueprint': {'refPath': P}}):
        r = g['refPath']; log("==== " + r.split(':')[-1])
        try: log(dumpnodes(r))
        except Exception as e: log("ERR %s" % str(e)[:150])
    # where is the options menu created from?
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    refs = ar.get_referencers('/Game/Menus/WB_Options', unreal.AssetRegistryDependencyOptions())
    log("referenced by: %s" % refs)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
