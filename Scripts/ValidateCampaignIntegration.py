"""Read-only authored assets, trigger ownership and shared Blueprint audit."""
from pathlib import Path
import runpy
import unreal
root=Path(__file__).resolve().parent
for script in ('ValidateUnifiedProject.py','ValidateL1Exit.py','ValidateL2Completion.py','ValidateL3Interfaces.py'):
 runpy.run_path(str(root/script),run_name='__main__')
def native(name):return type(unreal.get_default_object(unreal.load_class(None,'/Script/WaterMirrorTown.'+name)))
node_type=native('WMNode');quest_type=native('WMDirector');cloud_type=native('WML2CloudDirector');block_types=(native('WML2CloudPiece'),native('WML3Block'))
for chapter,level in enumerate(('L1/L1_BrokenBridge','L2/L2_Apothecary','L3/L3_MemoryMaze'),1):
 assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/'+level)
 actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
 quests=[a for a in actors if isinstance(a,quest_type)]
 assert len(quests)==1 and quests[0].get_editor_property('chapter')==chapter
 assert len([a for a in actors if isinstance(a,cloud_type)])==(0 if chapter==1 else 1)
 for actor in actors:
  if isinstance(actor,node_type):
   extent=actor.get_editor_property('extent');assert min(extent.x,extent.y,extent.z)>0,actor.get_name()
  if isinstance(actor,block_types):
   tags={str(t) for t in actor.tags};world=actor.get_editor_property('world_filter')
   assert 'Reality' not in tags or world in (-1,0),actor.get_name()
   assert 'Memory' not in tags or world in (-1,1),actor.get_name()
   assert actor.get_editor_property('mesh').get_editor_property('static_mesh'),actor.get_name()
 unreal.log('INTEGRATION_AUTHORED_LEVEL_OK chapter='+str(chapter)+' actors='+str(len(actors)))
unreal.log('CAMPAIGN_INTEGRATION_ASSETS_OK')