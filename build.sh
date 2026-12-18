set -eu
if [ "${RENDER:-0}" = 1 ]; then python3 art.py; python3 night.py; fi
python3 audio.py
cc65 -Oirs game.c -o game.s
ca65 game.s
ca65 boot.s
ca65 infer.s
ca65 chat.s
ld65 -C rom.cfg boot.o game.o infer.o chat.o none.lib -o Beacon.sfc -m map.txt
python3 - <<'PY'
import struct
p='Beacon.sfc'
b=bytearray(open(p,'rb').read())
assert len(b)==65536
for address,path in [(0xe000,'tiles.bin'),(0xf000,'sea.attr'),(0xf400,'sea.pal'),(0xf500,'audio.bin')]:
 data=open(path,'rb').read()
 b[address:address+len(data)]=data
b.extend(open('world.bin','rb').read())
b.extend(open("chat.bin","rb").read())
assert len(b)==4194304
assert not any(b[125*32768:126*32768])
b[125*32768:126*32768]=open("sea.bin","rb").read()
s=sum(b)&65535
b[32732:32736]=struct.pack('<HH',65535-s,s)
open(p,'wb').write(b)
PY
