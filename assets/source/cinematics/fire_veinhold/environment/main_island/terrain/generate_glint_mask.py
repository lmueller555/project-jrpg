from PIL import Image,ImageDraw
from pathlib import Path
import random
im=Image.new('RGB',(128,128),'black');draw=ImageDraw.Draw(im);rng=random.Random(1729);centers=[]
for attempt in range(10000):
 x=rng.randrange(128);y=rng.randrange(128)
 if any((min(abs(x-a),128-abs(x-a))/13)**2+(min(abs(y-b),128-abs(y-b))/5)**2<1 for a,b in centers):continue
 centers.append((x,y));length=rng.randrange(8,23);h=rng.randrange(2,5)
 shape=[(x-length//2,y+1),(x-length//2+3,y),(x+length//2-3,y),(x+length//2,y+1),(x+length//2-2,y+h-1),(x-length//2+2,y+h)]
 for dx in [-128,0,128]:
  for dy in [-128,0,128]:draw.polygon([(a+dx,b+dy) for a,b in shape],fill='white')
 if len(centers)>=30:break
out=Path(__file__).resolve().parent/'textures';out.mkdir(exist_ok=True)
im.save(out/'far_glint_groups.png')
print('Generated',len(centers),'wrapped pixel crests.')
