"""Train the on-cartridge neural 4-word-context decoder.
The deployed format contains no sentence records or dialogue strings."""
from collections import defaultdict
import torch, re, random
from pathlib import Path
torch.set_num_threads(4)
torch.manual_seed(112)
random.seed(412)
v=['<END>','<BEGIN>','@','.', '?',',']
contexts=[]
aliases={}
examples=[]
originals=set()
corpus=defaultdict(list)
edges=defaultdict(set)
def word(w):
 if w not in v:v.append(w)
 return v.index(w)
def put(key,lines):
 if key not in contexts:contexts.append(key)
 c=contexts.index(key)
 corpus[c].extend(lines)
variants=[s.split('|') for s in Path('variants.txt').read_text().splitlines()]
aug=random.Random(293)
def sequence(c,line,mode):
  encode(c,line,mode)
  # Sample single paraphrases. Joint substitutions are left to generalization.
  eligible=[v for v in variants if re.search(r'\b'+re.escape(v[0])+r'(?![A-Z])',line)]
  for group in aug.sample(eligible,min(4,len(eligible))):
   changed=re.sub(r'\b'+re.escape(group[0])+r'(?![A-Z])',aug.choice(group[1:]),line,count=1)
   if len(changed)<=103:encode(c,changed,mode)
def encode(c,line,mode):
  originals.add(line.strip())
  hist=[1]*4
  for w in re.findall("[A-Z0-9']+|[.,?@]",line)+['<END>']:
   t=word(w)
   edges[hist[0]].add(t)
   examples.append([c,mode,*hist,t])
   hist=[t]+hist[:-1]
for s in Path('dialogues.txt').read_text().upper().splitlines():
 if not s:continue
 if s.startswith("KEEPER|"):continue  # Fitted separately after the base vocabulary is frozen.
 raw,*lines=s.split('|')
 keys=raw.split()
 for k in keys:aliases[k]=keys[0]
 put(keys[0],lines)
# Reuse the original human-readable conversation material as training examples.
for s in Path('talk.txt').read_text().upper().splitlines():
 if not s:continue
 raw,a,b=s.split('|')
 keys=[w for w in raw.split(',') if w.isalpha()]
 if not keys:continue
 k=aliases.get(keys[0],keys[0])
 for w in keys:aliases.setdefault(w,k)
 if k not in contexts:put(k,[a,b])
# All output words are scored during training. The cartridge prunes unseen transitions.
for c,lines in corpus.items():
 statements=[];questions=[]
 for line in lines:
  sequence(c,line,0)
  for part in re.findall(r"[^.?]+[.?]",line):
   part=part.strip()
   if len(part.split())<4:continue
   if part.endswith("?"):questions.append(part)
   else:statements.append(part)
 for part in statements or lines:sequence(c,part,1)
 for part in questions or lines:sequence(c,part,2)
 # Learn turns with two sentences, without storing the combinations in the cartridge.
 if questions and statements:
  for i in range(min(6,len(statements)*len(questions))):
   a=random.choice(statements);b=random.choice(questions)
   if len(a+b)<94:sequence(c,a+" "+b,0)
import json
from collections import Counter
local=examples[:]
train,test,freq=json.loads(Path("examples.json").read_text())
for w,_ in freq:
 if len(v)>=3072:break
 if 0<len(w)<23:word(w)
known=set(v)
def prepare(rows):
 for prompt,words in rows:
  if not set(words)<=known:continue
  c=contexts.index(aliases["UNKNOWN"])
  for w in re.findall("[A-Z]+",prompt):
   if w in aliases:c=contexts.index(aliases[w])
  yield c," ".join(words)
for c,line in prepare(train):encode(c,line,0)
external=len(examples)-len(local)
print("external",external,flush=True)
counts=defaultdict(Counter)
for c,m,a,b,d,e,t in examples:counts[a][t]+=1
for c,m,a,b,d,e,t in local:counts[a][t]+=100
edges={i:set(t for t,_ in counts[i].most_common(127)) for i in range(len(v))}
n=len(v);D=128
print(n,len(contexts),len(examples),max(map(len,edges.values())),flush=True)
assert n<=3072 and len(contexts)<=256
A=torch.nn.Parameter(torch.zeros(3,D))
E=torch.nn.Parameter(torch.randn(len(contexts)+4*n,D)*.3)
W=torch.nn.Parameter(torch.randn(n,D)*.25)
x=torch.tensor(examples)
ids=x[:,[0,2,3,4,5]]+torch.tensor([0]+[len(contexts)+j*n for j in range(4)])
opt=torch.optim.AdamW([A,E,W],lr=.038)
def quant(x,scale,lim):
 z=x.clamp(-lim,lim)
 return z+(torch.round(z*scale)/scale-z).detach()
