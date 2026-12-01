import unreal, sys
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump680.txt"
lines = []
try:
    cands = []
    for name, m in list(sys.modules.items()):
        if m is not None and hasattr(m, "ue_place_houses_stop") and hasattr(m, "_STATE"):
            cands.append((name, m))
    import __main__
    if hasattr(__main__, "ue_place_houses_stop") and not any(m is __main__ for _, m in cands):
        cands.append(("__main__", __main__))
    lines.append("modules: %s" % [n for n, _ in cands])
    for n, m in cands:
        st = m._STATE
        lines.append("%s state: phase=%s job_i=%s made=%s" % (n, st.get("phase"), st.get("job_i"), st.get("made")))
        if st:
            m.ue_place_houses_stop()
            lines.append("%s stopped; state now %s" % (n, dict(m._STATE)))
except Exception:
    import traceback; lines.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(lines))
