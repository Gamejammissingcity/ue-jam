"""Normalize delivered transforms without changing bones or animation poses. Run with Blender."""
import bpy,json,zipfile
from pathlib import Path
from mathutils import Matrix
r=Path('D:/gamejam');out=r/'Artifacts/PlayerDelivery';out.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(r/'zhujue.zip') as z:
 f=next(n for n in z.namelist() if n.lower().endswith('.fbx'));(out/'Player.fbx').write_bytes(z.read(f));(out/'d.png').write_bytes(z.read('zhujue/d.png'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(out/'Player.fbx'))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for o in bpy.context.scene.objects:
 if o.type=='MESH':
  o.animation_data_clear();relative=arm.matrix_world.inverted()@o.matrix_world;o.data.transform(relative);o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4)
names={'ATTACK':'Attack','JUMP':'Jump','RUN':'Run','slide-end':'SlideEnd','slide-MID.001':'SlideLoop','slide-START':'SlideStart','WALK':'Walk'}
for a in bpy.data.actions:a.name=names[a.name.split('|')[-1]]
# The delivery contains no idle clip. Hold the neutral first frame of Walk explicitly.
idle=bpy.data.actions['Walk'].copy();idle.name='IdlePose'
for c in idle.fcurves:
 value=c.evaluate(1)
 while len(c.keyframe_points):c.keyframe_points.remove(c.keyframe_points[0],fast=True)
 c.keyframe_points.insert(1,value);c.keyframe_points.insert(31,value)
arm.animation_data.action=idle;arm.animation_data.action_slot=idle.slots[0];bpy.context.scene.frame_set(1)
opts=dict(use_selection=False,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0.0,path_mode='STRIP',axis_forward='-Y',axis_up='Z')
bpy.ops.export_scene.fbx(filepath=str(out/'PlayerNormalized.fbx'),bake_anim=False,**opts)
for action in list(bpy.data.actions):
 arm.animation_data.action=action;arm.animation_data.action_slot=action.slots[0]
 bpy.context.scene.frame_start=int(action.frame_range[0]);bpy.context.scene.frame_end=int(action.frame_range[1]);bpy.context.scene.frame_set(bpy.context.scene.frame_start)
 bpy.ops.export_scene.fbx(filepath=str(out/('AN_Player_'+action.name+'.fbx')),bake_anim=True,**opts)
(out/'prepared.json').write_text(json.dumps({'actions':[a.name for a in bpy.data.actions],'idle':'Held first frame of delivered Walk, not a newly authored idle animation'},indent=2))
