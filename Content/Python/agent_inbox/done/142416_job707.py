import unreal
OUTDIR = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bp_"
BPS = ["/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit",
       "/Game/ThirdPerson/Blueprints/BP_PlayerController", "/Game/Menus/WB_SetTime", "/Game/Menus/DayButton",
       "/Game/NightSky/BP_DayNightCycle", "/Game/Menus/WB_MainMenu", "/Game/Maps/Menus/BP_MainMenuGmamemode",
       "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Sewers/BP_SewerNode", "/Game/Weather/BP_WeatherManager"]
LOG = []


def pin_info(p):
    out = {}
    for fn in ("get_name", "get_pin_name", "pin_name"):
        try:
            v = getattr(p, fn)() if callable(getattr(p, fn, None)) else getattr(p, fn)
            out["name"] = str(v); break
        except Exception:
            pass
    for fn in ("get_direction", "direction"):
        try:
            v = getattr(p, fn)() if callable(getattr(p, fn, None)) else getattr(p, fn)
            out["dir"] = str(v); break
        except Exception:
            pass
    for fn in ("get_default_value", "default_value", "get_default_as_string"):
        try:
            v = getattr(p, fn)() if callable(getattr(p, fn, None)) else getattr(p, fn)
            out["def"] = str(v); break
        except Exception:
            pass
    for fn in ("get_default_object", "default_object"):
        try:
            v = getattr(p, fn)() if callable(getattr(p, fn, None)) else getattr(p, fn)
            if v: out["obj"] = v.get_path_name()
            break
        except Exception:
            pass
    for fn in ("get_linked_to", "linked_to", "get_links"):
        try:
            v = getattr(p, fn)() if callable(getattr(p, fn, None)) else getattr(p, fn)
            ls = []
            for q in v:
                try:
                    on = q.get_owning_node() if hasattr(q, "get_owning_node") else q.owning_node
                    ls.append("%s.%s" % (on.get_name(), pin_info_name(q)))
                except Exception:
                    ls.append(str(q))
            out["links"] = ls; break
        except Exception:
            pass
    return out


def pin_info_name(q):
    for fn in ("get_name", "get_pin_name", "pin_name"):
        try:
            v = getattr(q, fn)() if callable(getattr(q, fn, None)) else getattr(q, fn)
            return str(v)
        except Exception:
            pass
    return "?"


for path in BPS:
    try:
        bp = unreal.load_asset(path)
        if not bp:
            LOG.append("missing " + path); continue
        name = path.split("/")[-1]
        lines = ["# " + path]
        nodes = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(path + ".")]
        # group by graph
        byg = {}
        for n in nodes:
            g = n.get_outer()
            byg.setdefault(g.get_name(), []).append(n)
        first = True
        for gname, ns in byg.items():
            lines.append("\n## GRAPH " + gname)
            def _pos(n):
                try:
                    q = n.get_node_pos()
                    return (q.y, q.x)
                except Exception:
                    return (0, 0)
            ns.sort(key=_pos)
            for n in ns:
                try:
                    title = str(n.get_node_title()).replace("\n", " / ")
                except Exception:
                    title = "?"
                lines.append("- %s [%s] '%s'" % (n.get_name(), n.get_class().get_name(), title))
                try:
                    pins = n.list_all_pins()
                except Exception as e:
                    pins = []
                    lines.append("    (pins: %s)" % e)
                if first and pins:
                    lines.append("    PIN DIR: " + ", ".join(x for x in dir(pins[0]) if not x.startswith("_")))
                    first = False
                for p in pins:
                    pi = pin_info(p)
                    if pi.get("links") or (pi.get("def") not in (None, "", "None")) or pi.get("obj"):
                        lines.append("    %s %s def=%s obj=%s -> %s" % (pi.get("dir", "?")[-6:], pi.get("name"), pi.get("def"), pi.get("obj"), pi.get("links")))
        open(OUTDIR + name + ".txt", "w", encoding="utf-8").write("\n".join(lines))
        LOG.append("ok %s nodes=%d" % (name, len(nodes)))
    except Exception:
        import traceback; LOG.append("ERROR %s %s" % (path, traceback.format_exc()))
open(OUTDIR + "_log.txt", "w").write("\n".join(LOG))
