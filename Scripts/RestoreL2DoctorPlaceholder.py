import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);aa=list(sc.get_all_level_actors());cube=u.load_asset('/Engine/BasicShapes/Cube');cylinder=u.load_asset('/Engine/BasicShapes/Cylinder');gold=u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Gold')
for name,mesh,pos,scale in [('DoctorBody',cube,(-750,-850,95),(.7,.7,1.9)),('Visual_Doctor',cylinder,(-750,-850,5),(1.2,1.2,.08))]:
 a=next(a for a in aa if a.get_actor_label()==name);c=a.static_mesh_component;c.set_static_mesh(mesh);a.set_actor_location(u.Vector(*pos),False,False);a.set_actor_rotation(u.Rotator(),False);a.set_actor_scale3d(u.Vector(*scale));c.set_material(0,gold);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False);a.tags=list(a.tags)+[u.Name('L2IntentionalPlaceholder'),u.Name('DoctorAssetPending')];a.set_folder_path('L2/Art/Placeholders/Doctor')
for a in aa:
 if a.get_actor_label()=='L2Outside_Visual_Doctor_Document':sc.destroy_actor(a)
signs=[]
for a in aa:
 if isinstance(a,u.TextRenderActor) and ('Doctor' in str(a.text_render.get_editor_property('text')) or '医生' in a.get_actor_label()):
  a.set_actor_label('Sign_Doctor_PLACEHOLDER_医生占位待替换');a.text_render.set_text('Doctor [PLACEHOLDER]\nAsset pending replacement');a.text_render.set_world_size(22);a.text_render.set_text_render_color(u.Color(255,210,120,255));signs.append(a.get_name())
assert signs
assert ed.save_current_level();assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
aa=list(sc.get_all_level_actors());assert next(a for a in aa if a.get_actor_label()=='DoctorBody').static_mesh_component.static_mesh==cube
assert next(a for a in aa if a.get_actor_label()=='Visual_Doctor').static_mesh_component.static_mesh==cylinder
p=r/'SourceArt/L2/ExteriorFinal/report.json';d=json.loads(p.read_text());d.update(intentional_placeholders=['DoctorBody','Visual_Doctor'],doctor_faces_courtyard=False,doctor_placeholder_restored=True,doctor_placeholder_annotation='Doctor [PLACEHOLDER] / Asset pending replacement',doctor_placeholder_reload_verified=True);p.write_text(json.dumps(d,indent=2));u.log('L2_DOCTOR_PLACEHOLDER_RESTORED_OK')
