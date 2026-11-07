import unreal as u,json,zipfile
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();src=r/'Artifacts/MapLayers'
names={'bg.png':'BG','T_UI_Map.png':'Base','paper.png':'Paper','T_UI_Map_ToolButton.png':'ToolButton','route red.png':'RouteA','route blue.png':'RouteB','route green.png':'RouteC','pin red.png':'PinA','pin blue.png':'PinB','pin green.png':'PinC'}
src.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(r/"ui map_layers.zip") as archive:
 for file in names:(src/file).write_bytes(archive.read(file))
for file,name in names.items():
 t=u.AssetImportTask();t.filename=str(src/file);t.destination_path='/Game/UI/Textures/Map';t.destination_name='T_UI_Map_Update'+name;t.automated=True;t.replace_existing=True;t.save=True
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);tex=u.load_asset(t.destination_path+'/'+t.destination_name);assert tex
 tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON);tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS);tex.set_editor_property('srgb',True);assert u.EditorAssetLibrary.save_loaded_asset(tex)
(src/'import.json').write_text(json.dumps(names,indent=2))
u.SystemLibrary.quit_editor()
