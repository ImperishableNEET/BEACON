"""Assemble the Night Watch SPC700 program, instrument directory and BRR loops."""
from math import sin, tau
from struct import pack
from pathlib import Path

# IPL loads at $0200. $0300 = DSP directory, $0400 = cue pointers.
image = bytearray(0x800)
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

pc=0x120
for n,harmonics in enumerate([[1,.10,.04],[1,.54,.29,.17,.11],[1,.16,.23,.07,.12,.03,.08]]):
    address=0x200+pc
    image[256+n*4:260+n*4]=pack('<HH',address,address)
    wave=[sum(v*sin(tau*(k+1)*i/64) for k,v in enumerate(harmonics)) for i in range(64)]
    samples=[round(7*v/max(wave))&15 for v in wave]
    for i in range(0,64,16):
        emit(0xb3 if i==48 else 0xb0)
        for j in range(i,i+16,2):
            emit(samples[j]*16+samples[j+1])
assert pc<=0x200
pc=0x220
def cue(number):
    image[512+number*2:514+number*2]=pack('<H',0x200+pc)
def note(channel,hz,volume,sample=0,adsr=(0xbf,0x14),pan=0):
    pitch=round(hz*8.192)
    for offset,v in enumerate([volume-pan,volume+pan,pitch&255,pitch>>8,sample,*adsr]):
        emit(channel*16+offset,v)
def play(mask,delay):
    emit(0x4c,mask,255,delay)

cue(1) # radio key
note(0,784,32,adsr=(0xff,0x1a))
play(1,0)
cue(2) # light
note(1,587,39)
play(2,10)
note(2,880,36)
play(4,0)
cue(3) # three bell strikes with an inharmonic partial
for i in range(3):
    note(1,659,53,2,(0x9f,0x14),-5)
    note(2,1380,16,0,(0xbf,0x16),4)
    play(6,38 if i<2 else 0)
cue(4) # two slightly detuned reeds
note(3,147,45,1,(0x89,0xf0),-8)
note(4,149,40,1,(0x88,0xf0),8)
play(24,0)
for number,freqs in [(5,[392,494,587,784]),(6,[330,247,196]),(7,[440,659])]:
    cue(number)
    for i,hz in enumerate(freqs):
        note(i+1,hz,43,0,(0x9d,0x14),i*4-6)
        play(2<<i,15 if i+1<len(freqs) else 0)
assert pc<=len(image)==2048
Path('audio.bin').write_bytes(image)

