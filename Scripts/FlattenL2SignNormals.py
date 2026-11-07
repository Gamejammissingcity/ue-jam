from pathlib import Path
p=Path('SourceArt/L2/MechanismSigns/L2PaintedSign.obj');v=[];uv=[];fs=[]
for l in p.read_text().splitlines():
 a=l.split()
 if not a:continue
 if a[0]=='v':v.append(tuple(map(float,a[1:])))
 elif a[0]=='vt':uv.append(tuple(map(float,a[1:])))
 elif a[0]=='f':fs.append([int(x.split('/')[0])-1 for x in a[1:]])
lines=['o L2PaintedSign','s off'];verts=[];tex=[];norm=[]
for f in fs:
 pts=[v[i] for i in f];a=[pts[1][j]-pts[0][j] for j in range(3)];b=[pts[2][j]-pts[0][j] for j in range(3)];n=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]);length=sum(x*x for x in n)**.5;n=tuple(x/length for x in n)
 verts.extend(pts);tex.extend([uv[i] for i in f]);norm.extend([n]*3)
lines+=['v %f %f %f'%x for x in verts];lines+=['vt %f %f'%x for x in tex];lines+=['vn %f %f %f'%x for x in norm]
for i in range(0,len(verts),3):lines.append('f '+' '.join('%d/%d/%d'%(j,j,j) for j in range(i+1,i+4)))
p.write_text('\n'.join(lines))
