"""Assemble the Night Watch SPC700 program, cue table and recorded BRR samples."""
from struct import pack
from pathlib import Path

# IPL loads at $0200. $0300 = DSP directory, $0400 = cue pointers.
image = bytearray(0x2000)
pc = 0
def emit(*data):
    global pc
    image[pc:pc+len(data)] = bytes(data)
    pc += len(data)
def branch(op, dest):
    assert abs(dest-pc-2)<128
    emit(op, (dest-pc-2)&255)
def mov(dp, value):
    emit(0x8f, value, dp)
def dsp(reg, value):
    mov(0xf2,reg)
    mov(0xf3,value)

emit(0x20)                       # clrp
dsp(0x6c,0x60)                   # mute, inhibit echo writes
for reg in [0x5c,0x2d,0x3d,0x4d,0x2c,0x3c]:
    dsp(reg,0)
dsp(0x5d,3)
dsp(0x0c,92)
dsp(0x1c,92)
dsp(0x6c,0x20)
mov(0xfa,80)                     # timer 0, 100 Hz
mov(0xf1,1)
mov(0x10,0)                      # last command
mov(0x11,0)                      # delay, 0 = idle
poll = pc
emit(0xe4,0xf5,0x64,0x10)        # mov a,$f5 / cmp a,$10
check = pc
emit(0xf0,0)                     # beq timer
emit(0xc4,0x10,0x28,15,0x1c,0x5d) # store; strip serial, asl, mov x,a
emit(0xf5,0,4,0xc4,0x12,0xf5,1,4,0xc4,0x13)
mov(0x11,1)
image[check+1] = pc-check-2
emit(0xe4,0xfd)                  # timer
branch(0xf0,poll)
emit(0xe4,0x11)
branch(0xf0,poll)
emit(0x8b,0x11)
branch(0xd0,poll)
emit(0x8d,0)                     # y=0
pair = pc
emit(0xf7,0x12,0xfc,0x68,0xff)   # mov a,[$12]+y / inc y / cmp a,#$ff
emit(0xf0,9)                     # $ff = wait
emit(0xc4,0xf2,0xf7,0x12,0xfc,0xc4,0xf3)
branch(0x2f,pair)

emit(0xf7,0x12,0xfc,0xc4,0x11)   # delay
emit(0xdd,0x60,0x84,0x12,0xc4,0x12,0x90,2,0xab,0x13) # pointer += y
branch(0x2f,poll)
assert pc<=256

pc=0x220
def cue(number):
    image[512+number*2:514+number*2]=pack('<H',0x200+pc)

def sample(channel, source, volume, pitch=0x400):
    # Fixed gain envelope and 8 kHz playback at pitch $0400.
    for offset, value in enumerate((volume, volume, pitch & 255, pitch >> 8, source, 0, 0, 127)):
        emit(channel*16+offset,value)

def play(mask, delay=0):
    emit(0x4c,mask,255,delay)

cue(1) # Brief squelch on transmit.
sample(0,0,36)
play(1)
cue(2) # Light clue. A pair of short radio clicks.
sample(1,0,27,0x600)
play(2,15)
play(2)
cue(3) # Three separate strikes of the same ship bell.
sample(1,1,82)
play(2,58)
play(2,58)
play(2)
cue(4) # One long foghorn blast.
sample(3,2,66)
play(8)
cue(5) # Successful rescue. Two bell strikes.
sample(1,1,77)
play(2,48)
play(2)
cue(6) # Missed rescue. A low horn.
sample(3,2,50,0x350)
play(8)
cue(7) # Radio comes online.
sample(0,0,26)
play(1,16)
play(1)
for source, name in enumerate(('radio', 'bell', 'horn')):
    address=0x200+pc
    image[256+source*4:260+source*4]=pack('<HH',address,address)
    data=Path('audio',name+'.brr').read_bytes()
    assert len(data)%9==0 and data[-9]&3==1
    emit(*data)

assert pc<=0x2000
Path('audio.bin').write_bytes(image)
