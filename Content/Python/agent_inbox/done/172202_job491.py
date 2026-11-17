import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/ThirdPerson/Blueprints/CBP_PC_Hope'
bp = unreal.load_asset(P)
cmc = unreal.get_default_object(bp.generated_class()).get_editor_property('character_movement')
open(D + "dump491.txt", "w").write("after compile: ignore=%s accept=%s" % (cmc.get_editor_property('ignore_client_movement_error_checks_and_correction'), cmc.get_editor_property('server_accept_client_authoritative_position')))
