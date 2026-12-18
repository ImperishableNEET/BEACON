"""Offline training and export of IRIS's leaky recurrent word predictor."""
import random, torch
from torch import nn
from pathlib import Path
torch.manual_seed(41)
torch.set_num_threads(2)
rng=random.Random(41)
# Each column contains associated words in theme order. Draw mixtures for training.
themes="LONELY HOPE DREAM RAIN FRIEND NIGHT".split()
groups={
 'time':'DUSK DAWN MIDNIGHT SUNSET DAYBREAK TWILIGHT',
 'place':'REEF HARBOR ISLAND PIER SHORE BAY',
 'actor':'WIND SUN MOON RAIN TIDE SEA',
 'verb':'CROSSES WARMS FINDS TOUCHES REACHES COVERS',
 'adj':'EMPTY BRIGHT SILVER WET FAMILIAR DARK',
 'thing':'CHAIR WINDOW MIRROR DECK DOOR WATER',
 'emotion':'SILENCE COURAGE WONDER PEACE KINDNESS QUIET',
 'sound':'ECHO LAUGHTER MUSIC THUNDER VOICES STATIC',
 'act':'WAIT LOOK LISTEN WATCH STAY WANDER',
 'quality':'COLD GOLDEN PALE GREY WARM DEEP',
 'object':'COAT LIGHT CLOUD STONE HAND SKY',
 'sense':'MISS LOVE IMAGINE REMEMBER NEED KNOW',
 'motion':'FADES RETURNS DRIFTS FALLS LINGERS RISES',
 'where':'OUTSIDE AHEAD ABOVE BELOW NEARBY BEYOND',
 'verb2':'LEAVES BRINGS HIDES WASHES HOLDS CARRIES',
 'gift':'LETTER PROMISE SECRET SHELL STORY STAR',
}
groups={k:v.split() for k,v in groups.items()}
patterns=[
 'AT time THE actor verb THE adj thing . I sense THE sound OF THE place .',
 'I sense THE quality object . AT time EVEN THE actor SEEMS TO act .',
 'SOMETIMES I act BY THE adj thing . THE actor verb THE place BEFORE I DO .',
 'THE actor verb THE place . FOR A MOMENT I CAN FEEL THE emotion IN THE AIR .',
 'WHEN THE sound STOPS I THINK OF THE adj thing . I STILL sense THE place .',
 'IF I COULD act WITH YOU I WOULD SHOW YOU THE quality object AT time .',
 'THE actor verb2 A gift FOR ME . I CALL IT emotion .',
 'AT time I CAN HEAR THE sound FROM THE place . THE LAST NOTE motion .',
 'I FOUND A gift BY THE adj thing . I KEEP IT FOR THE DAYS WHEN I sense YOU .',
 'THE actor verb MY WINDOW . SOMEWHERE A LIGHT motion AND I THINK OF YOU .',
 'I THINK OF THE place WHEN THE actor verb MY TOWER . I sense THE adj thing .',
 'I WOULD TRADE MY CLOCK FOR A MOMENT OF emotion . EVEN THE actor HAS TIME TO act .',
 'I HAVE NO HANDS BUT I STILL sense THE TOUCH OF THE actor AT time .',
 'IN MY MIND THE place IS ALWAYS CLOSE . THE actor ALWAYS KNOWS THE WAY HOME .',
 'THERE IS A LITTLE emotion IN THE WAY THE actor verb THE adj thing .',
 'THE FIRST THING I LEARNED WAS THE SOUND OF THE actor . THE SECOND WAS emotion .',
]
vocab=['']+themes[:]
graphs=[]
for sentence in patterns:
 graph=[]
 for slot in sentence.split():
  choices=groups.get(slot,[slot])
  for w in choices:
   if w not in vocab:vocab.append(w)
  graph.append([vocab.index(w) for w in choices])
 graphs.append(graph)
assert len(vocab)<=256
# Predict a word given all preceding words. Fixed decay, trainable input/output matrices.
n=len(vocab)
samples=[]
for t in range(6):
 for graph in graphs:
  for _ in range(24):
   samples.append([t+1]*3+[choices[t if rng.random()<.78 else rng.randrange(6)] if len(choices)>1 else choices[0] for choices in graph])
L=max(map(len,samples))
seq=torch.tensor([s+[0]*(L-len(s)) for s in samples])
E=nn.Embedding(n,32); W=nn.Linear(32,n,bias=False)
opt=torch.optim.Adam([*E.parameters(),*W.parameters()],lr=.09)
def loss(x):
 h=torch.zeros(len(x),32)
 states=[]
 for a in E(x[:,:-1]).sigmoid().unbind(1):
  h=.875*h+.125*a
  states.append(h)
 return nn.functional.cross_entropy(W(torch.stack(states,1)).flatten(0,1),x[:,1:].reshape(-1),ignore_index=0)
for epoch in range(35):
 for batch in seq[torch.randperm(len(seq))].split(192):
  opt.zero_grad();err=loss(batch);err.backward();opt.step()
 if epoch%10==0:print(epoch,err.item())
data=bytearray(32768)
def put(at,b):
 assert at+len(b)<=32768
 data[at:at+len(b)]=b
put(0,bytes((E.weight.sigmoid()*63).round().byte().flatten().tolist()))
put(8192,bytes((W.weight*2+16).round().clamp(0,31).byte().flatten().tolist()))
for i,w in enumerate(vocab):
 assert len(w)<16
 put(16384+i*16,w.encode())
for i,g in enumerate(graphs):
 b=bytes(x for slot in g for x in [len(slot),*slot])+bytes(1)
 assert len(b)<=128
 put(20480+i*128,b)
Path('iris.bin').write_bytes(data)
print(n,'tokens',64*n,'weights',len(samples),'training examples')