def hidden(ix):
 z=E[ids[ix]]
 return quant((quant(z[:,0]+A[x[ix,1]],8,3)+quant(z[:,1:],8,3).sum(1)).clamp(0,3.75),4,3.75)
for epoch in range(19):
 if epoch==5:opt.param_groups[0]["lr"]=.02
 if epoch==15:opt.param_groups[0]["lr"]=.007
 for ix in torch.randperm(len(x) if epoch<5 else len(local)).split(1024):
  h=hidden(ix)
  choices,targets=torch.unique(torch.cat([x[ix,-1],torch.randint(n,(320,))]),return_inverse=True)
  loss=torch.nn.functional.cross_entropy(h@quant(W[choices],8,1.875).T,targets[:len(ix)])
  opt.zero_grad();loss.backward();opt.step()
 print(epoch,loss.item(),flush=True)
with torch.no_grad():
 held=[];overlap=0
 for c,line in prepare(test):
  if line in originals:overlap+=1;continue
  hist=[1]*4
  for w in line.split()+["<END>"]:
   t=v.index(w);held.append([c,*hist,t]);hist=[t]+hist[:-1]
 y=torch.tensor(held)
 z=E[y[:,:5]+torch.tensor([0]+[len(contexts)+j*n for j in range(4)])]
 h=quant((quant(z[:,0]+A[0],8,3)+quant(z[:,1:],8,3).sum(1)).clamp(0,3.75),4,3.75)
 pred=(h@quant(W,8,1.875).T).argmax(1)
 print("held",len(y),"excluded",overlap,"accuracy",(pred==y[:,-1]).float().mean().item(),"constant",(y[:,-1]==x[:,-1].mode().values).float().mean().item())
# $E8..FB history and output, $FC prompt, $FD strings, $FE adjacency, $FF hash.
data=bytearray(91*32768)
def write(a,b):
 assert a+len(b)<=len(data)
 data[a:a+len(b)]=b
def matrix(bank,x,offset):
 write(bank*32768,bytes((x.detach()*8).round().clamp(-offset+1,offset-1).add(offset).byte().flatten().tolist()))
for j,t in enumerate(E[len(contexts):].split(n)):matrix(12*j,t,25)
matrix(48,W,16);assert len(contexts)<128
for j,offset in enumerate([0,128,256]):
 start=60*32768+offset*128
 row=E[:len(contexts)]+A[j]
 if j==2:start=89*32768
 write(start,bytes((row.detach()*8).round().clamp(-24,24).add(25).byte().flatten().tolist()))
for i,w in enumerate(v):
 assert len(w)<24
 write((61+i//1024)*32768+(i%1024)*24,w.encode())
def pair(i):return i.to_bytes(2,'little')
for i in range(n):
 b=bytes([len(edges[i])])+b''.join(pair(t) for t in sorted(edges[i]))
 write(64*32768+i*256,b)
# Bank 88 available for extensions.
# Open-addressed alias table, 1024 slots.
for k,t in aliases.items():
 h=0
 for c in k.encode():h=(31*h+c)&1023
 while data[90*32768+h*24]:h=(h+1)&1023
 assert len(k)<23
 write(90*32768+h*24,k.encode().ljust(23,b'\0')+bytes([contexts.index(t)+1]))
for i,s in enumerate(Path('stories.txt').read_text().splitlines()):
 assert len(s)<126
 write(90*32768+24576+128*i,s.encode())
from fit_keeper import fit
fit(data,len(contexts),v)
Path('chat.bin').write_bytes(data)
Path('chat_ids.h').write_text(''.join('#define CHAT_'+k+' '+str(contexts.index(k)+1)+'\n' for k in ['UNKNOWN','QUESTION','OPINION','MORE','JOBLESS','IDENTITY','JET']))
print('weights',E.numel()+W.numel()+A.numel(),'aliases',len(aliases),'edges',sum(map(len,edges.values())))

Path('training-lines.txt').write_text('\n'.join(sorted(originals))+'\n')
