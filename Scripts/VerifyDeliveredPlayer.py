"""Check UE skeleton binding, material and motion samples of the imported protagonist."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_dir()).resolve()/'Artifacts/PlayerDelivery';report={}
mesh=u.load_asset('/Game/Art/Player/SK_Player');assert isinstance(mesh,u.SkeletalMesh)
assert all(s.material_interface and s.material_interface.get_name()=='M_Player' for s in mesh.materials)
for name in ['IdlePose','Walk','Run','Jump','Attack','SlideStart','SlideLoop','SlideEnd']:
 clip=u.load_asset('/Game/Art/Player/AN_Player_'+name);assert isinstance(clip,u.AnimSequence);assert clip.get_editor_property('skeleton')==mesh.skeleton
 changed=[]
 for bone in u.AnimationLibrary.get_animation_track_names(clip):
  poses=[u.AnimationLibrary.get_bone_pose_for_time(clip,bone,clip.get_play_length()*f,False) for f in [0,.25,.5,.75]]
  values=[[p.translation.x,p.translation.y,p.translation.z,p.rotation.x,p.rotation.y,p.rotation.z,p.rotation.w] for p in poses]
  if any(max(abs(a-b) for a,b in zip(values[0],v))>.001 for v in values[1:]):changed.append(str(bone))
 assert changed or name=='IdlePose',(name,'No moving bones')
 report[name]={'seconds':clip.get_play_length(),'moving_bones':changed}
(out/'ue-motion-verified.json').write_text(json.dumps({'passed':True,'clips':report},ensure_ascii=False,indent=2),encoding='utf-8')
u.SystemLibrary.quit_editor()
