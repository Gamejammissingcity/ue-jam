import struct,zlib,json,hashlib,shutil
from pathlib import Path
S=Path(r'C:/Users/tiany/Downloads/L2L3/L2L3');R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/DeliveredPack20261106';(O/'Originals').mkdir(parents=True,exist_ok=True)
def parse(path):
 data=path.read_bytes();assert data[:18]==b'Kaydara FBX Binary';version=struct.unpack_from('<I',data,23)[0];wide=version>=7500;fmt='<QQQ' if wide else '<III';size=25 if wide else 13
 def prop(pos):
  typ=chr(data[pos]);pos+=1;formats={'Y':'h','C':'?','I':'i','F':'f','D':'d','L':'q'}
  if typ in formats:
   f='<'+formats[typ];return struct.unpack_from(f,data,pos)[0],pos+struct.calcsize(f)
  if typ in ['S','R']:
   n=struct.unpack_from('<I',data,pos)[0];pos+=4;b=data[pos:pos+n];return b.decode('utf8',errors='replace') if typ=='S' else '<raw>',pos+n
  if typ in 'fdilbc':
   n,enc,length=struct.unpack_from('<III',data,pos);pos+=12;return dict(array=typ,count=n,encoding=enc),pos+length
  raise ValueError(typ)
 def node(pos):
  end,n,plen=struct.unpack_from(fmt,data,pos);namelen=data[pos+size-1]
  if end==0:return None,pos+size
  name=data[pos+size:pos+size+namelen].decode('utf8',errors='replace');p=pos+size+namelen;props=[]
  for i in range(n):v,p=prop(p);props.append(v)
  children=[]
  while p+size<=end:
   child,new=node(p)
   if not child:break
   children.append(child);p=new
  return dict(name=name,props=props,children=children),end
 nodes=[];p=27
 while p+size<len(data):
  n,p=node(p)
  if n is None:break
  nodes.append(n)
 roots={n['name']:n for n in nodes};objects=roots.get('Objects',{}).get('children',[]);selected=[]
 for obj in objects:
  if obj['name'] not in ['Model','Geometry','Material','Texture','Video']:continue
  info=dict(type=obj['name'],props=obj['props'],fields=[])
  for c in obj['children']:
   if c['name'] in ['FileName','Filename','RelativeFilename','RelativeFileName','Vertices','PolygonVertexIndex','Content','UVSet']:info['fields'].append(dict(name=c['name'],props=c['props']))
   if c['name']=='Properties70':info['properties']=[n['props'] for n in c['children'] if n['props'] and n['props'][0] in ['Lcl Translation','Lcl Rotation','Lcl Scaling','DiffuseColor','DiffuseFactor','EmissiveColor','EmissiveFactor','TransparencyFactor']]
  selected.append(info)
 return dict(version=version,objects=selected,connections=[n['props'] for n in roots.get('Connections',{}).get('children',[])],global_settings=roots.get('GlobalSettings',{}))
files=[];fbx={}
for p in S.iterdir():
 if not p.is_file():continue
 dest=O/'Originals'/p.name;assert not dest.exists() or dest.read_bytes()==p.read_bytes();shutil.copy2(p,dest);files.append(dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 if p.suffix.lower()=='.fbx':fbx[p.name]=parse(p)
(O/'source.json').write_text(json.dumps(dict(source_folder=str(S),files=files),ensure_ascii=False,indent=2),encoding='utf8');(O/'fbx-metadata.json').write_text(json.dumps(fbx,ensure_ascii=False,indent=2),encoding='utf8')
for name,info in fbx.items():print(name,json.dumps([dict(type=o['type'],name=o['props'][1:3],fields=o['fields']) for o in info['objects']],ensure_ascii=False))
