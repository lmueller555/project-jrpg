"""Author a connected, interrupted cap/corner seam atlas; not reference art."""
from PIL import Image
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent
image=Image.new('RGBA',(64,16),(0,0,0,0))
for x in range(64):
    image.putpixel((x,0),(30,38,50,100))
    if x%13 not in [10,11]:image.putpixel((x,1),(73,66,62,80))
for start,width in [(2,5),(24,7),(46,4)]:
    for dx in range(width):
        rise=[2,4,3,5,4,3,2,3,2][dx%9]
        for y in range(2,rise+3):image.putpixel(((start+dx)%64,y),(140,146,153,180 if y<5 else 130))
        if dx%3!=0:image.putpixel(((start+dx)%64,2),(113,94,75,205))
        for y in range(rise+3,min(13,rise+6)):
            if (dx+y)%3:image.putpixel(((start+dx)%64,y),(104,112,127,60))
target=HERE/'textures/mineral_chips.png'
image.save(target)
(target.with_suffix('.json')).write_text(json.dumps({'kind':'New production albedo accents; not replacement reference artwork','method':'Three unequal finite cap/corner chip groups attached to a broken dark/warm seam; actual mesh-edge distance registration','generator':'build_mineral_texture.py','size':[64,16],'sha256':hashlib.sha256(target.read_bytes()).hexdigest()},indent=2)+'\n')
