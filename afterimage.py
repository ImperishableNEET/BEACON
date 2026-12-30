'''Quantized three-step training on linked images. No text templates in ROM.'''
from pathlib import Path
import torch
from joint_model import floor,rounded
torch.manual_seed(134)
torch.set_num_threads(3)
b=bytearray(Path('chat.bin').read_bytes())
V=[b[61*32768+i//1024*32768+i%1024*24:61*32768+i//1024*32768+i%1024*24+24].strip(bytes(1)).decode() for i in range(3072)]
E=torch.frombuffer(b,dtype=torch.int8,count=4096*32,offset=84*32768).reshape(-1,32).float()
# Parallel images ordered from literal association to consequence.
rows='''CLOCK WATCH
BOOK PAPER
BIRD WINGS
RADIO SONG
TREE FOREST
SHIP BOAT
DOOR KEY
STAR MOON
RAIN CLOUD
DOG CAT
FLOWER GARDEN
FIRE CANDLE
TRAIN CAR
PHONE LETTER
STONE ROCK
HOUSE WINDOW'''.splitlines()
# Prefer images actually reachable in the game's limited follower tables.
routes='''TIME DAY|HAND NIGHT|MORNING SUN
STORY WORD|VOICE NAME|LIFE MEMORY
SKY AIR|WIND CLOUD|SUN STORM
SOUND MUSIC|VOICE SONG|SILENCE NAME
GARDEN EARTH|WIND RAIN|LIFE SUN
WATER SEA|TIDE SHORE|HOME LIGHT
ROOM HOUSE|WINDOW LIGHT|HOME SILENCE
NIGHT SKY|LIGHT DARK|DREAM MORNING
WATER CLOUD|WIND STORM|SEA TIDE
FRIEND LOVE|HEART NAME|HOME MEMORY
SUN LIFE|LIGHT RAIN|EARTH DAY
LIGHT SUN|DARK NIGHT|STORM FEAR
ROAD CITY|WORLD DISTANCE|HOME DAY
VOICE WORD|SOUND NAME|SILENCE MEMORY
EARTH ISLAND|WATER WAVES|SHORE TIME
ROOM HOME|DOOR LIGHT|SILENCE NIGHT'''.splitlines()
rows=[r+'|'+path for r,path in zip(rows,routes)]
groups=[[[V.index(w) for w in col.split() if w in V] for col in row.split('|')] for row in rows]
groups=[g for g in groups if all(g)]
print(len(groups))

W=torch.nn.Parameter(torch.randn(24,40)*2)
P=torch.nn.Parameter(torch.randn(32,8)*2)
opt=torch.optim.Adam([W,P],lr=.135)
def cell(x,h,w):
    def lin(a):return torch.cat((x,a),1)@w.T
    r,z=(floor(lin(h)[:,:16]/64)+16).clamp(0,32).chunk(2,1)
    n=floor(lin(floor(h*r/32))[:,16:]/32).clamp(-32,32)
    return n+floor((h-n)*z/32)
# Teacher-force miniature exchanges through the frozen word GRU.
# Cache its terminal states and predictions at the image position.
from joint_model import Joint,segments
import random
rng=random.Random(134)
teacher=Joint(b).requires_grad_(False)
def example(q,reply):
    a=d=32;f=[]
    for ch in q[:28]:
        c=ord(ch);f.append(((31*a+d)*31+c)%8192);a,d=d,c
    return f+[8192]*(28-len(f)),segments(f),[1]+[V.index(t) for t in reply.split()]+[V.index('.')]
def episode():
    t=[rng.choice(col) for col in rng.choice(groups)]
    x=V[t[0]]
    turns=[example(rng.choice(['I FOUND A ','I SAW A ','I HAVE A ','I LOST A '])+x,'I SEE THE '+x)]
    for y in t[1:]:
        q=rng.choice(['AND THEN','WHY','WHAT NEXT','GO ON','HOW SO','WHERE IS IT'])
        turns.append(example(q,rng.choice(['I THINK OF','I CAN SEE','I STILL HEAR','I DREAM OF','I REMEMBER THE','I MISS THE'])+' '+V[y]))
    return t,turns
corpus=[episode() for _ in range(4096)]
labels=torch.tensor([t for t,_ in corpus])
with torch.no_grad():
    inputs=[torch.tensor(c) for c in zip(*(turn for _,ep in corpus for turn in ep))]
    cache=[]
    for batch in zip(*(u.split(256) for u in inputs)):
        act,state,_=teacher(*batch)
        cache.append(torch.stack((state[:,-1],act[:,-3]),1))
    cache=torch.cat(cache).reshape(-1,4,2,32)
for step in range(1000):
    ix=torch.randint(len(corpus),(128,))
    tokens=labels[ix]
    h=torch.zeros(128,8)
    w,p=[rounded(t.clamp(-14,14)) for t in [W,P]]
    loss=0
    for j in range(3):
        x=(E[tokens[:,0]]*3 if j==0 else 0)+(cache[ix,j,0]//16)+torch.randint(-2,3,(128,32)).float()
        h=cell(x.clamp(-32,32),h,w)
        out=floor(h@p.T/64).clamp(-16,16)
        scores=(out+cache[ix,j+1,1]*.15).clamp(-32,32)@E.T/72
        if not j:
            # Retain some local geometry of the original output space.
            anchor=E[tokens[:,0]]
            loss+=.035*(out-anchor).square().mean()
        # Contrast a shuffled conversation while the generator stays frozen.
        future=E[tokens[:,j+1]]
        loss+=.4*torch.nn.functional.softplus(1+((out.roll(1,0)-out)*future).sum(1)/96).mean()
        # Match future images, penalize returning to the initiating noun.
        loss+=torch.nn.functional.cross_entropy(scores,tokens[:,j+1])
        loss+=.7*torch.nn.functional.cross_entropy(out@E.T/32,tokens[:,j+1])
        loss+=.25*torch.nn.functional.softplus(scores.gather(1,tokens[:,:1])).mean()+.003*out.square().mean()
    opt.zero_grad();loss.backward();opt.step()
    if step%100==0:print(step,float(loss))
data=torch.cat([w.flatten(),p.flatten()]).detach().to(torch.int8)
Path('after.inc').write_bytes((','.join(map(str,data.tolist()))+chr(10)).encode())
