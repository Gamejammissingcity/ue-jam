import bpy,json
from mathutils import Matrix
from pathlib import Path
r=Path('D:/gamejam/Artifacts/FinalIntegration');dest=r/'NPC/Normalized';dest.mkdir(exist_ok=True)
for f in (r/'NPC/npc').glob('*.fbx'):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f));arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 # Remove only object animation tracks on mesh pieces; they are not the delivered character actions.
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   o.animation_data_clear();relative=arm.matrix_world.inverted()@o.matrix_world;o.data.transform(relative);o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4)
 for a in list(bpy.data.actions):
  if not any(w in a.name.lower() for w in ['idle','talk','congratulate']):bpy.data.actions.remove(a)
 arm.animation_data.action=next(a for a in bpy.data.actions if 'idle' in a.name.lower())
 bpy.context.scene.frame_set(1)
 bpy.ops.export_scene.fbx(filepath=str(dest/f.name),use_selection=False,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0.0,path_mode='STRIP',axis_forward='-Y',axis_up='Z')
