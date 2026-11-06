from pathlib import Path
v=[];fs=[]
for l in Path('Artifacts/L2ReplacementAcceptance/stair.obj').read_text().splitlines():
 s=l.split()
 if not s:continue
 if s[0]=='v':v.append(tuple(map(float,s[1:4])))
 if s[0]=='f':fs.append([int(t.split('/')[0])-1 for t in s[1:]])
for x,y in [(0,-16),(0,16),(50,-16),(-50,-16)]:
 hits=[]
 for f in fs:
  a,b,c=[(v[i][0],v[i][2],v[i][1]) for i in f[:3]];den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-8:continue
  p=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;q=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;t=1-p-q
  if min(p,q,t)>=-.00001:hits.append(p*a[2]+q*b[2]+t*c[2])
 print(x,y,hits[:10])
