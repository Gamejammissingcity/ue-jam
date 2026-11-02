import struct,zlib,json,hashlib,math
from pathlib import Path

r=Path('SourceArt/L1/TGJ_L1_20261101/Supplement');src=r/'Original'
def parse(data):
 version=struct.unpack_from('<I',data,23)[0];wide=version>=7500;head=25 if wide else 13
 def node(pos):
  end,nprops,plen,nlen=struct.unpack_from('<QQQB' if wide else '<IIIB',data,pos);pos+=head
  if not end:return None,pos
  name=data[pos:pos+nlen].decode();pos+=nlen;props=[]
  for _ in range(nprops):
   t=chr(data[pos]);pos+=1
   if t in 'SR':
    length=struct.unpack_from('<I',data,pos)[0];pos+=4;v=data[pos:pos+length];pos+=length
    if t=='S':v=v.decode('utf-8',errors='replace')
    else:v='<raw bytes>'
   elif t in 'YCLFDI':
    fmt={'Y':'h','C':'?','L':'q','F':'f','D':'d','I':'i'}[t];v=struct.unpack_from('<'+fmt,data,pos)[0];pos+=struct.calcsize(fmt)
   elif t in 'fdlibc':
    count,enc,length=struct.unpack_from('<III',data,pos);pos+=12;raw=data[pos:pos+length];pos+=length
    if enc:raw=zlib.decompress(raw)
    fmt={'f':'f','d':'d','l':'q','i':'i','b':'b','c':'b'}[t];v=list(struct.unpack('<'+str(count)+fmt,raw))
   else:raise ValueError(t)
   props.append(v)
  children=[]
  while pos<end-head:
   child,pos=node(pos)
   if child:children.append(child)
   else:break
  return dict(name=name,props=props,children=children),end
 nodes=[];pos=27
 while pos<len(data):
  n,pos=node(pos)
  if not n:break
  nodes.append(n)
 return version,nodes
reports=[]
for f in sorted(src.glob('*.fbx')):
 ver,ns=parse(f.read_bytes());objs=next(n for n in ns if n['name']=='Objects')['children'];relations=[n['props'] for n in next(n for n in ns if n['name']=='Connections')['children']];lookup={n['props'][0]:n for n in objs if n['props']}
 settings=next(n for n in ns if n['name']=='GlobalSettings');props=next(n for n in settings['children'] if n['name']=='Properties70')['children'];units={n['props'][0]:n['props'][4:] for n in props}
 geometries=[];models=[]
 for obj in objs:
  if obj['name']=='Geometry':
   vertices=next((n['props'][0] for n in obj['children'] if n['name']=='Vertices'),[]);indices=next((n['props'][0] for n in obj['children'] if n['name']=='PolygonVertexIndex'),[])
   geometries.append(dict(name=obj['props'][1],vertices=len(vertices)//3,polygons=sum(i<0 for i in indices),bounds=[[min(vertices[k::3]) for k in range(3)],[max(vertices[k::3]) for k in range(3)]],layers=[n['name'] for n in obj['children'] if n['name'].startswith('LayerElement')]))
  if obj['name']!='Model':continue
  mid=obj['props'][0];mats=[]
  for rel in relations:
   if len(rel)<3 or rel[2]!=mid:continue
   mat=lookup.get(rel[1],{})
   if mat.get('name')!='Material':continue
   textures=[]
   for tr in relations:
    if len(tr)<3 or tr[2]!=rel[1]:continue
    tex=lookup.get(tr[1],{})
    if tex.get('name')=='Texture':textures.append(dict(channel=tr[3] if len(tr)>3 else '',files=[c['props'] for c in tex['children'] if c['name'] in ('FileName','RelativeFilename')]))
   mats.append(dict(name=mat['props'][1],textures=textures))
  transforms=next((n['children'] for n in obj['children'] if n['name']=='Properties70'),[])
  models.append(dict(name=obj['props'][1],type=obj['props'][2],transform={n['props'][0]:n['props'][4:] for n in transforms if n['props'][0] in ['Lcl Translation','Lcl Rotation','Lcl Scaling']},materials=mats))
 reports.append(dict(file=f.name,version=ver,settings=units,geometries=geometries,models=models))
textures=[]
for f in sorted((src/'colour').glob('*.png')):
 data=f.read_bytes();w,h,depth,color=struct.unpack_from('>IIBB',data,16);textures.append(dict(file=f.name,width=w,height=h,bit_depth=depth,png_color_type=color))
(r/'inspection.json').write_text(json.dumps(dict(fbx=reports,textures=textures),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(reports,ensure_ascii=False,indent=2))

