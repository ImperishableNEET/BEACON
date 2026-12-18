from PIL import Image, ImageDraw, ImageFont
import random,struct
random.seed(24)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',9)
tiles=bytearray(4096)
def tile(i,img):
 for y in range(8):
  for x in range(8):
   c=img.getpixel((x,y))
   for k in range(2): tiles[16*i+y*2+k]|=((c>>k)&1)<<(7-x)
for i in range(32,96):
 a=Image.new('L',(8,8))
 ImageDraw.Draw(a).text((1,-2),chr(i),font=f,fill=255)
 a=a.point(lambda v: 3 if v>=85 else 0)
 if 65<=i<=90:
  rows="0e11111f111111 1e11111e11111e 0f10101010100f 1e11111111111e 1f10101e10101f 1f10101e101010 0f10101311110f 1111111f111111 0e04040404040e 0702020212120c 11121418141211 1010101010101f 111b1515111111 11191513111111 0e11111111110e 1e11111e101010 0e11111115120d 1e11111e141211 0f10100e01011e 1f040404040404 1111111111110e 11111111110a04 1111111515150a 11110a040a1111 11110a04040404 1f01020408101f".split()
  a=Image.new('L',(8,8))
  for y,v in enumerate(bytes.fromhex(rows[i-65])):
   for x in range(5):a.putpixel((x+1,y),3 if v&(16>>x) else 0)
 tile(i,a);tile(i+128,a.point(lambda v:0 if v else 3))
a=Image.new('L',(160,32))
d=ImageDraw.Draw(a)
for _ in range(40): d.point((random.randrange(160),random.randrange(22)),random.choice([1,2,3]))
d.ellipse((113,2,128,17),3);d.ellipse((119,0,132,13),0)
d.polygon([(32,9),(110,4),(110,14)],1)
d.polygon([(0,25),(14,21),(34,19),(57,26),(0,29)],2)
d.polygon([(22,22),(25,11),(31,11),(34,22)],3)
d.rectangle((24,15,32,17),1);d.rectangle((25,7,31,10),3)
d.polygon([(22,6),(28,2),(34,6)],2)
for i in range(90):
 x=random.randrange(160);y=random.randrange(25,32)
 d.line((x,y,x+random.randrange(1,10),y),3 if abs(x-118)<6 else random.choice([1,2]))
for i in range(80):
 x=i%20*8;y=i//20*8
 tile(i+96 if i<64 else i-63,a.crop((x,y,x+8,y+8)))
open('tiles.bin','wb').write(tiles)
open('attr.bin','wb').write(bytes(4*(1 if y in (1,7,16) else 2 if y in (14,25,26) else 3 if 18<=y<=24 else 0) for y in range(32) for x in range(32)))
with open('pal.bin','wb') as out:
 for c in ['08122a','194272','35babc','fff1cd','08122a','205080','45c6aa','55ffcf','08122a','205080','45c6aa','ffb564','08122a','205080','45c6aa','9cdfff']*2:
  out.write(struct.pack('<H',sum((int(c[i*2:i*2+2],16)>>3)<<(5*i) for i in range(3))))
# Relocate five logo tiles and add the remaining printable punctuation.
for i,c in enumerate([96,123,124,125,126]):
 tiles[16*(17+i):16*(18+i)]=tiles[16*c:16*(c+1)]
for c,rows in zip([96,123,124,125,126,95],['08040000000000','06040408040406','04040404040404','0c04040204040c','00000916000000','0000000000001f']):
 tiles[16*c:16*(c+1)]=bytes(16)
 a=Image.new('L',(8,8))
 for y,v in enumerate(bytes.fromhex(rows)):
  for x in range(5):a.putpixel((x+1,y),3 if v&(16>>x) else 0)
 tile(c,a);tile(c+128,a.point(lambda v:0 if v else 3))
open('tiles.bin','wb').write(tiles)
