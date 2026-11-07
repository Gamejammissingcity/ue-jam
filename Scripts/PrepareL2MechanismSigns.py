from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,random,math
r=Path(__file__).resolve().parents[1];o=r/'SourceArt/L2/MechanismSigns';rows=json.loads((o/'scene-before.json').read_text(encoding='utf8'));made=[]
for row in rows:
 if 'Doctor' in row['text'] or row['text']=='APOTHECARY / ATTIC':continue
 text=row['text'];name=row['name'];w,h=1536,384;im=Image.new('RGB',(w,h),(205,143,89));d=ImageDraw.Draw(im);rng=random.Random(75)
 # Original painted wood graphic: layered warm brush strokes, subtle grain and worn edges.
 for i in range(1400):
  x=rng.randint(-400,w);y=rng.randrange(h);length=rng.randint(30,650);shade=rng.choice([(214,155,101),(199,134,81),(220,164,109),(203,142,88)])
  d.line((x,y,x+length,y+rng.randint(-4,4)),fill=shade,width=rng.randint(1,4))
 for y in [14,h-15]:d.line((14,y,w-14,y),fill=(162,103,58),width=3)
 d.rectangle((4,4,w-5,h-5),outline=(154,95,52))
 fs=160
 while True:
  f=ImageFont.truetype('C:/Windows/Fonts/comicbd.ttf',fs);tw,th=d.textsize(text,font=f)
  if tw<1370:break
  fs-=2
 d.text(((w-tw)/2,(h-th)/2-8),text,font=f,fill=(56,30,16))
 p=o/(name+'.png');im.save(p);made.append(dict(name=name,text=text,file=p.name,width_cm=min(300,max(150,len(text)*10)),height_cm=min(300,max(150,len(text)*10))/4))
(o/'assets.json').write_text(json.dumps(made,indent=2));print('Signs prepared:',len(made))
# Original chamfered wooden board, front + back readable, UVs preserve texture ratio.
poly=[(-48,-12.5),(48,-12.5),(50,-10.5),(50,10.5),(48,12.5),(-48,12.5),(-50,10.5),(-50,-10.5)];lines=['o L2PaintedSign'];vertices=[];uv=[];faces=[]
for side in [1,-1]:
 start=len(vertices);vertices.append((side*1.5,0,0));uv.append((.5,.5))
 for y,z in poly:vertices.append((side*1.5,y,z));uv.append(((y/100+.5) if side==1 else (.5-y/100),.5+z/25))
 for i in range(8):
  f=(start+1,start+2+i,start+2+(i+1)%8);faces.append(f if side==1 else f[::-1])
for i in range(8):
 a=2+i;b=2+(i+1)%8;faces.extend([(a,b,b+9),(a,b+9,a+9)])
lines+=['v %f %f %f'%v for v in vertices];lines+=['vt %f %f'%t for t in uv];lines+=['f '+' '.join('%d/%d'%(i,i) for i in f) for f in faces];(o/'L2PaintedSign.obj').write_text('\n'.join(lines))
