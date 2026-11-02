"""Opt-in art-test sky palette; capture before/after and PIE memory compatibility."""
import hashlib
import json
import time
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
OUT = ROOT/'SourceArt/L1/TGJ_L1_20261102/StylizedSky'
OUT.mkdir(parents=True, exist_ok=True)
MAP = '/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
DEST = '/Game/Art/L1/Materials/StylizedSky'
ed = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
eu = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
lib = unreal.MaterialEditingLibrary
assert ed.load_level(MAP)
formal = ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash = hashlib.sha256(formal.read_bytes()).hexdigest()
assert formal_hash == '62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
config_hash = hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()
original = list(scene.get_all_level_actors())

def signature(a):
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
    return dict(transform=[p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z], collision=a.get_actor_enable_collision(),
                tags=[str(t) for t in a.tags], mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
                collision_mode=str(c.get_collision_enabled()) if c else '')

protected = {a.get_name(): signature(a) for a in original}
report = dict(map=MAP, formal_sha256=formal_hash, before_fog=[], shots=[], sky_colors_srgb={
    'zenith':'#91C6DE', 'middle':'#C0DEE7', 'horizon':'#EEEAD6', 'cloud':'#FFF7E6'},
    scope='Art-test sky material, visual-only sphere and distance-fog color; lights/exposure unchanged')
POS = unreal.Vector(650,1600,165)
ROT = unreal.Rotator(pitch=12,yaw=100,roll=0)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(POS, ROT)
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')

def shot(name, world=None):
    unreal.SystemLibrary.execute_console_command(world or eu.get_editor_world(),
        'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')

