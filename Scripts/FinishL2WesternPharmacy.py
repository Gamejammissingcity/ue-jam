import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());out=r/'SourceArt/L2/WesternPharmacy';sc=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);aa=list(sc.get_all_level_actors())
def get(n):return next(a for a in aa if a.get_actor_label()==n)
def center(a,z):
 p,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(0,0,z-p.z),False,False)
for i in range(6):center(get('L2Interior_BackStock'+str(i)),236.4)
center(get('L2Western_NorthReferenceBooks'),188);center(get('L2Western_NorthTincture'),196)
a=get('L2Interior_DispensarySide');p,_=a.get_actor_bounds(False);a.set_actor_rotation(u.Rotator(pitch=0,yaw=270,roll=0),False);q,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+p-q,False,False)
assert ed.save_current_level();d=json.loads((out/'report.json').read_text());d['placement_finish']='Back stock rests on actual upper shelf (221.4cm), north books and potion on 174cm shelf, side cabinet faces room';(out/'report.json').write_text(json.dumps(d,indent=2));u.log('L2_WESTERN_FINISH_OK')
