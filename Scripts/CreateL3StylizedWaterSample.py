"""A style-matched opaque ripple surface for L3's emissive art direction."""
import unreal as u,json,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype';BASE='/Game/Art/L3/WaterMirrorPrototype/Materials'
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
name='M_C_StylizedOpaque';path=BASE+'/'+name
assert not ae.does_asset_exist(path),'Already created; inspect before changing'
m=tools.duplicate_asset(name,BASE,u.load_asset(BASE+'/M_A_Surface'));assert m
m.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',False)
old=lib.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
expressions=lib.get_material_expressions(m)
tint=next(e for e in expressions if isinstance(e,u.MaterialExpressionVectorParameter) and str(e.get_editor_property('parameter_name'))=='SurfaceTint')
samples={str(e.get_editor_property('parameter_name')):e for e in expressions if isinstance(e,u.MaterialExpressionTextureSampleParameter2D)}
def node(cls,**props):
 e=lib.create_material_expression(m,getattr(u,'MaterialExpression'+cls))
 for k,v in props.items():e.set_editor_property(k,v)
 return e
def const(v):return node('Constant',r=v)
def param(n,v):return node('ScalarParameter',parameter_name=n,default_value=v)
def con(a,b,p,out=''):assert lib.connect_material_expressions(a,out,b,p),(p,out)
def mul(a,b,out=''):
 e=node('Multiply');con(a,e,'A',out);con(b,e,'B');return e
def add(a,b):
 e=node('Add');con(a,e,'A');con(b,e,'B');return e
noise=add(mul(samples['NormalBroad'],const(.65),'R'),mul(samples['NormalFine'],const(.35),'R'))
factor=add(const(1),mul(noise,param('RippleContrast',.22)))
emission=mul(add(old,mul(tint,factor)),param('ExposureScale',1))
assert lib.connect_material_property(emission,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
lib.layout_material_expressions(m);lib.recompile_material(m);assert ae.save_loaded_asset(m)
before=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
(OUT/'style-candidate.json').write_text(json.dumps(dict(material=path,shading='Opaque Unlit',two_sided=False,texture_samples=2,features=['dual scrolling ripple textures','tint variation','edge glow','level-specific exposure scale'],tradeoff='No physical transparency, refraction or scene reflection; opaque surface hides submerged frame sill without extra liner geometry.'),indent=2))
u.log('WATER_STYLE_CANDIDATE_CREATED')
