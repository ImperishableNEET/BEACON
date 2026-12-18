"""Build 16 hand-designed SNES 2bpp panorama frames and palette attributes."""
from PIL import Image, ImageDraw
from pathlib import Path
from math import sin,cos,tau
from random import Random
from struct import pack
colors=[
 '070f23 1d3659 4aaab5 e4f2fc','070f23 183a50 49d2bb 76ffda',
 '070f23 205080 45c6aa ffc478','070f23 205080 45c6aa 9cdfff',
 '070f23 15294e 375e88 a3cdea','070f23 253755 6daec5 ffd490',
 '070f23 142f50 226183 61d9db','070f23 24375b 68a4b4 ffdf98']
def pal(x,y):
 if 32<=x<56:return 7
 if y==24:return 5 if 184<=x<216 or 56<=x<80 else 6
 if 184<=x<216 or 128<=x<152:return 5
 return 4
attrs=bytearray(Path('attr.bin').read_bytes())
for i in range(128):
 attrs[64+i]=1+4*pal(i%32*8,i//32*8)
Path('sea.attr').write_bytes(attrs)
Path('sea.pal').write_bytes(b''.join(pack('<H',sum((int(c[i*2:i*2+2],16)>>3)<<(5*i) for i in range(3))) for row in colors for c in row.split()))
out=bytearray()
for f in range(16):
 rng=Random(44)
 t=f*tau/16
 im=Image.new('P',(256,32));d=ImageDraw.Draw(im)
 for i in range(58):
  x,y=rng.randrange(256),rng.randrange(19)
  d.point((x,y),3 if (i+f)%8<2 else 1)
 # Light grazes the horizon as the lens rotates.
 reach=int(125*cos(t))
 for dx in range(1,abs(reach)+1):
  x=44+dx*(1 if reach>0 else -1)
  radius=1+dx//15
  for dy in range(-radius,radius+1):
   if dx<abs(reach)*.74 or (x+dy)%2:
    d.point((x,10+dy),2 if dx<32 or (abs(dy)<2 and dx<70) else 1)
 d.ellipse((192,2,205,15),3);d.ellipse((190,0,201,12),0)
 for x in range(256):
  y=20+int(2*sin(x*.06)+sin(x*.22))
  d.line((x,y,x,24),1)
 d.polygon([(155,24),(175,18),(189,22),(227,14),(255,18),(255,24)],0)
 for x in (4,10,21,173,176,182,225,229,238,245,251):
  d.point((x,22),3)
 d.rectangle((0,24,255,31),1)
 for j in range(95):
  y=rng.randrange(24,32);x=(rng.randrange(256)+int(4*sin(t+j)))%256
  d.line((x,y,x+rng.randrange(2,9),y),2 if j%3 else 0)
 for j in range(18):
  x=198+int(sin(j*7+t)*rng.randrange(2,12));y=24+j%8
  d.line((x,y,x+2+j%3,y),3 if j%3 else 2)
 # Headland and lantern house.
 d.polygon([(0,26),(19,21),(25,23),(34,19),(56,20),(76,27),(25,29),(0,28)],0)
 d.polygon([(39,23),(42,11),(46,11),(49,23)],2)
 d.polygon([(40,22),(42,12),(43,12),(43,22)],3)
 d.rectangle((41,15,47,17),1);d.rectangle((44,20,45,23),0)
 d.rectangle((38,12,50,12),3);d.rectangle((40,8,48,11),0)
 d.rectangle((41,9,47,11),3);d.line((44,5,44,2),2)
 d.polygon([(38,8),(44,4),(50,8)],2)
 d.rectangle((30,19,38,23),1);d.polygon([(28,18),(34,15),(40,18)],2)
 d.rectangle((32,20,33,21),3)
 for x in (19,24,54,60):
  d.polygon([(x-3,23),(x,13+x%6),(x+3,23)],0)
 # Fishing boat, mast and wake.
 x=139+int(3*sin(t));y=23+round(sin(2*t))
 d.line((x-18,y+2,x-6,y+2),3)
 d.polygon([(x-8,y-2),(x+8,y-2),(x+4,y+1),(x-5,y+1)],0)
 d.line((x-8,y-2,x+8,y-2),2)
 d.rectangle((x-4,y-5,x+1,y-3),0);d.point((x-2,y-4),3)
 d.line((x+2,y-10,x+2,y-3),2);d.point((x+2,y-10),3)
 for by in range(0,32,8):
  for bx in range(0,256,8):
   for y in range(by,by+8):
    for plane in (0,1):
     out.append(sum(((im.getpixel((bx+i,y))>>plane)&1)<<(7-i) for i in range(8)))
assert len(out)==32768
Path('sea.bin').write_bytes(out)
