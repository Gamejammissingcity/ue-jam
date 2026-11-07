import math,random
from pathlib import Path
out=Path('SourceArt/L2/ExteriorFinal');out.mkdir(parents=True,exist_ok=True)
def write(name,v,faces,normalize=True):
 if normalize:
  lo=[min(p[i] for p in v) for i in range(3)];hi=[max(p[i] for p in v) for i in range(3)];v=[tuple((p[i]-(lo[i]+hi[i])/2)*100/max(hi[i]-lo[i],.001) for i in range(3)) for p in v]
 lines=['mtllib Exterior.mtl','o '+name]+['v %.6f %.6f %.6f'%p for p in v]+['vt .5 .5'];last=None
 for ids,mat in faces:
  if mat!=last:lines.append('usemtl '+mat);last=mat
  lines.append('f '+' '.join(str(i+1)+'/1' for i in ids))
 (out/(name+'.obj')).write_text('\n'.join(lines))
def lathe(v,f,rings,mat,n=12,cx=0,cy=0):
 start=len(v)
 for z,rx,ry in rings:
  for i in range(n):a=(i+.5)*2*math.pi/n;v.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
 for j in range(len(rings)-1):
  for i in range(n):f.append(((start+j*n+i,start+j*n+(i+1)%n,start+(j+1)*n+(i+1)%n,start+(j+1)*n+i),mat))
 f.extend([(tuple(start+i for i in reversed(range(n))),mat),(tuple(start+(len(rings)-1)*n+i for i in range(n)),mat)])
def ellipsoid(v,f,center,radius,mat,n=16,k=8):
 start=len(v)
 for j in range(k+1):
  b=-math.pi/2+math.pi*j/k
  for i in range(n):a=i*2*math.pi/n;v.append((center[0]+radius[0]*math.cos(b)*math.cos(a),center[1]+radius[1]*math.cos(b)*math.sin(a),center[2]+radius[2]*math.sin(b)))
 for j in range(k):
  for i in range(n):f.append(((start+j*n+i,start+j*n+(i+1)%n,start+(j+1)*n+(i+1)%n,start+(j+1)*n+i),mat))
# Uneven patch edge: a dedicated soil mesh, replacing flattened primitive spheres.
v=[];f=[];rng=random.Random(815)
for z,s in [(-50,.65),(-20,.95),(25,1),(50,.65)]:
 for i in range(24):a=i*2*math.pi/24;rad=1+.08*math.sin(5*a)+.05*math.cos(7*a);v.append((50*s*rad*math.cos(a),50*s*rad*math.sin(a),z+3*math.sin(a*3)))
for j in range(3):
 for i in range(24):f.append(((j*24+i,j*24+(i+1)%24,(j+1)*24+(i+1)%24,(j+1)*24+i),'Surface'))
f.extend([(tuple(reversed(range(24))),'Surface'),(tuple(range(72,96)),'Surface')]);write('SM_L2OrganicSoilPatch',v,f)
# Shaped masonry bollard, normalized to the existing PCG cube bounds.
v=[];f=[];lathe(v,f,[(-50,45,45),(-43,50,50),(-37,36,36),(29,32,32),(33,46,46),(42,46,46),(50,25,25)],'Surface',8);write('SM_L2StoneBollard',v,f)
# Multi-lobed cloud silhouette, a single authored decorative mesh.
v=[];f=[]
for c,rad in [((-25,0,-3),(25,32,28)),((7,0,10),(35,35,40)),((33,0,-4),(23,28,26)),((-5,18,-10),(30,28,20))]:ellipsoid(v,f,c,rad,'Surface')
write('SM_L2CloudCluster',v,f)
# A medieval plague-doctor silhouette with coat, boots, mask and broad-brimmed hat.
v=[];f=[]
lathe(v,f,[(10,31,22),(15,32,23),(30,29,21),(85,22,17),(115,27,18),(128,21,15)],'Coat',16)
for x in [-16,16]:
 lathe(v,f,[(0,11,19),(9,12,19),(15,9,13)],'Leather',8,cx=x,cy=-4)
 ellipsoid(v,f,(x*1.65,0,104),(11,12,26),'Coat',12,6);ellipsoid(v,f,(x*1.85,-3,82),(8,10,10),'Leather',12,6)
lathe(v,f,[(123,12,12),(139,13,13)],'Leather')
ellipsoid(v,f,(0,0,151),(15,13,19),'Ivory',16,8)
# The long beak points forward (-Y).
s=len(v);v.extend([(-9,-10,154),(9,-10,154),(7,-12,143),(-7,-12,143),(0,-40,147)]);f.extend([((s,s+1,s+4),'Ivory'),((s+1,s+2,s+4),'Ivory'),((s+2,s+3,s+4),'Ivory'),((s+3,s,s+4),'Ivory')])
for x in [-8,8]:ellipsoid(v,f,(x,-12,158),(5,3,5),'Leather',12,6)
lathe(v,f,[(166,34,28),(170,34,28),(172,19,17),(187,17,15),(190,15,13)],'Leather',16)
lathe(v,f,[(173,19.3,17.3),(177,18.8,16.8)],'Brass',16)
for z in [52,72,92,111]:ellipsoid(v,f,(0,-19,z),(2,2,2),'Brass',8,4)
# Belt and medicine bag.
lathe(v,f,[(82,23,18),(88,23,18)],'Leather',16);ellipsoid(v,f,(26,-6,63),(11,11,16),'Leather',12,6)
write('SM_L2PlagueDoctor',v,f,False)
(out/'Exterior.mtl').write_text('\n'.join('newmtl '+m+'\nKd .5 .5 .5' for m in ['Surface','Coat','Leather','Ivory','Brass']))
