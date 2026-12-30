set -eu
if [ "${RENDER:-0}" = 1 ]; then python3 art.py; python3 night.py; fi
python3 audio.py
python3 index_asides.py
cc65 -Os game.c -o game.s
ca65 game.s
ca65 boot.s
ca65 infer.s
python3 - <<'PY'
from pathlib import Path
import struct
scores=list(map(int,Path("resonance.inc").read_text().split(",")))
assert min(scores)>=-520 and max(scores)<=520
weights=Path("chat.bin").read_bytes()[84*32768:88*32768]
assert max(sum(map(abs,row)) for row in struct.iter_unpack("32b",weights))*80+520<32768
Path("curve.bin").write_bytes(struct.pack("<128h",*scores))
PY
ca65 chat.s
ld65 -C rom.cfg boot.o game.o infer.o chat.o none.lib -o Beacon.sfc -m map.txt
python3 - <<'PY'
import re, struct
from pathlib import Path
from notices import cartridge_notice
# Keep the linker report independent of the tool installation path.
report=Path("map.txt")
report.write_text("\n".join(
 re.sub(r"^.*[/\\\\](none\.lib\()",r"\1",line).rstrip()
 for line in report.read_text().splitlines()
)+"\n")
p='Beacon.sfc'
b=bytearray(open(p,'rb').read())
assert len(b)==65536
def asset(path,size):
 data=Path(path).read_bytes()
 if len(data)!=size:
  raise ValueError(f"{path}: expected {size} bytes, got {len(data)}")
 return data

for address,path,size in [(0xe000,'tiles.bin',4096),(0xf000,'sea.attr',1024),(0xf400,'sea.pal',64)]:
 b[address:address+size]=asset(path,size)
assert not any(b[0xf440:0xf8c0])
b[0xf440:0xf8c0]=asset('coast.bin',1152)
assert not any(b[0xf8c0:0xfec0])
b[0xf8c0:0xfec0]=asset('meteor.bin',1536)
b.extend(asset('world.bin',35*32768))
b.extend(asset('chat.bin',91*32768))
assert b[101*32768:101*32768+3]==bytes.fromhex("0000f3"), "Run pack_deep.py first"
assert len(b)==4194304
# Reject a pre-GRU pack before jumping into this bank on the SA-1.
assert b[119*32768+9216:119*32768+9218]==bytes([16,0])
assert b[120*32768+20482] in range(243,247)
assert b[116*32768+1152:116*32768+1156]==b"JT01", "Run train_joint.py and select a checkpoint"
gates=Path("gates.bin").read_bytes()
pos=119*32768+0x6000
assert 0<len(gates)<=8192 and not any(b[pos:pos+len(gates)])
b[pos:pos+len(gates)]=gates
after=bytes(int(x)&255 for x in Path("after.inc").read_text().split(","))
assert len(after)==1216 and len(gates)+len(after)<=8192
assert not any(b[pos+6976:pos+8192])
b[pos+6976:pos+8192]=after
decoder=Path("decoder.bin").read_bytes()
start=101*32768+0x3100
assert 0<len(decoder)<=0xa00 and not any(b[start:start+len(decoder)])
b[start:start+len(decoder)]=decoder
clouds=126*32768+0x3000
assert not any(b[clouds:clouds+2064])
b[clouds:clouds+2064]=asset('clouds.bin',2064)
assert not any(b[125*32768:126*32768])
b[125*32768:126*32768]=asset('sea.bin',32768)
village=126*32768+0x3900
assert not any(b[village:village+1024])
b[village:village+1024]=asset('village.bin',1024)
rescue=127*32768+0x7000
assert not any(b[rescue:rescue+2256])
b[rescue:rescue+2256]=asset('rescue.bin',2256)
# DSP image occupies the unused tail of the first vocabulary block.
spc=98*32768+0x6000
audio=asset('audio.bin',0x2000)
assert not any(b[spc:spc+len(audio)])
b[spc:spc+len(audio)]=audio
replies=open('replies.txt','rb').read().splitlines()
assert all(0<len(line)<=127 for line in replies)
dialogue=b''.join(line.ljust(128,b'\0') for line in replies)
offset=99*32768+0x6000
assert len(dialogue)<=0x2000 and not any(b[offset:offset+len(dialogue)])
b[offset:offset+len(dialogue)]=dialogue
# Embed the project's MIT text in spare vocabulary space.
offset=100*32768+0x6000
notice=cartridge_notice()
assert len(notice)<=0x2000 and not any(b[offset:offset+len(notice)])
b[offset:offset+len(notice)]=notice
extension=Path("extended.bin").read_bytes()
start=116*32768+0x3100
assert 0<len(extension)<=20224 and not any(b[start:start+len(extension)])
b[start:start+len(extension)]=extension
s=sum(b)&65535
b[32732:32736]=struct.pack('<HH',65535-s,s)
open(p,'wb').write(b)
PY
