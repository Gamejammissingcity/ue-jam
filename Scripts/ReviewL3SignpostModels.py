import json,struct,math
import numpy as np
from pathlib import Path
O=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj/SourceArt/L3/SignpostCandidates')
def glb(path):
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+n]);start=20+n;size=struct.unpack_from('<I',data,start)[0];blob=data[start+8:start+8+size]
 def accessor(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2'}[a['componentType']];width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dt=np.dtype(dtype);offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',dt.itemsize*width)
  return np.ndarray((a['count'],width),dtype=dt,buffer=blob,offset=offset,strides=(stride,dt.itemsize)).copy()
 def matrix(node):
  if 'matrix' in node:return np.array(node['matrix']).reshape(4,4).T
  x,y,z,w=node.get('rotation',[0,0,0,1]);rot=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
  m=np.eye(4);m[:3,:3]=rot@np.diag(node.get('scale',[1,1,1]));m[:3,3]=node.get('translation',[0,0,0]);return m
 triangles=[];colors=[];mats=j.get('materials',[])
 def visit(i,parent):
  node=j['nodes'][i];world=parent@matrix(node)
  if 'mesh' in node:
   for p in j['meshes'][node['mesh']]['primitives']:
    v=accessor(p['attributes']['POSITION']);v=(np.c_[v,np.ones(len(v))]@world.T)[:,:3]
    # glTF is Y-up; use Z-up for the turntable preview.
    v=v[:,[0,2,1]];v[:,1]*=-1
    ids=accessor(p['indices']).reshape(-1,3).astype(int);t=v[ids];triangles.extend(t)
    color=mats[p.get('material',0)].get('pbrMetallicRoughness',{}).get('baseColorFactor',[.5,.3,.12,1])[:3]
    pbr=mats[p.get('material',0)].get('pbrMetallicRoughness',{})
    if 'baseColorTexture' in pbr and 'TEXCOORD_0' in p['attributes']:
     image=j['images'][j['textures'][pbr['baseColorTexture']['index']]['source']];view=j['bufferViews'][image['bufferView']];raw=blob[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]
     from PIL import Image
     import io
     texture=np.array(Image.open(io.BytesIO(raw)).convert('RGB'));uv=accessor(p['attributes']['TEXCOORD_0'])[ids].mean(1)%1
     xx=np.minimum((uv[:,0]*texture.shape[1]).astype(int),texture.shape[1]-1);yy=np.minimum((uv[:,1]*texture.shape[0]).astype(int),texture.shape[0]-1);colors.extend(np.power(texture[yy,xx]/255,2.2))
    else:colors.extend([color]*len(t))
  for c in node.get('children',[]):visit(c,world)
 for i in j['scenes'][j.get('scene',0)]['nodes']:visit(i,np.eye(4))
 return np.array(triangles),np.array(colors),j
from PIL import Image,ImageDraw,ImageFont
canvas=Image.new('RGB',(1500,1320),'#eee9df');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);stats=[]
for index,(key,title) in enumerate(zip(['ArrowSign','InfoSign','BlankSign','WoodenSignCore','MultiSignpost','TownSign'],['A  Arrow Sign','B  Rough Arrow Sign','C  Two-way Sign','D  Wooden Sign (core)','E  Multi Signpost','F  Town Sign'])):
 tri,col,j=glb(O/(key+'.glb'));pts=tri.reshape(-1,3);lo=pts.min(0);hi=pts.max(0);tri=(tri-(lo+hi)/2)/(hi-lo).max()
 eye=np.array([.5,-3,1.1]);forward=-eye/np.linalg.norm(eye);right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,forward)
 projected=np.stack([tri@right,tri@up],axis=-1);depth=tri.mean(1)@forward;normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-9);light=np.array([-.5,-.7,1]);light/=np.linalg.norm(light);shade=.65+.35*np.abs(normal@light);rgb=np.clip(np.power(np.clip(col,0,1),1/2.2)*shade[:,None],0,1)
 bounds=projected.reshape(-1,2);extent=bounds.max(0)-bounds.min(0);scale=min(390/extent[0],450/extent[1]);center=(bounds.max(0)+bounds.min(0))/2;xy=(projected-center)*[scale,-scale]+[250+(index%3)*500,340+(index//3)*660]
 for k in np.argsort(depth)[::-1]:draw.polygon([tuple(p) for p in xy[k]],fill=tuple(int(x*255) for x in rgb[k]))
 draw.text(((index%3)*500+35,32+(index//3)*660),title,font=font,fill='#282b2b');draw.text(((index%3)*500+35,602+(index//3)*660),'%d triangles | CC0'%len(tri),font=small,fill='#454b4b')
 stats.append(dict(name=key,triangles=len(tri),materials=len(j.get('materials',[])),embedded_images=len(j.get('images',[])),raw_transformed_size=(hi-lo).tolist(),units_note='GLB transforms measured; rescale against L3 sign face before import'))
canvas.save(O/'candidate-models.png');(O/'model-audit.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
