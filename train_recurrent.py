"""Train an integer recurrent language model and pack both decoders in 4 MiB."""
from pathlib import Path
from collections import Counter, defaultdict
import json, random, re, sys
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
B = 32768
N = 4096
torch.manual_seed(193)
random.seed(193)
torch.set_num_threads(4)
device = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.backends.cuda.matmul.allow_tf32 = True
base = (ROOT/'pre-neural-chat.bin').read_bytes()
assert len(base)==91*B
vocab = []
for i in range(3072):
    a = (61+i//1024)*B+i%1024*24
    vocab.append(base[a:a+24].rstrip(b'\0').decode())
ids = dict(zip(vocab, range(len(vocab))))
train, test, _ = json.loads((ROOT/'examples.json').read_text())
# Greedy pieces for out-of-vocabulary words. '+' means no preceding space.
counts = Counter()
letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
for _, words in train:
    for w in words:
        if w in ids: continue
        for j in range(len(w)):
            for k in range(2, min(8,len(w)-j)+1):
                counts[('+' if j else '')+w[j:j+k]] += k-1
for w in list(letters)+['+'+w for w in letters]+[w for w,_ in counts.most_common()]:
    if w not in ids:
        ids[w]=len(vocab)
        vocab.append(w)
    if len(vocab)==N:break

def encode(words):
    for w in words:
        if w in ids:
            yield ids[w]
            continue
        j=0
        while j<len(w):
            for size in range(min(8,len(w)-j),0,-1):
                part=('+' if j else '')+w[j:j+size]
                if part in ids:
                    yield ids[part]
                    j+=size
                    break
            else:raise ValueError(w)

def features(prompt):
    # Overlapping ordered character trigrams, including word boundaries.
    a=b=32
    result=[]
    for ch in prompt.upper()[:28]:
        c=ord(ch) if 'A'<=ch<='Z' else 32
        result.append(((a*31+b)*31+c)&8191)
        a,b=b,c
    return result

def article(prompt, words):
    return (features(prompt), [1,*encode(words),0])

local=[]
for row in Path('dialogues.txt').read_text().upper().splitlines():
    keys,*lines=row.split('|')
    if keys=='KEEPER':continue
    for text in lines:
        for key in keys.split()[:5]:
            local.append(article(key,re.findall("[A-Z']+|[.,?@]",text)))
for row in Path('extra_dialogue.tsv').read_text().upper().splitlines():
    prompt,text=row.split('\t')
    local.extend([article(prompt,re.findall("[A-Z']+|[.,?@]",text))]*6)
external=[article(p,w) for p,w in train]
print('external',len(external),'local',len(local),'tokens',sum(len(y)-1 for _,y in external),flush=True)
# Train in short unrolled chunks. Padding has no gradient.
def tensors(rows):
    f=torch.full((len(rows),28),8192,dtype=torch.long)
    y=torch.full((len(rows),33),N,dtype=torch.long)
    for i,(q,seq) in enumerate(rows):
        f[i,:len(q)]=torch.tensor(q)
        y[i,:len(seq[:33])]=torch.tensor(seq[:33])
    return f.to(device),y.to(device)

def quant(z,limit=31):
    z=z.clamp(-limit,limit)
    return z+(z.round()-z).detach()

class Teacher(nn.Module):
    def __init__(self):
        super().__init__()
        self.input=nn.Embedding(N+1,128)
        self.prompt=nn.Embedding(8193,192,padding_idx=8192)
        self.cell=nn.GRU(128,192,batch_first=True)
        self.out=nn.Linear(192,N)
    def forward(self,q,x,mask):
        init=torch.tanh(self.prompt(q).sum(1)/4)
        h,_=self.cell(self.input(x),init[None].contiguous())
        return self.out(h[mask])

class Student(nn.Module):
    def __init__(self):
        super().__init__()
        self.input=nn.Embedding(N+1,32)
        self.prompt=nn.Embedding(8193,32,padding_idx=8192)
        self.out=nn.Parameter(torch.randn(N,32)*2)
    def forward(self,q,x,mask):
        p=quant(self.prompt(q),15).sum(1)/8
        p=quant(p,24)
        e=quant(self.input(x))
        state=torch.zeros_like(e[:,0,16:])
        sequence=[]
        for word in e.unbind(1):
            state=quant((state+word[:,16:])/2)
            sequence.append(torch.cat((word[:,:16],state),1))
        z=torch.stack(sequence,1)+p[:,None]
        h=quant(z,63)[mask]
        return h@quant(self.out).T/32

def fit(model,epochs,lr,teacher=None):
    optimizer=torch.optim.AdamW(model.parameters(),lr=lr,weight_decay=.0005)
    for epoch in range(epochs):
        total=correct=count=0
        if epoch==epochs-2:optimizer.param_groups[0]['lr']*=.3
        perm=torch.randperm(len(qs),device=device)
        for ix in perm.split(192):
            q=qs[ix]
            y=ys[ix]
            x=y[:,:-1]
            mask=y[:,1:]!=N
            target=y[:,1:][mask]
            logits=model(q,x,mask)
            loss=F.cross_entropy(logits,target)
            if teacher is not None:
                with torch.no_grad():
                    soft=F.softmax(teacher(q,x,mask)/1.35,-1)
                loss=.65*loss+.35*1.35**2*F.cross_entropy(logits/1.35,soft)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),1.)
            optimizer.step()
            correct+=(logits.argmax(1)==target).sum().detach()
            count+=target.numel()
        print(type(model).__name__,epoch+1,round(correct.item()/count,4),flush=True)

if __name__=='__main__':
    qs,ys=tensors(external+local*3)
    teacher=Teacher().to(device)
    fit(teacher,5,.004)
    teacher.eval()
    student=Student().to(device)
    fit(student,10,.15,teacher)
    torch.save(student.state_dict(),ROOT/'iris-student.pt')
