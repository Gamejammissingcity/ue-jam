"""Add reversible, collision-free L2 cloud platform trim; never rebuild the route."""
import unreal as u
import json, math
from pathlib import Path
root = Path(u.Paths.project_dir()).resolve()
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert levels.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
original = list(actors.get_all_level_actors())
pieces = [a for a in original if isinstance(a, u.WML2CloudPiece)]
assert len(pieces) > 30, 'Expected existing cloud route'
backup = root / 'Artifacts/L2CloudArtBackup'
backup.mkdir(parents=True, exist_ok=True)
mapfile = root / 'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap'
backupfile = backup / 'L2_Apothecary.before-trim.umap'
if not backupfile.exists():
    backupfile.write_bytes(mapfile.read_bytes())
def signature(a):
    return [(a.get_actor_location().x,a.get_actor_location().y,a.get_actor_location().z), (a.get_actor_scale3d().x,a.get_actor_scale3d().y,a.get_actor_scale3d().z), str(a.kind), (a.size.x,a.size.y,a.size.z), str(a.requires_flag), str(a.sets_flag), a.duration, a.delay, (a.motion.x,a.motion.y,a.motion.z), a.period, a.boost, a.world_filter, a.index]
before = {a.get_name(): signature(a) for a in pieces}
for a in original:
    if a.actor_has_tag('L2CloudArtTrim'):
        actors.destroy_actor(a)
base = '/Game/Art/L2/CloudTrim'
lib = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
def material(name, color):
    path = base + '/M_V4_' + name
    m = u.load_asset(path)
    if not m:
        m = tools.create_asset('M_V4_' + name, base, u.Material, u.MaterialFactoryNew())
        c = lib.create_material_expression(m, u.MaterialExpressionConstant3Vector)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
        c.constant = u.LinearColor(*color, 1)
        fill = lib.create_material_expression(m,u.MaterialExpressionConstant3Vector)
        fill.constant = u.LinearColor(*(v*4000 for v in color), 1)
        lib.connect_material_property(c, '', u.MaterialProperty.MP_BASE_COLOR)
        lib.connect_material_property(fill, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
        rough = lib.create_material_expression(m, u.MaterialExpressionConstant)
        rough.r = .8
        lib.connect_material_property(rough, '', u.MaterialProperty.MP_ROUGHNESS)
        lib.recompile_material(m)
        u.EditorAssetLibrary.save_loaded_asset(m)
    return m
mats = {k: material(k, c) for k, c in {'Ivory':(.24,.30,.33), 'Gold':(.35,.16,.03), 'Cyan':(.06,.28,.32), 'Violet':(.55,.19,.72), 'Green':(.2,.7,.35)}.items()}
cube = u.load_asset('/Engine/BasicShapes/Cube')
sphere = u.load_asset('/Engine/BasicShapes/Sphere')
cloud_director=next(a for a in original if isinstance(a,u.WML2CloudDirector))
route=[s.get_editor_property('position') for s in cloud_director.get_editor_property('route')]
count = 0
def trim(owner, name, offset, size, color, yaw=0, shape=None):
    global count
    a = actors.spawn_actor_from_class(u.StaticMeshActor, owner.get_actor_location())
    a.set_actor_label('CloudTrim_' + str(owner.id) + '_' + name)
    a.tags = [u.Name('L2CloudArtTrim'),u.Name('Memory'),u.Name('NoCollision')]
    a.set_folder_path('L2/Art/CloudTrim')
    c = a.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(shape or cube)
    c.set_material(0, mats[color])
    c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    a.set_actor_enable_collision(False)
    a.attach_to_actor(owner, '', u.AttachmentRule.KEEP_WORLD, u.AttachmentRule.KEEP_WORLD, u.AttachmentRule.KEEP_WORLD, False)
    # Authored actors use scaled meshes: convert offsets to parent local space.
    scale = owner.get_actor_scale3d()
    a.set_actor_relative_location(u.Vector(offset[0]/scale.x, offset[1]/scale.y, offset[2]/scale.z), False, False)
    a.set_actor_scale3d(u.Vector(size[0]/100, size[1]/100, size[2]/100))
    a.set_actor_rotation(u.Rotator(0,yaw,0), False)
    count += 1
for p in pieces:
    kind = p.kind
    if kind not in (u.L2CloudKind.PLATFORM, u.L2CloudKind.TIMED, u.L2CloudKind.CHECKPOINT, u.L2CloudKind.SPRING):
        continue
    if kind == u.L2CloudKind.TIMED or str(p.requires_flag) not in ('None',''):
        continue
    w, d, h = p.size.x, p.size.y, p.size.z
    color = 'Cyan' if kind in (u.L2CloudKind.TIMED,u.L2CloudKind.CHECKPOINT) else 'Green' if kind == u.L2CloudKind.SPRING else 'Gold'
    p.mesh.set_material(0,mats['Cyan' if kind == u.L2CloudKind.CHECKPOINT else 'Green' if kind == u.L2CloudKind.SPRING else 'Ivory'])
    # Small sculpted undersides keep the original flat collision surface.
    for j,(x,y) in enumerate([(-.24,-.18),(.24,-.14),(0,.22)]):
        trim(p,'CloudBase'+str(j),(w*x,d*y,-h/2-22),(w*.68,d*.65,90),'Ivory',shape=sphere)
    center=p.get_actor_location()+u.Vector(0,0,h/2+90)
    nearest=min(range(len(route)),key=lambda i:(route[i]-center).length())
    following=next((r for r in route[nearest+1:] if (r-route[nearest]).length()>150),None)
    if following:
        delta=following-route[nearest]
        yaw=math.degrees(math.atan2(delta.y,delta.x))
        # Two inset strokes form a forward chevron.
        for sign in (-1,1):
            angle=math.radians(yaw)
            ox=-18*math.cos(angle)-sign*18*math.sin(angle)
            oy=-18*math.sin(angle)+sign*18*math.cos(angle)
            trim(p,'Direction'+str(sign),(ox,oy,h/2+1),(65,13,2),'Gold',yaw-sign*35)
    # Trim remains inside the existing footprint and just below its landing surface.
    for sign in (-1,1):
        trim(p, 'EdgeX'+str(sign), (0,sign*(d/2-9),h/2-4), (w-16,10,6), color)
        trim(p, 'EdgeY'+str(sign), (sign*(w/2-9),0,h/2-4), (10,d-16,6), color)
    if kind == u.L2CloudKind.CHECKPOINT:
        for yaw in (0,90):
            trim(p, 'SafeCross'+str(yaw), (0,0,h/2+.4), (90,16,1), 'Ivory',yaw)
    elif kind == u.L2CloudKind.TIMED:
        for x in (-35,0,35):
            trim(p,'TimerTick'+str(x),(x,0,h/2+.4),(12,55,1),'Ivory')
changes = {p.get_name():[before[p.get_name()],signature(p)] for p in pieces if signature(p) != before[p.get_name()]}
assert not changes, str(changes)
assert levels.save_current_level()
report = {'pieces_preserved':len(pieces),'trim_actors':count,'collision':'disabled','route_properties_unchanged':True,'backup':str(backupfile)}
(root/'Artifacts/L2-cloud-trim-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('L2_CLOUD_TRIM_OK '+json.dumps(report))

