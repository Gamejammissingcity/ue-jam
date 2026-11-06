import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');report=json.loads((O/'apply-report.json').read_text('utf8'));before=json.loads((O/'protected-before.json').read_text('utf8'));actors={a.get_name():a for a in sc.get_all_level_actors()};text=next(a for a in actors.values() if a.get_actor_label()=='L3_Sign_FountainLever');board=next((a for a in actors.values() if a.get_actor_label()=='L3Signs_'+text.get_name()+'_Board'),None)
for a in [text,board]:
 if a:a.set_actor_location(u.Vector(*before[a.get_name()]['position'])+u.Vector(0,0,30),False,False)
data=json.loads((O/'import-report.json').read_text('utf8'));mats=json.loads((O/'materials.json').read_text());saved=[]
for row in data['meshes']:
 m=u.load_asset(row['path'])
 for i,slot in enumerate(row['slots']):
  path=mats['Fountain'] if row['kind']=='Fountain' else mats['SwitchSigns'] if row['kind']=='Switch' and slot['name']=='SIGN' else mats['SwitchBody'] if row['kind']=='Switch' else '/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree' if row['kind']=='Well' and '_Well.' in row['path'] else '/Game/Art/L2/MechanismSamples/M_AgedCopper' if 'Mesh188.' in row['path'] else '/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm';m.set_material(i,u.load_asset(path))
 assert ae.save_loaded_asset(m);saved.append(m.get_path_name())
assert ed.save_current_level();report['map_sha256']=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest();report['imported_mesh_default_materials_assigned']=saved;(O/'apply-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');u.log('DELIVERED_PACK_LABEL_AND_MATERIALS_READY')
