"""Rigidly align the supplied tilted plank and batch uniform copies into three bridge decks."""
import json
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
lines=(OUT/'plank-native.obj').read_text(encoding='utf-8-sig').splitlines()
vertices=[];normals=[];uvs=[];faces=[]
for line in lines:
    p=line.split()
    if not p:continue
    if p[0] in ['v','vn']:
        v=list(map(float,p[1:4]));v=[v[0],v[2],v[1]] # UE OBJ exporter emits X,Z,Y.
        (vertices if p[0]=='v' else normals).append(v)
    elif p[0]=='vt':uvs.append(tuple(map(float,p[1:3])))
    elif p[0]=='f':
        face=[]
        for token in p[1:]:
            values=[int(x) if x else 0 for x in token.split('/')]
            face.append(tuple((values+[0,0])[:3]))
        faces.append(face)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def normalize(v):
    length=math.sqrt(dot(v,v));return [x/length for x in v]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
mean=[sum(v[j] for v in vertices)/len(vertices) for j in range(3)]
centered=[[v[j]-mean[j] for j in range(3)] for v in vertices]
cov=[[sum(v[i]*v[j] for v in centered)/len(centered) for j in range(3)] for i in range(3)]
def principal(matrix,seed):
    vector=normalize(seed)
    for _ in range(100):vector=normalize([dot(row,vector) for row in matrix])
    return vector,dot(vector,[dot(row,vector) for row in matrix])
long,eigen=principal(cov,[.1,1,.1])
if long[1]<0:long=[-v for v in long]
remainder=[[cov[i][j]-eigen*long[i]*long[j] for j in range(3)] for i in range(3)]
width,_=principal(remainder,[1,.1,.1]);width=normalize([width[j]-dot(width,long)*long[j] for j in range(3)])
if width[0]<0:width=[-v for v in width]
up=normalize(cross(width,long));basis=[width,long,up]
aligned=[[dot(v,axis) for axis in basis] for v in centered]
lo=[min(v[i] for v in aligned) for i in range(3)];hi=[max(v[i] for v in aligned) for i in range(3)]
offset=[(a+b)/2 for a,b in zip(lo,hi)]
aligned=[[v[j]-offset[j] for j in range(3)] for v in aligned]
aligned_normals=[[dot(v,axis) for axis in basis] for v in normals]
if not aligned_normals:
    normal_faces=[]
    for face in faces:
        a,b,c=[aligned[point[0]-1] for point in face[:3]]
        n=cross([b[j]-a[j] for j in range(3)],[c[j]-a[j] for j in range(3)])
        n=normalize(n) if dot(n,n)>1e-12 else [0,0,1]
        aligned_normals.append(n)
        normal_faces.append([(point[0],point[1],len(aligned_normals)) for point in face])
    faces=normal_faces
size=[b-a for a,b in zip(lo,hi)]
k=179/size[1];board_width=size[0]*k;thickness=size[2]*k
records=[]
(OUT/'repair-decks.mtl').write_text('newmtl Plank\nKd 0.5 0.3 0.15\nnewmtl Underlay\nKd 0.3 0.2 0.09\n',encoding='ascii')
for name,start,end in [('East',400,1300),('West',-1300,-400),('Memory',-400,400)]:
    count=math.ceil((end-start)/max(board_width-.8,1));verts=[];vts=[];vns=[];polys=[]
    for i in range(count):
        for side in range(2):
            vx,vt,vn=len(verts),len(vts),len(vns)
            x=start+(i+.5)*(end-start)/count;y=510+side*180;z=6-thickness/2
            verts.extend((v[0]*k+x,v[1]*k+y,v[2]*k+z) for v in aligned)
            vts.extend(uvs);vns.extend(aligned_normals)
            for face in faces:
                polys.append(('Plank',[(a+vx,b+vt,c+vn) for a,b,c in face]))
    # An intentionally dimensioned thin timber subdeck prevents grass showing between planks.
    vx,vt,vn=len(verts),len(vts),len(vns)
    verts.extend([(start,420,-2),(end,420,-2),(end,780,-2),(start,780,-2),
                  (start,420,1),(end,420,1),(end,780,1),(start,780,1)])
    vts.extend([(0,0),(1,0),(1,1),(0,1)]);vns.append((0,0,1))
    for a,b,c in [(4,5,6),(4,6,7),(0,2,1),(0,3,2),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]:
        polys.append(('Underlay',[(vx+t+1,vt+t%4+1,vn+1) for t in [a,b,c]]))
    meshname='SM_Repair_Deck_'+name
    with (OUT/(meshname+'.obj')).open('w',encoding='ascii') as stream:
        stream.write('mtllib repair-decks.mtl\no '+meshname+'\ns off\n')
        for x,y,z in verts:stream.write('v %.6f %.6f %.6f\n'%(x,-y,z))
        for u,v in vts:stream.write('vt %.6f %.6f\n'%(u,v))
        for x,y,z in vns:stream.write('vn %.6f %.6f %.6f\n'%(x,-y,z))
        material=None
        for mat,face in polys:
            if mat!=material:stream.write('usemtl '+mat+'\n');material=mat
            stream.write('f '+' '.join('%d/%d/%d'%indices for indices in face)+'\n')
    records.append(dict(name=meshname,rows=count,planks=count*2,start_cm=start,end_cm=end,deck_bottom_cm=-2,board_bottom_cm=6-thickness,board_top_cm=6))
errors=[]
for a,b in [(0,1),(2,17),(8,28),(16,41)]:
    before=math.dist(vertices[a],vertices[b]);after=math.dist(aligned[a],aligned[b]);errors.append(abs(before-after))
report=dict(principal_axes=basis,native_aligned_size_cm=size,uniform_instance_scale=k,rigid_transform_determinant=dot(width,cross(long,up)),max_distance_error_cm=max(errors),decks=records,uv_preserved=True)
(OUT/'bridge-alignment.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
