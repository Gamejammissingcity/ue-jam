import math
from pathlib import Path
out=Path('SourceArt/L2/InteriorFinal');out.mkdir(parents=True,exist_ok=True)
def write(name,v,f):
 (out/(name+'.obj')).write_text('\n'.join(['o '+name]+['v %.6f %.6f %.6f'%p for p in v]+['f '+' '.join(str(i+1) for i in p) for p in f]))
# OBJ importer uses X,-Y,Z. Elliptical ring has an octagonal bevel section.
v=[];f=[]
for i in range(64):
 a=i*2*math.pi/64
 for j in range(8):
  b=j*2*math.pi/8;v.append(((48+4*math.cos(b))*math.cos(a),4*math.sin(b),(74+4*math.cos(b))*math.sin(a)+80))
for i in range(64):
 for j in range(8):f.append((i*8+j,((i+1)%64)*8+j,((i+1)%64)*8+(j+1)%8,i*8+(j+1)%8))
write('SM_L2OvalMirrorFrame',v,f)
v=[(0,0,80)]+[(44*math.cos(i*2*math.pi/64),0,70*math.sin(i*2*math.pi/64)+80) for i in range(64)];f=[(0,i+1,(i+1)%64+1) for i in range(64)];write('SM_L2OvalMirrorGlass',v,f)
# Tapered octagonal timber post with foot, collar and a shaped cap, normalized to 100cm.
rings=[(0,7), (5,7),(7,4.5),(76,4.5),(80,6),(85,6),(88,8),(93,8),(100,3)]
v=[];f=[]
for z,rad in rings:
 for i in range(8):a=(i+.5)*math.pi/4;v.append((rad*math.cos(a),rad*math.sin(a),z))
for j in range(len(rings)-1):
 for i in range(8):f.append((j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i))
f.extend([tuple(reversed(range(8))),tuple(range((len(rings)-1)*8,len(rings)*8))]);write('SM_L2CappedTimberPost',v,f)
