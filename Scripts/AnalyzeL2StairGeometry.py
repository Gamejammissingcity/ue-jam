from pathlib import Path
from collections import defaultdict
v=[];fs=[];d=defaultdict(lambda:[0,1e9,-1e9,1e9,-1e9])
for l in Path('Artifacts/L2ReplacementAcceptance/stair.obj').read_text().splitlines():
 s=l.split()
 if not s:continue
 if s[0]=='v':v.append(tuple(map(float,s[1:4])))
 elif s[0]=='f':fs.append([int(t.split('/')[0])-1 for t in s[1:]])
for f in fs:
 a,b,c=[v[i] for i in f[:3]]
 if max(a[1],b[1],c[1])-min(a[1],b[1],c[1])>.05:continue
 area=abs((b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2]))/2
 q=d[round(a[1],2)];q[0]+=area;q[1]=min(q[1],a[2],b[2],c[2]);q[2]=max(q[2],a[2],b[2],c[2]);q[3]=min(q[3],a[0],b[0],c[0]);q[4]=max(q[4],a[0],b[0],c[0])
print(sorted([(k,q) for k,q in d.items() if q[0]>100],key=lambda x:x[0]))
