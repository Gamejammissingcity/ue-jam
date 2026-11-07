from pathlib import Path
r=Path('C:/Users/tiany/ue-gj');v=[];uv=[];polys=[]
for line in (r/'SourceArt/L2/UserPack/StairRepair/original.obj').read_text().splitlines():
 s=line.split()
 if not s:continue
 if s[0]=='v':v.append(tuple(map(float,s[1:4])))
 elif s[0]=='vt':uv.append(tuple(map(float,s[1:3])))
 elif s[0]=='f':
  p=[]
  for item in s[1:]:
   ids=item.split('/');p.append(v[int(ids[0])-1]+uv[int(ids[1])-1])
  polys.append(p)
# Extract the authored second tread, excluding its railing, with interpolated UVs.
lo=(-55.153,16.34,19.627108);hi=(45.867,33.01,44.641975)
for axis in range(3):
 for bound,sign in [(lo[axis],1),(hi[axis],-1)]:
  result=[]
  for poly in polys:
   q=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    ina=(a[axis]-bound)*sign>=-1e-6;inb=(b[axis]-bound)*sign>=-1e-6
    if ina:q.append(a)
    if ina!=inb:
     t=(bound-a[axis])/(b[axis]-a[axis]);q.append(tuple(a[i]+t*(b[i]-a[i]) for i in range(5)))
   if len(q)>=3:result.append(q)
  polys=result
assert polys
# Close the section cuts so each extracted tread remains a solid visible module.
x0,z0,y0=lo;x1,z1,y1=hi
corners=[(x0,z0,y0,0,0),(x1,z0,y0,1,0),(x1,z0,y1,1,1),(x0,z0,y1,0,1),(x0,z1,y0,0,0),(x1,z1,y0,1,0),(x1,z1,y1,1,1),(x0,z1,y1,0,1)]
for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:polys.append([corners[i] for i in ids])
out=r/'SourceArt/L2/UserPack/StairRepair';out.mkdir(exist_ok=True);lines=['o AuthoredTreads27'];vs=[];ts=[];fs=[]
for step in range(27):
 for poly in polys:
  ids=[]
  for x,z,y,u,w in poly:
   # Flip the authored descending axis into the level's ascending +Y direction.
   xx=(x-lo[0])/(hi[0]-lo[0])*180-90;yy=(hi[2]-y)/(hi[2]-lo[2])*32+step*32;zz=(z-lo[1])/(hi[1]-lo[1])*20+step*20
   vs.append('v %.6f %.6f %.6f'%(xx,yy,zz));ts.append('vt %.6f %.6f'%(u,w));ids.append(len(vs))
  # Axis interchange plus reversal retains handedness; use original winding.
  fs.append('f '+' '.join(str(i)+'/'+str(i) for i in ids))
(out/'SM_L2AuthoredTreads27.obj').write_text('\n'.join(lines+vs+ts+fs));print('Extracted polygons',len(polys))
