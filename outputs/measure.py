from PIL import Image
from pathlib import Path
import json
d=Path('outputs/design/evidence')
def lum(rgb):
 r,g,b=[v/255 for v in bytes.fromhex(rgb)]
 return sum(k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for k,v in zip([.2126,.7152,.0722],[r,g,b]))
def pair(a,b):
 x,y=sorted((lum(a),lum(b)))
 print(a,b,round((y+.05)/(x+.05),2))
for a,b in [('fff9ee','8b6229'),('09140f','f2d18a'),('795823','f1ebdf'),('444c46','f1ebdf'),('929e92','12271f'),('a5b7ad','12271f'),('d0d2c8','09140f'),('fff9ee','795823'),('f2d18a','10221e')]:pair(a,b)
for w in ['390','1440']:
 im=Image.open(d/f'backdrop{w}.png')
 for a in json.loads((d/f'stable{w}.json').read_text()):
  if a[0].startswith(('p.address','p.descriptor','a.onward')):
   x,y,u,v=a[2:6]
   bg=max({bytes(c).hex() for c in im.crop((x,y,x+u,y+v)).getdata()},key=lum)
   print(w,a[0],end=' ');pair('fff8ed' if 'descriptor' in a[0] else 'f1d6a8',bg)
