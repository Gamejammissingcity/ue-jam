"""Build modest, code-native background meshes in centimetres for the L1 art test."""
import hashlib
import json
import math
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
OUT.mkdir(parents=True,exist_ok=True)

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def river(distance,side):
    # Match the existing straight channel at the boundary; a long bend conceals the end.
    t=max(0,(distance-3050)/4800)
    if distance<7850:
        center=2200*t*t
    else:
        center=2200+8500*smooth((distance-7850)/22000)+2200*smooth((distance-28000)/12000)
    width=400+650*smooth((distance-7850)/23000)
    return side*center,width

records=[]
def write_mesh(name,vertices,faces,kind,**metadata):
    path=OUT/(name+'.obj')
    # Legacy UE OBJ import maps (x,y,z) to (x,-y,z); mirrored face winding compensates.
    with path.open('w',encoding='ascii') as stream:
        stream.write('# UE centimetres, Y mirrored for legacy OBJ importer\no '+name+'\ns off\n')
        for x,y,z in vertices:stream.write('v %.5f %.5f %.5f\n'%(x,-y,z))
        for a,b,c in faces:stream.write('f %d %d %d\n'%(a+1,c+1,b+1))
    records.append(dict(name=name,kind=kind,vertices=len(vertices),triangles=len(faces),
        source=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**metadata))

def grid_faces(nx,ny):
    faces=[]
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i;b=a+1;c=a+nx;d=c+1
            faces.extend([(a,b,d),(a,d,c)])
    return faces

for side in [-1,1]:
    distances=[2250+i*(40000-2250)/120 for i in range(121)]
    water=[]
    for distance in distances:
        center,width=river(distance,side)
        water.extend([(center-width,side*distance,-124.5),(center+width,side*distance,-124.5)])
    faces=grid_faces(2,len(distances))
    if side<0:faces=[(a,c,b) for a,b,c in faces]
    faces=faces+[(a,c,b) for a,b,c in faces]
    write_mesh('SM_Valley_River_'+str(side),water,faces,'water',side=side,start_cm=2250,end_cm=40000)
    for bank in [-1,1]:
        vertices=[]
        offsets=[0,110,300,800,1700,3500,6500,10500,16000,23000,30000]
        for distance in distances:
            center,width=river(distance,side)
            for offset in offsets:
                x=center+bank*(width+offset)
                if offset==0:z=-132
                else:
                    rise=smooth((distance-7000)/24000)
                    hills=110+140*math.sin(distance/6100+bank)+80*math.sin(distance/2300+bank*.7)
                    z=-5+rise*smooth(offset/8000)*hills
                    z+=rise*550*smooth(offset/15000)
                    z+=rise*40*math.sin(x/2200+distance/5700)*smooth(offset/900)
                vertices.append((x,side*distance,z))
        faces=grid_faces(len(offsets),len(distances))
        if side*bank<0:faces=[(a,c,b) for a,b,c in faces]
        write_mesh('SM_Valley_Bank_%d_%d'%(side,bank),vertices,faces,'bank',side=side,bank=bank)

# Two distinct skyline distances, in four offset ranges rather than a wall of repeated boulders.
for layer in [1,2]:
    for direction in range(4):
        rng=random.Random(9300+layer*100+direction)
        center=(55000 if layer==1 else 125000)+(direction%2)*9000
        halfwidth=65000 if layer==1 else 120000
        halfdepth=22000 if layer==1 else 37000
        summit=6200 if layer==1 else 19500
        nx,ny=69,11
        heights=[]
        for i in range(nx):
            t=i/(nx-1)
            rhythm=.58+.20*math.sin(t*math.pi*5+direction*.8)+.16*math.sin(t*math.pi*11+layer)+rng.uniform(-.12,.12)
            # Low saddle beyond the river bend; neighboring peaks establish the valley's depth.
            saddle=1-.64*math.exp(-((t-(.60 if direction%2==0 else .43))/.09)**2)
            heights.append(summit*max(.28,rhythm)*saddle)
        vertices=[]
        angle=direction*math.pi/2
        for j in range(ny):
            v=j/(ny-1)
            shoulder=math.sin(math.pi*v)**.9
            for i in range(nx):
                t=i/(nx-1)
                x=(t*2-1)*halfwidth
                y=center+(v*2-1)*halfdepth+2400*math.sin(t*math.pi*3+direction)
                z=-700+heights[i]*shoulder
                z+=shoulder*180*math.sin(t*36+v*13+direction)
                vertices.append((x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle),z))
        write_mesh('SM_Valley_Range_L%d_%d'%(layer,direction),vertices,grid_faces(nx,ny),'mountain',
            layer=layer,direction=direction,range_center_cm=center,nominal_summit_cm=summit)

(OUT/'mesh-manifest.json').write_text(json.dumps(dict(meshes=records,total_triangles=sum(x['triangles'] for x in records)),indent=2),encoding='utf-8')
print(json.dumps(dict(meshes=len(records),triangles=sum(x['triangles'] for x in records))))
