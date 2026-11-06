exec(open('Scripts/AnalyzeL2StairGeometry.py',encoding='utf-8-sig').read().split('for f in fs:')[0])
parent=list(range(len(v)))
def find(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def union(a,b):parent[find(a)]=find(b)
keys={}
for i,p in enumerate(v):
 key=tuple(round(x,3) for x in p)
 if key in keys:union(i,keys[key])
 else:keys[key]=i
for f in fs:
 for i in f[1:]:union(f[0],i)
groups={}
for i in range(len(v)):groups.setdefault(find(i),[]).append(i)
for ids in groups.values():
 lo=[min(v[i][j] for i in ids) for j in range(3)];hi=[max(v[i][j] for i in ids) for j in range(3)]
 if len(ids)>20:print(len(ids),lo,hi)
