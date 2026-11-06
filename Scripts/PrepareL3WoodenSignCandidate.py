import json,struct,copy,hashlib
from pathlib import Path
O=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj/SourceArt/L3/SignpostCandidates')
blob=(O/'WoodenSign.glb').read_bytes();size=struct.unpack_from('<I',blob,12)[0];doc=json.loads(blob[20:20+size]);bstart=20+size;binlen=struct.unpack_from('<I',blob,bstart)[0];binary=blob[bstart+8:bstart+8+binlen]
kept=[i for i,m in enumerate(doc['materials']) if m.get('name') in ['Dark Wood','Light Wood']];mapping={v:i for i,v in enumerate(kept)}
doc['materials']=[doc['materials'][i] for i in kept]
for mesh in doc['meshes']:
 mesh['primitives']=[p for p in mesh['primitives'] if p.get('material',0) in kept]
 assert mesh['primitives']
 for p in mesh['primitives']:p['material']=mapping[p['material']]
raw=json.dumps(doc,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4);binary+=b'\0'*((-len(binary))%4)
out=struct.pack('<III',0x46546c67,2,12+8+len(raw)+8+len(binary))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(binary),0x004e4942)+binary
(O/'WoodenSignCore.glb').write_bytes(out)
(O/'derived-candidate.json').write_text(json.dumps(dict(file='WoodenSignCore.glb',source='WoodenSign.glb',author='iPoly3D',license='CC0 1.0',changes='Retain original Dark Wood and Light Wood primitives; remove decorative Herbs and Rocks only',triangles=92,materials=2,source_triangles=298,sha256=hashlib.sha256(out).hexdigest()),indent=2))
print('WOODEN_SIGN_CORE_READY 92 triangles, 2 materials')
