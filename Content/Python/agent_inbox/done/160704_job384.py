import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Hope/Blueprints/ABP_Hope_Al'
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    refs = ar.get_referencers(P, opts)
    out.append("referenced by: %s" % [str(r) for r in (refs or [])])
    deps = ar.get_dependencies(P, opts)
    out.append("depends on: %s" % [str(r) for r in (deps or [])])
    for g in call('list_graphs', {'blueprint': {'refPath': P + '.ABP_Hope_Al'}}):
        n = g['refPath'].split(':')[-1]
        try:
            d = str(call('read_graph_dsl', {'graph': {'refPath': g['refPath']}}))
            out.append("=== %s\n%s" % (n, d[:4000]))
        except Exception as e: out.append("%s: %s" % (n, str(e)[:200]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump384.txt", "w", encoding="utf-8").write("\n".join(out))
