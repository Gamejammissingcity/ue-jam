"""Create a disposable, isolated playable prototype map; preserve all existing maps."""
import unreal

ROOT = '/Game/Jam/Prototype'
PATH = ROOT + '/L_CorePlayground'
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if assets.does_asset_exist(PATH):
    raise RuntimeError('Map already exists; do not overwrite teammate work: ' + PATH)
if not levels.new_level(PATH):
    raise RuntimeError('Failed to create test map')

cube = unreal.load_asset('/Engine/BasicShapes/Cube')


def box(label, location, scale):
    obj = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*location))
    obj.set_actor_label(label)
    obj.static_mesh_component.set_static_mesh(cube)
    obj.set_actor_scale3d(unreal.Vector(*scale))
    return obj


def spawn(name, label, position, yaw=0):
    cls = unreal.load_class(None, ROOT + '/' + name + '.' + name + '_C')
    if not cls:
        raise RuntimeError('Missing ' + name)
    obj = actors.spawn_actor_from_class(cls, unreal.Vector(*position), unreal.Rotator(0, yaw, 0))
    obj.set_actor_label(label)
    return obj


def body(obj, scale):
    mesh = obj.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_static_mesh(cube)
    mesh.set_relative_scale3d(unreal.Vector(*scale))
    mesh.set_collision_profile_name('BlockAll')


def sign(text, position):
    obj = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(*position), unreal.Rotator(0, 180, 0))
    obj.text_render.set_text(text)
    obj.text_render.set_world_size(30)
    obj.set_actor_label('Guide_' + text[:30])


box('MainFloor', (600, 0, -50), (40, 30, 1))
box('RearWall', (-500, 0, 150), (1, 30, 3))
actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 100))
npc = spawn('BP_NPCPrototype', 'NPC_OfflineDialogue', (220, -160, 80))
body(npc, (0.7, 0.7, 1.6))
mirror = spawn('BP_WaterMirror', 'Mirror_A_LockedUntilLever', (500, 0, 100))
body(mirror, (0.2, 1.4, 2))
mirror.set_editor_property('Enabled', False)
lever = spawn('BP_LeverPrototype', 'Lever_EnablesMirrorA', (240, 160, 60))
body(lever, (0.5, 0.5, 1.2))
lever.set_editor_property('Mirror', mirror)
arrival = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(1000, 0, 100))
arrival.set_actor_label('Mirror_A_SafeDestination')
mirror.set_editor_property('Destination', arrival)
return_mirror = spawn('BP_WaterMirror', 'Mirror_B_Return', (1250, 0, 100))
body(return_mirror, (0.2, 1.4, 2))
home = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(0, 0, 100))
home.set_actor_label('Mirror_B_SafeDestination')
return_mirror.set_editor_property('Destination', home)

# A single non-overlapping region makes camera transition and static jump tests repeatable.
trigger = spawn('BP_CameraModeTrigger', 'ThirdPersonJumpZone', (1100, -700, 200))
trigger.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(600, 350, 300))
for i in range(5):
    box('JumpPlatform_' + str(i + 1), (650 + i * 230, -700, 20 + (i % 2) * 50), (1.5, 2, 0.4))
sign('NPC: look at the block and press E', (300, -250, 240))
sign('Lever: activates the first mirror once', (300, 150, 220))
sign('Mirror A -> arrival; Mirror B -> start', (700, 0, 300))
sign('Walk into jump zone for third-person', (700, -550, 250))
light = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 600))
light.set_actor_rotation(unreal.Rotator(-50, -30, 0), False)
actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', unreal.load_class(None, ROOT + '/BP_PrototypeGameMode.BP_PrototypeGameMode_C'))
if not levels.save_current_level():
    raise RuntimeError('Failed to save test map')
unreal.log('JAM_DAY3_MAP_OK')
