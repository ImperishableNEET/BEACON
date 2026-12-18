"""Exercise actual SPC output from the bsnes libretro callbacks."""
from array import array
pcm=array('h')
def batch(p,n):
 pcm.frombytes(c.string_at(p,n*4))
 return n
exec(open('test.py').read().split('run(30)')[0].replace('lambda a,b:None','lambda a,b:pcm.extend((a,b))').replace('lambda a,b:b','batch'))
def capture(frames,action=None):
 del pcm[:]
 if action: action()
 run(frames)
 levels=[max(map(abs,pcm[i:i+6400])) for i in range(0,len(pcm)-6399,6400)]
 print(levels)
 assert max(levels)<30000 and max(levels)>1500 and levels[-1]==0
 return levels
capture(120+int(sys.argv[2]) if len(sys.argv)>2 else 120)
for i in range(3):press(11)
capture(80,lambda:press(3))
assert b'LAMP' in show()[256:448]
press(11)
levels=capture(160,lambda:press(3))
status=show()[448:480]
print(status)
if b'BELL' in status:
 # The same bell recording is retriggered at 580 ms intervals.
 assert all(max(levels[i:i+2])>5000 for i in (0,5,11))
 assert max(levels[4:6]) < max(levels[6:8])
 assert max(levels[10:12]) < max(levels[12:14])
else:
 assert b'HORN' in status and max(levels[8:11])>500
target=int(b'BLUE' in status)+2*int(b'HORN' in status)
miss=len(sys.argv)>3 and sys.argv[3]=='miss'
for i in range(4+(target^int(miss))):press(11)
capture(130,lambda:press(3))
assert (b'EMPTY WATER' if miss else b'ALL SAFE') in show()[256:448]
print('audio passed')
finish()