def make_sky():
    assert not any(a.actor_has_tag('L1PaintedSky') for a in original), 'Sky already applied; use -L1SkyCaptureOnly to repeat captures.'
    path = DEST+'/M_L1_PaintedSky'
    mat=unreal.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_L1_PaintedSky', DEST, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided', True)
    mat.set_editor_property('is_sky', True)
    wp = lib.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -600, 0)
    bright = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 200)
    bright.set_editor_property('parameter_name', 'SkyLuminance')
    bright.set_editor_property('default_value', 8000.0)
    code = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -250, 0)
    code.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    code.set_editor_property('description', 'Shallow blue sky / warm horizon / sparse low-frequency clouds')
    ins=[]
    for name in ['Position','Luminance']:
        item=unreal.CustomInput();item.set_editor_property('input_name',name);ins.append(item)
    code.set_editor_property('inputs',ins)
    # Spherical 3D value noise avoids a UV seam. Clouds remain static and subdued.
    hlsl='''float3 d=normalize(Position); float h=saturate(d.z);
float3 horizon=float3(0.855,0.823,0.672);
float3 middle=float3(0.527,0.730,0.799);
float3 zenith=float3(0.283,0.565,0.730);
float3 sky=lerp(horizon,middle,smoothstep(0.0,0.24,h));
sky=lerp(sky,zenith,smoothstep(0.20,0.90,h));
float noise=0; float weight=0.67;
'''
    for octave, scale in enumerate([7.0, 15.0, 32.0]):
        hlsl += '{ float3 p=d*float3(%s,%s,%s)+float3(12.4,3.1,8.7);\n' % (scale,scale,scale*2.0)
        hlsl += 'float3 i=floor(p), f=frac(p); f=f*f*(3-2*f);\n'
        for z in range(2):
            for y in range(2):
                for x in range(2):
                    hlsl += 'float n%d%d%d=frac(sin(dot(i+float3(%d,%d,%d),float3(127.1,311.7,74.7)))*43758.5453);\n' % (x,y,z,x,y,z)
        hlsl += 'float v=lerp(lerp(lerp(n000,n100,f.x),lerp(n010,n110,f.x),f.y),lerp(lerp(n001,n101,f.x),lerp(n011,n111,f.x),f.y),f.z); noise+=v*weight; weight*=0.37; }\n'
    hlsl+='''float clouds=smoothstep(0.63,0.73,noise)*smoothstep(0.06,0.17,h)*(1-smoothstep(0.65,0.95,h));
float3 cloud=lerp(float3(0.70,0.77,0.78),float3(1.0,0.93,0.79),smoothstep(0.65,0.82,noise));
return lerp(sky,cloud,clouds*0.8)*Luminance;'''
    code.set_editor_property('code',hlsl)
    assert lib.connect_material_expressions(wp,'',code,'Position')
    assert lib.connect_material_expressions(bright,'',code,'Luminance')
    assert lib.connect_material_property(code,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    assert assets.save_loaded_asset(mat)
    actor = scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
    actor.set_actor_label('L1_PaintedSky');actor.set_folder_path('L1_ArtTest/11_SkyLighting')
    actor.tags=[unreal.Name('VisualOnly'),unreal.Name('NoCollision'),unreal.Name('L1PaintedSky')]
    actor.set_actor_scale3d(unreal.Vector(10000,10000,10000))
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'))
    comp.set_material(0,mat);comp.set_cast_shadow(False)
    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);actor.set_actor_enable_collision(False)
    for a in original:
        if isinstance(a,unreal.ExponentialHeightFog):
            c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            report['before_fog'].append(dict(actor=a.get_actor_label(),color=str(c.get_editor_property('fog_inscattering_luminance')),density=c.get_editor_property('fog_density'),start=c.get_editor_property('start_distance')))
            c.set_editor_property('fog_inscattering_luminance',unreal.LinearColor(.68,.70,.64,1))
    report['unexpected_actor_changes']=[dict(actor=a.get_name(),before=protected[a.get_name()],after=signature(a)) for a in original if signature(a)!=protected[a.get_name()]]
    assert not report['unexpected_actor_changes'], str(report['unexpected_actor_changes'])
    assert ed.save_current_level()
    report['protected_actor_count']=len(protected)
    report['material']=path
    report['sky_luminance']=8000
    report['formal_unchanged']=hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    report['startup_config_unchanged']=hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()==config_hash
    assert report['formal_unchanged'] and report['startup_config_unchanged']
    (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

capture_only='L1SkyCaptureOnly' in unreal.SystemLibrary.get_command_line()
if capture_only:
    report=json.loads((OUT/'report.json').read_text(encoding='utf-8'))
    report['shots']=[]
state={'stage':3 if capture_only else 0,'at':time.monotonic()}

def tick(dt):
    if state.get('busy',False):
        return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']; stage=state['stage']
        if stage==0 and elapsed>25:
            shot('00_before_editor');state.update(stage=1,at=time.monotonic())
        elif stage==1 and elapsed>4:
            make_sky();state.update(stage=2,at=time.monotonic())
        elif stage==2 and elapsed>35:
            shot('01_after_editor');state.update(stage=3,at=time.monotonic())
        elif stage==3 and elapsed>5:
            ed.editor_request_begin_play();state.update(stage=4,at=time.monotonic())
        elif stage==4 and elapsed>18:
            world=eu.get_game_world();assert world
            director=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMDirector))
            director.start_game()
            player=unreal.GameplayStatics.get_player_character(world,0)
            assert player,'PIE player not spawned'
            state.update(world=world,director=director,player=player)
            player.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
            pc=unreal.GameplayStatics.get_player_controller(world,0)
            camera=player.get_component_by_class(unreal.CameraComponent)
            player.set_actor_location(POS-camera.get_editor_property('relative_location'),False,True)
            pc.set_control_rotation(ROT)
            state.update(stage=5,at=time.monotonic())
        elif stage in (5,6,7):
            player=state['player']; d=state['director'];world=state['world']
            src=player.get_component_by_class(unreal.CameraComponent)
            player.set_actor_location(POS-src.get_editor_property('relative_location'),False,True)
            unreal.GameplayStatics.get_player_controller(world,0).set_control_rotation(ROT)
            if elapsed>8:
                name={5:'02_reality_runtime',6:'03_memory_runtime',7:'04_return_reality_runtime'}[stage]
                shot(name,world)
                report['shots'].append(dict(name=name,world=str(d.get_editor_property('world')),weight=src.get_editor_property('post_process_blend_weight'),blend=d.get_editor_property('memory_look_blend')))
                state.update(stage=stage+3,at=time.monotonic())
        elif stage in (8,9) and elapsed>4:
            mirror=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(state['world'],unreal.WMNode) if str(a.get_editor_property('id'))=='M1')
            state['player'].set_actor_location(mirror.get_actor_location()+unreal.Vector(100,0,0),False,True)
            state['director'].use_node(mirror)
            state.update(stage=stage-2,at=time.monotonic())
        elif stage==10 and elapsed>5:
            report['reality_memory_reality_weights']=[s['weight'] for s in report['shots']]
            assert report['reality_memory_reality_weights']==[0.0,1.0,0.0]
            report['runtime_pass']=True
            (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            ed.editor_request_end_play();state.update(stage=11,at=time.monotonic())
        elif stage==11 and elapsed>4:
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.log('L1_STYLIZED_SKY_OK')
            unreal.SystemLibrary.quit_editor()
    except Exception as exc:
        import traceback
        (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        (OUT/'error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        unreal.log_error(str(exc));unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.quit_editor()
    finally:
        state['busy']=False

handle=unreal.register_slate_post_tick_callback(tick)
