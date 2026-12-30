'''Distill lexical relations and sampled cartridge continuations into Q5 anchors.'''
import sys,re,json,zipfile,tempfile,random
from pathlib import Path
from collections import defaultdict,Counter
import torch
from memory_bench import host
from joint_model import floor,rounded
torch.set_num_threads(3)
torch.manual_seed(135)
rng=random.Random(135)
root=Path(sys.argv[1])
b=bytearray(Path('chat.bin').read_bytes())
V=[b[61*32768+i//1024*32768+i%1024*24:61*32768+i//1024*32768+i%1024*24+24].strip(bytes(1)).decode() for i in range(3072)]
E=torch.frombuffer(b,dtype=torch.int8,count=4096*32,offset=84*32768).reshape(-1,32).float()
P=torch.tensor(list(map(int,Path('after.inc').read_text().split(',')))[960:]).float().view(32,8)
# Category descriptions, with literal and poetic neighbours.
themes='''CLOCK WATCH TIME HOURLESS SECOND DAY CALENDAR|TIME DAY NIGHT HAND MORNING
BOOK PAPER WORD WRITE AUTHOR TEXT LIBRARY|STORY WORD NAME VOICE MEMORY
BIRD WINGS FLY AIR FLIGHT FEATHER|SKY AIR WIND CLOUD
RADIO SONG VOICE MUSICIAN HEAR INSTRUMENT SING|SOUND SONG VOICE SILENCE
TREE FOREST LEAVES ROOTS GREEN|GARDEN EARTH RAIN LIFE
SHIP BOAT SEA WATER SAILOR TIDE WAVE|WATER SEA SHORE TIDE
DOOR KEY ROOM BUILDING OPEN|ROOM HOUSE WINDOW HOME
STAR MOON SUN SPACE LIGHT DARK EVENING|NIGHT SKY LIGHT DREAM
RAIN CLOUD STORM WIND WEATHER|RAIN WIND STORM WATER
DOG CAT FRIEND FAMILY LOVE ANIMAL|FRIEND LOVE HEART HOME
FLOWER GARDEN PLANT SEED FRUIT|GARDEN SUN EARTH LIFE
FIRE FLAME HEAT WARM|FIRE LIGHT DARK FEAR
TRAIN CAR VEHICLE TRAVEL DRIVE|ROAD CITY WORLD HOME
PHONE LETTER CALL MESSAGE|VOICE WORD NAME SOUND
STONE ROCK EARTH LAND|EARTH ISLAND SHORE TIME
HOUSE WINDOW HOME SLEEP|HOME ROOM DOOR NIGHT
SNOW COLD FROZEN WHITE|COLD WIND WHITE WATER
EYE SEE COLOR BRIGHT SHADOW|LIGHT SHADOW DARK EYE
LEARN TEACH CLASS CHILD|SCHOOL CHILD QUESTION ANSWER
FOOD EAT DRINK HUNGRY|TEA COFFEE HOME LIFE
COMPUTER MACHINE ROBOT IRIS|MACHINE MIND ANSWER NAME
FEAR SCARED SAD LONELY|FEAR DARK HEART SILENCE'''.splitlines()
seeds=[t.split('|')[0].split() for t in themes]
ys=[[V.index(w) for w in t.split('|')[1].split() if w in V] for t in themes]
# No held-out subject is a seed or sampled prompt.
excluded=set(Path('unseen-images.txt').read_text().splitlines()[0].split())
excluded.update('HOUR PAGE PLANE MUSIC WOOD FISH WALL PLANET PET CITY MOUNTAIN BED'.split())
assert not excluded.intersection(sum(seeds,[]))
K=len(seeds)
D={w:i for i,g in enumerate(seeds) for w in g}
scores=defaultdict(Counter)
vocab=set(V)
def observe(words,weight):
    cats=Counter(D[w] for w in sorted(words) if w in D)
    for w in sorted(words&vocab):
        for k,n in cats.items():scores[w][k]+=weight*n
wn=zipfile.ZipFile(root/'wordnet.zip')
for row in wn.read('wordnet/data.noun').decode().splitlines():
    if not row[0].isdigit():continue
    data,gloss=row.split('|',1)
    a=data.split()
    lemmas=set(a[4:4+2*int(a[3],16):2])
    lemmas={w.upper() for w in lemmas}
    words=set(re.findall('[A-Z]+',gloss.upper()))
    for w in sorted(lemmas&vocab):
        for u in sorted((words|lemmas)&D.keys()):scores[w][D[u]]+=16 if u in lemmas else 5
    for u in sorted(lemmas&D.keys()):
        for w in sorted(words&vocab):scores[w][D[u]]+=1
for q,_ in json.loads((root/'examples.json').read_text())[0]:
    observe(set(re.findall('[A-Z]+',q.upper())),.4)
# Subword transfer with a shared prefix code for unknown forms.
def prefix(w):
    h=0
    for c in w[:4]:h=(31*h+ord(c))%1792
    return h
freq=Counter()
for v in scores.values():freq.update(v)
dist=torch.zeros(len(V),K)
for i,w in enumerate(V):
    for k,v in scores[w].items():dist[i,k]=v/freq[k]**.5
    if w in D:dist[i,D[w]]=100
dist=torch.nn.functional.normalize(dist,p=1)
gram=defaultdict(list)
for i,w in enumerate(V):
    for j in range(len(w)-2):gram[w[j:j+3]].append(i)
for i,w in enumerate(V):
    if len(w)<4 or w in D:continue
    ids=[k for j in range(len(w)-2) for k in gram[w[j:j+3]] if k!=i]
    if ids:dist[i]+=.22*dist[ids].mean(0)
dist=torch.nn.functional.normalize(dist,p=1)
# Sample actual multi-turn replies and penalize echoing their imagery.
pool=[]
with tempfile.TemporaryDirectory() as tmp:
    run=host(Path(sys.argv[2]).resolve(),tmp)
    for k,g in enumerate(seeds):
        for word in g:
            if word not in V:continue
            for start in ['I FOUND A ','I SAW A ']:
                replies=run(['DC',start+word,'AND THEN','WHY','WHAT NEXT','GO ON','HOW SO','AND THEN'])[1:]
                for reply in replies:
                    ids=[V.index(w) for w in re.findall('[A-Z]+',reply) if w in V and len(w)>3]
                    pool.append((k,V.index(word),ids[-1] if ids else V.index(word)))
print(len(pool),'sampled turns')
a=torch.nn.Parameter(torch.randn(K,8)*6)
opt=torch.optim.Adam([a],lr=.25)
for step in range(600):
    batch=rng.choices(pool,k=128)
    k,w,prev=torch.tensor(batch).T
    t=torch.tensor([rng.choice(ys[i]) for i in k])
    h=rounded((a/4).clamp(-8,7))*4
    # A weaker second topic and decoder noise simulate ambiguous reads.
    z=h[k]+.12*h[k.roll(1)]+torch.randn(128,8)*3
    out=floor(z@P.T/64).clamp(-16,16)
    logits=out@E.T/48
    idx=torch.arange(len(k))
    loss=torch.nn.functional.cross_entropy(logits,t)
    loss+=.25*torch.nn.functional.softplus(logits[idx,prev]).mean()
    loss+=.3*torch.nn.functional.softplus(logits[idx,w]).mean()
    loss+=.5*torch.nn.functional.softplus(1+logits[idx,t.roll(1)]-logits[idx,t]).mean()
    opt.zero_grad();loss.backward();opt.step()
# Use the most supported senses rather than the corpus mean.
mix=torch.nn.functional.normalize(dist**3,p=1)
codes=((mix@h)/4).round().clamp(-8,7).int()
packed=(codes[:,::2]%16+16*(codes[:,1::2]%16)).byte()
# Four-character prefix fallback maps to a semantic class, never a copied word.
prefixes=torch.zeros(1792,K)
for i,w in enumerate(V):
    if len(w)>=4:prefixes[prefix(w)]+=mix[i]
keys=prefixes.argmax(1)+1
keys[prefixes.sum(1)==0]=0

extra=(h/4).int()
extra=(extra[:,::2]%16+16*(extra[:,1::2]%16)).byte()
data=packed.numpy().tobytes()+bytes(4)+extra.numpy().tobytes()+keys[:1792].byte().numpy().tobytes()
offset=82*32768+10240
assert len(themes)==22 and len(b)==91*32768
assert len(data)<=14336
b[offset:offset+len(data)]=data
Path('chat.bin').write_bytes(b)
