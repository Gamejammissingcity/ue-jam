from pathlib import Path
import math,struct,zlib
base=Path('C:/Users/tiany/ue-gj/SourceArt/L2/UserPack');raw=Path('C:/Users/tiany/Downloads/L2L3/L2L3/PENQUAN.png').read_bytes();pos=8;compressed=b''
while pos<len(raw):
 n=struct.unpack('>I',raw[pos:pos+4])[0];kind=raw[pos+4:pos+8];d=raw[pos+8:pos+8+n];pos+=n+12
 if kind==b'IHDR':tw,th,depth,ct,*_=struct.unpack('>IIBBBBB',d)
 if kind==b'IDAT':compressed+=d
channels={2:3,6:4}[ct];data=zlib.decompress(compressed);stride=tw*channels;rows=[];prev=bytearray(stride);p=0
for yy in range(th):
 f=data[p];p+=1;row=bytearray(data[p:p+stride]);p+=stride
 for i in range(stride):
  a=row[i-channels] if i>=channels else 0;b=prev[i];c=prev[i-channels] if i>=channels else 0
  if f==1:q=a
  elif f==2:q=b
  elif f==3:q=(a+b)//2
  elif f==4:
   pp=a+b-c;ds=[abs(pp-a),abs(pp-b),abs(pp-c)];q=[a,b,c][ds.index(min(ds))]
  else:q=0
  row[i]=(row[i]+q)&255
 rows.append(row);prev=row
v=[];uv=[];faces=[]
for line in (base/'FountainPreview.obj').read_text().splitlines():
 s=line.split()
 if not s:continue
 if s[0]=='v':v.append(tuple(map(float,s[1:4])))
 elif s[0]=='vt':uv.append(tuple(map(float,s[1:3])))
 elif s[0]=='f':
  pts=[tuple(int(a) if a else 0 for a in x.split('/')) for x in s[1:]]
  for i in range(1,len(pts)-1):faces.append([pts[0],pts[i],pts[i+1]])
center=[(min(p[i] for p in v)+max(p[i] for p in v))/2 for i in range(3)];v=[tuple(p[i]-center[i] for i in range(3)) for p in v]
# OBJ Y is vertical. Orthographic three-quarter inspection view.
az=.65;el=.48;right=(math.cos(az),0,-math.sin(az));up=(-math.sin(az)*math.sin(el),math.cos(el),-math.cos(az)*math.sin(el));toward=(math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
proj=[(dot(p,right),dot(p,up),dot(p,toward)) for p in v];size=1000;scale=850/max(max(p[i] for p in proj)-min(p[i] for p in proj) for i in [0,1]);screen=[(p[0]*scale+size/2,size/2-p[1]*scale,p[2]) for p in proj];pixels=bytearray([237,232,220]*(size*size));zb=[-1e30]*(size*size)
for face in faces:
 ids=[p[0]-1 for p in face];tri=[screen[i] for i in ids];a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
 if abs(den)<1e-8:continue
 xyz=[v[i] for i in ids];ab=[xyz[1][i]-xyz[0][i] for i in range(3)];ac=[xyz[2][i]-xyz[0][i] for i in range(3)];nn=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);ln=math.sqrt(dot(nn,nn)) or 1;shade=.6+.4*abs(dot(nn,(.4,.8,.45))/ln)
 tex=[uv[p[1]-1] if len(p)>1 and p[1] else (0,0) for p in face]
 for y in range(max(0,int(min(p[1] for p in tri))),min(size-1,int(max(p[1] for p in tri)))+1):
  for x in range(max(0,int(min(p[0] for p in tri))),min(size-1,int(max(p[0] for p in tri)))+1):
   w1=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;w2=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;w3=1-w1-w2
   if min(w1,w2,w3)<0:continue
   z=w1*a[2]+w2*b[2]+w3*c[2];idx=y*size+x
   if z<=zb[idx]:continue
   zb[idx]=z;u0=sum(w*t[0] for w,t in zip((w1,w2,w3),tex))%1;v0=sum(w*t[1] for w,t in zip((w1,w2,w3),tex))%1;tx=min(tw-1,int(u0*tw));ty=min(th-1,int((1-v0)*th));col=rows[ty][tx*channels:tx*channels+3];pixels[idx*3:idx*3+3]=bytes(min(255,int(q*shade)) for q in col)
def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
scan=b''.join(b'\0'+pixels[y*size*3:(y+1)*size*3] for y in range(size));png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'');(base/'Fountain_AssetPreview.png').write_bytes(png);print('Preview created',len(faces),'triangles')
