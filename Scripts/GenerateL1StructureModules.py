"""Author channel masonry and water at actual centimetre dimensions, not mesh stretching."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
OUT.mkdir(parents=True,exist_ok=True)
meshes={}
def masonry(name,boxes):
    vertices=[];faces=[]
    for x0,y0,z0,x1,y1,z1 in boxes:
        bevel=min(5,(x1-x0)/5,(y1-y0)/5)
        ring=[(x0+bevel,y0),(x1-bevel,y0),(x1,y0+bevel),(x1,y1-bevel),
              (x1-bevel,y1),(x0+bevel,y1),(x0,y1-bevel),(x0,y0+bevel)]
        start=len(vertices);vertices.extend((x,y,z) for z in [z0,z1] for x,y in ring)
        for i in range(8):
            j=(i+1)%8;faces.extend([(start+i,start+j,start+j+8),(start+i,start+j+8,start+i+8)])
        for i in range(1,7):faces.extend([(start,start+i+1,start+i),(start+8,start+8+i,start+8+i+1)])
    meshes[name]=(vertices,faces)
boxes=[(1090,-1460,-14,1510,-220,8)]
for j in range(12):
    y=-1460+j*103
    boxes.append((1050,y,-8,1100,y+101,62))
    east=1525 if -820<y<-390 else 1410
    boxes.append((east,y,-8,east+45,y+101,62))
# A short raised outlet feeds the river; it does not carve or alter the gameplay ground.
boxes.append((350,-390,-10,1250,-215,9))
for i in range(9):
    x=350+i*100
    boxes.extend([(x,-425,-8,x+98,-390,55),(x,-215,-8,x+98,-180,55)])
masonry('SM_Repair_ChannelStone',boxes)
masonry('SM_Repair_InnPlinth',[(1150,1150,-16,2300,1850,8)])
vertices=[];faces=[]
def quad(points):
    s=len(vertices);vertices.extend(points);faces.extend([(s,s+1,s+2),(s,s+2,s+3)])
for j in range(12):
    y=-1450+j*100;east=1525 if -820<y<-390 else 1410
    quad([(1100,y,30),(east,y,30),(east,y+100,30),(1100,y+100,30)])
quad([(350,-390,30),(1250,-390,30),(1250,-215,30),(350,-215,30)])
quad([(350,-390,-124),(350,-390,30),(350,-215,30),(350,-215,-124)])
meshes['SM_Repair_ChannelWater']=(vertices,faces)
for name,(vertices,faces) in meshes.items():
    with (OUT/(name+'.obj')).open('w',encoding='ascii') as stream:
        stream.write('# UE centimetres; Y reversed for legacy OBJ import\no '+name+'\ns off\n')
        for x,y,z in vertices:stream.write('v %.5f %.5f %.5f\n'%(x,-y,z))
        for a,b,c in faces:stream.write('f %d %d %d\n'%(a+1,c+1,b+1))
(OUT/'module-manifest.json').write_text(json.dumps([dict(name=n,vertices=len(v),triangles=len(f)) for n,(v,f) in meshes.items()],indent=2),encoding='utf-8')
print('Structure modules: '+str(len(meshes)))
