"""Teacher-forced evaluation using exported bytes and cartridge candidate sets."""
from pathlib import Path
exec(Path('learn_chat.py').read_text().split('A=torch.nn.Parameter')[0])
b=torch.frombuffer(bytearray(Path('chat.bin').read_bytes()),dtype=torch.uint8).view(-1,128).int()
unseen=[];nlines=0;seen=set()
for c,line in prepare(test):
 if line in originals or line in seen:continue
 seen.add(line);nlines+=1
 hist=[1]*4
 for w in line.split()+['<END>']:
  t=v.index(w);unseen.append([c,*hist,t]);hist=[t]+hist[:-1]
y=torch.tensor(unseen)
h=((b[y[:,1:5]+torch.arange(4)*3072].sum(1)+b[60*256+y[:,0]]-124)//2).clamp(0,15)
scores=h.float()@b[48*256:60*256].float().T
mask=torch.zeros(n,n,dtype=torch.bool)
for j,ts in edges.items():mask[j,list(ts)]=True
pred=scores.masked_fill(~mask[y[:,1]],-1).argmax(1)
freq=defaultdict(Counter)
for c,m,a,b1,d,e,t in examples:freq[a][t]+=1
base=torch.tensor([(freq[int(j)].most_common(1) or [(0,0)])[0][0] for j in y[:,1]])
print('distinct held-out sentences',nlines,'of',len(test))
for sel in (y[:,-1]>=0,y[:,-1]>=6):
 print('tokens',sel.sum().item(),'neural',((pred==y[:,-1])&sel).sum().item(),'bigram',((base==y[:,-1])&sel).sum().item())

# Measure how often pruning makes the gold token impossible, then replace
# all prompt cues with UNKNOWN while holding the true output history fixed.
reachable = mask[y[:,1], y[:,-1]]
word_targets = y[:,-1] >= 6
print("reachable words", (reachable & word_targets).sum().item(), "of", word_targets.sum().item())
unknown = contexts.index("UNKNOWN")
history = b[y[:,1:5] + torch.arange(4)*3072].sum(1)
neutral = ((history + b[60*256 + unknown] - 124)//2).clamp(0,15)
neutral_scores = neutral.float() @ b[48*256:60*256].float().T
neutral_pred = neutral_scores.masked_fill(~mask[y[:,1]], -1).argmax(1)
print("UNKNOWN cue correct", (neutral_pred == y[:,-1]).sum().item(),
      "predictions changed", (neutral_pred != pred).sum().item())
