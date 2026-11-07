from PIL import Image,ImageDraw
from pathlib import Path
out=Path('SourceArt/L2/MechanismSigns');files=list((out/'References').rglob('*.png'));sheet=Image.new('RGB',(1000,160*((len(files)+3)//4)),'#cccccc');d=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
 im=Image.open(p).convert('RGB');im.thumbnail((240,130));sheet.paste(im,((i%4)*250,(i//4)*160));d.text(((i%4)*250,(i//4)*160+132),p.parent.name+' / '+p.name,fill='black')
sheet.save(out/'reference-sheet.jpg')
