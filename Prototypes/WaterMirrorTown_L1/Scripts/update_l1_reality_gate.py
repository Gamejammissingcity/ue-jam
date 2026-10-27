"""Apply the revised L1 loop only; never load or edit L2/L3."""
import unreal as u
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge')
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
all_actors=sub.get_all_level_actors()
by_label={a.get_actor_label():a for a in all_actors}
nodes={str(a.get_editor_property('id')):a for a in all_actors if isinstance(a,u.WMNode)}
def tags(a,world):
    ts=[str(t) for t in a.tags if str(t) not in ('Reality','Memory')]
    if world:ts.append(world)
    a.set_editor_property('tags',[u.Name(t) for t in ts])
for a in all_actors:
    ts=[str(t) for t in a.tags]
    if 'Boat' in ts:tags(a,None) # Same moored obstacle and final downstream position in both worlds.
    if any(t in ts for t in ('Gate','Wheel','Flow')):tags(a,'Reality')
for name in ('Visual_GateL1','Label_GateL1'):
    if name in by_label:tags(by_label[name],'Reality')
nodes['GateL1'].set_editor_property('world_filter',0)
nodes['GateL1'].set_editor_property('display_name','操作现实水闸')
nodes['GateL1'].set_editor_property('requires_flag',u.Name(''))
nodes['BoatNote'].set_editor_property('text','记忆中的桥仍然完整，但渡口的小船挡住窄道。回到现实打开水车旁的水闸，放走小船，再来走过旧桥。')
nodes['BridgeNote'].set_editor_property('text','现实桥面中央断裂。先进入记忆看看完整旧桥；现实的水闸可以恢复河流。')
nodes['ExitL1'].set_editor_property('display_name','收集远岸线索后完成 L1')
def node(id,kind,pos,**kwargs):
    a=nodes.get(id)
    if not a:a=sub.spawn_actor_from_class(u.WMNode,u.Vector(*pos));a.set_actor_label(id)
    a.set_actor_location(u.Vector(*pos),False,False)
    a.set_editor_property('id',u.Name(id));a.set_editor_property('kind',getattr(u.WMKind,kind))
    for k,v in kwargs.items():a.set_editor_property(k,v)
    a.set_folder_path('Gameplay')
    return a
node('ObserveBridgeL1','ROUTE',(1100,600,90),world_filter=1,requires_flag=u.Name('bL1EnteredMemory'),sets_flag=u.Name('bL1BridgeObserved'),extent=u.Vector(220,180,130))
clue_text='远岸渡口记录\n旧桥曾连接旅店与桥西药铺。\n恢复水流后，小船驶向下游，桥头通路重新开放。\n\n你在现实的远岸找到这页记录，并将它记入线索日志。'
node('ClueL1','CLUE',(-2150,-1450,90),world_filter=0,requires_flag=u.Name('bL1Returned'),sets_flag=u.Name('bL1ClueCollected'),display_name='收集远岸渡口记录',text=clue_text)
if 'Visual_ClueL1' not in by_label:
    a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(-2150,-1450,45));a.set_actor_label('Visual_ClueL1')
    a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
    a.static_mesh_component.set_material(0,u.load_asset('/Game/WaterMirrorTown/Materials/MI_Interact'))
    a.set_actor_scale3d(u.Vector(1.2,1.2,.9));a.static_mesh_component.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
    a.set_editor_property('tags',[u.Name('Reality'),u.Name('NoCollision')]);a.set_folder_path('Graybox/Reality')
    t=sub.spawn_actor_from_class(u.TextRenderActor,u.Vector(-2150,-1450,190),u.Rotator(pitch=0,yaw=-90,roll=0));t.set_actor_label('Label_ClueL1');t.text_render.set_text('Ferry Record [E]');t.text_render.set_world_size(32);t.set_editor_property('tags',[u.Name('Reality'),u.Name('NoCollision')])
def step(pos,action='',id='',flag=''):
    s=u.WMTestStep();s.set_editor_property('position',u.Vector(*pos));s.set_editor_property('action',action);s.set_editor_property('node',u.Name(id));s.set_editor_property('expected_flag',u.Name(flag));return s
r=[step((2350,1700,90),'negative_exit'),step((2350,1500,90),'use','Owner'),step((2350,1000,90)),
   step((1850,-1000,90),'reject_gate'),step((1850,-150,90),'use','M1'),step((1850,-150,90),'assert',flag='bL1EnteredMemory'),
   step((1850,600,90)),step((1100,600,90),'assert',flag='bL1BridgeObserved'),step((1850,600,90)),
   step((1850,-1000,90),'reject_gate'),step((1850,-150,90),'use','M1'),step((1850,-150,90),'assert',flag='bL1ReturnedForGate'),
   step((1850,-1000,90),'use','GateL1'),step((1850,-1000,90),'check_reality_gate'),step((1850,-1000,90),'wait',flag='bL1BoatMoved'),
   step((1850,-1000,90),'use','GateL1'),step((1850,-1000,90),'check_boat'),step((1850,-150,90),'use','M1'),
   step((1850,-150,90),'assert',flag='bL1ReenteredMemory'),step((1850,-150,90),'check_boat'),
   step((1850,600,90)),step((1100,600,90)),step((0,600,90)),step((-1100,600,90),'assert',flag='bL1ReachedFarBank'),
   step((-1650,600,90)),step((-1650,-450,90),'use','M2'),step((-1650,-450,90),'assert',flag='bL1Returned'),
   step((-2350,-450,90)),step((-2350,-1800,90),'negative_exit'),step((-2150,-1250,90),'use','ClueL1'),
   step((-2150,-1250,90),'assert',flag='bL1ClueCollected'),step((-2150,-1250,90),'l1_clue_repeat'),step((-2350,-1800,90))]
for a in all_actors:
    if isinstance(a,u.WMDirector):a.set_editor_property('test_route',r);a.set_editor_property('standalone_preview',True)
assert ls.save_current_level()
print('L1_REALITY_GATE_AND_CLUE_SAVED',len(r))
