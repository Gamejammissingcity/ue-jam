"""Generate a continuous, smooth-normal OBJ terrain patch without external assets."""
import hashlib
import json
import math
from pathlib import Path
from L1WaterwheelTerrainProfile import BOUNDS, ORIGIN, height, slope

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/WaterwheelTerrain'
OUT.mkdir(parents=True,exist_ok=True)
nx,ny=125,114
vertices=[];normals=[];uvs=[];triangles=[];max_slope=0
for j in range(ny):
    y=BOUNDS[1]+j*(BOUNDS[3]-BOUNDS[1])/(ny-1)
    for i in range(nx):
        x=BOUNDS[0]+i*(BOUNDS[2]-BOUNDS[0])/(nx-1)
        dx,dy=slope(x,y);length=math.sqrt(1+dx*dx+dy*dy)
        # Verified legacy UE OBJ conversion: imported XYZ = (OBJ.x,-OBJ.y,OBJ.z).
        vertices.append((x-ORIGIN[0],-(y-ORIGIN[1]),height(x,y)))
        normals.append((-dx/length,dy/length,1/length));uvs.append((i/(nx-1),j/(ny-1)))
        max_slope=max(max_slope,math.degrees(math.atan(math.hypot(dx,dy))))
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i+1;b=a+1;c=a+nx;d=c+1
        triangles.extend([(a,d,b),(a,c,d)])
obj=OUT/'SM_L1_WaterwheelTerrain.obj'
with obj.open('w',encoding='ascii') as stream:
    stream.write('# Centimetres; Z-up; Y reversed for legacy UE OBJ import\no WaterwheelTerrain\ns 1\n')
    for v in vertices:stream.write('v %.6f %.6f %.6f\n'%v)
    for uv in uvs:stream.write('vt %.6f %.6f\n'%uv)
    for n in normals:stream.write('vn %.6f %.6f %.6f\n'%n)
    for face in triangles:stream.write('f '+' '.join(f'{i}/{i}/{i}' for i in face)+'\n')
report=dict(vertices=len(vertices),triangles=len(triangles),max_height_cm=max(v[2] for v in vertices),max_slope_degrees=max_slope,world_origin_cm=ORIGIN,bounds_cm=BOUNDS,sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),generated_geometry=True,ai_generated_images=False)
(OUT/'mesh-source.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
