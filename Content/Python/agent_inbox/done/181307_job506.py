import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
W = '/Game/Menus/WB_Options.WB_Options:WidgetTree.'
def o(n): return unreal.load_object(None, W + n)
def copy(dst, src, props):
    for p in props:
        try: dst.set_editor_property(p, src.get_editor_property(p))
        except Exception as e: out.append("  %s.%s: %s" % (dst.get_name(), p, str(e)[:80]))
try:
    wb = unreal.load_asset('/Game/Menus/WB_Options'); wb.modify()
    TPROPS = ('font', 'color_and_opacity', 'shadow_offset', 'shadow_color_and_opacity', 'justification')
    SPROPS = ('padding', 'horizontal_alignment', 'vertical_alignment', 'size')
    # label like "Resolution"
    lab, ref = o('AnimStyleLabel'), o('TextBlock'); lab.modify()
    copy(lab, ref, TPROPS); lab.set_editor_property('text', unreal.Text('Animation'))
    copy(lab.get_editor_property('slot'), ref.get_editor_property('slot'), SPROPS)
    # value text like ResolutionText
    val, ref = o('AnimStyleText'), o('ResolutionText'); val.modify()
    copy(val, ref, TPROPS); val.set_editor_property('text', unreal.Text('Smooth'))
    copy(val.get_editor_property('slot'), ref.get_editor_property('slot'), SPROPS)
    # buttons + arrows like the resolution ones
    for nb, rb, na, ra, ch in (('Button_AnimLeft', 'Button_ResolutionLeft', 'AnimLeftArrow', 'TextBlock_7', '<'), ('Button_AnimRight', 'Button_ResolutionRight', 'AnimRightArrow', 'TextBlock_3', '>')):
        b, r = o(nb), o(rb); b.modify()
        copy(b, r, ('background_color', 'widget_style', 'color_and_opacity', 'is_focusable'))
        copy(b.get_editor_property('slot'), r.get_editor_property('slot'), SPROPS)
        a, ra_ = o(na), o(ra); a.modify()
        copy(a, ra_, TPROPS); a.set_editor_property('text', unreal.Text(ch))
        copy(a.get_editor_property('slot'), ra_.get_editor_property('slot'), ('padding', 'horizontal_alignment', 'vertical_alignment'))
    copy(o('AnimStyleRow').get_editor_property('slot'), o('HorizontalBox').get_editor_property('slot'), SPROPS)
    out.append("styled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump506.txt", "w").write("\n".join(out))
