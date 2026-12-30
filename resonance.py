'''Train a small relevance scorer against Deep Chat's actual noun lists.'''
from pathlib import Path
import struct
import torch
from torch import nn

torch.manual_seed(136)
torch.set_num_threads(2)
B=32768
data=bytearray(Path('chat.bin').read_bytes())
vocab=[data[61*B+i//1024*B+i%1024*24:61*B+i//1024*B+i%1024*24+24].strip(bytes(1)).decode() for i in range(3072)]
# Base activation is bounded by 32 plus a memory contribution of at most 48.
output=torch.frombuffer(data,dtype=torch.int8,count=4096*32,offset=84*B).int().view(-1,32)
assert 80*output.abs().sum(1).max()+520<32768
codes=torch.frombuffer(data,dtype=torch.uint8,count=12288,offset=82*B+10240).int()
codes=(torch.stack((codes%16,codes//16),1).reshape(-1,8)+8)%16-8
themes=Path('undertones.py').read_text().split("'''")[3].splitlines()
lists=[]
for article in ['THE','YOUR','A','MY']:
    ptr=83*B+20480+3*vocab.index(article)
    offset=int.from_bytes(data[ptr:ptr+3],'little')-0xc00000-37*B
    assert data[offset:offset+2]==bytes([0,127])
    assert all(data[64*B+3*j:64*B+3*j+3]!=data[ptr:ptr+3] for j in range(4160))
    words=list(struct.unpack_from('<127H',data,offset+2))
    # Only edit private Deep lists, keeping order, size and RNG consumption.
    for old,new in [('FILE','COLD'),('FUNCTION','HEART'),('WEBSITE','WAVE'),('PROGRAM','LIGHT'),('ABILITIES','MORNING')]:
        if old in vocab and new in vocab and vocab.index(old) in words and vocab.index(new) not in words:
            words[words.index(vocab.index(old))]=vocab.index(new)
    struct.pack_into('<127H',data,offset+2,*words)
    lists.append(words)
rows=[]
for line in themes:
    roots,images=line.split('|')
    for w in roots.split():
        if w not in vocab:continue
        key=vocab.index(w)
        for words in lists:
            candidates=[i for i in words if 5<i<3072 and i!=key]
            for target in images.split():
                if target in vocab and vocab.index(target) in candidates:
                    rows.append((key,vocab.index(target),candidates))
# Contrast in-theme choices with competing words, including two prior images.
batch=[]
import random
rng=random.Random(136)
for _ in range(8192):
    key,pos,choices=rng.choice(rows)
    prev,older,neg=rng.choices(choices,k=3)
    if neg!=pos:batch.append([key,pos,neg,prev,older])
key,pos,neg,prev,older=torch.tensor(batch).T
query=4*codes[key]-codes[prev]-(codes[older]//2)
def feature(ids):
    return ((query*codes[ids]).sum(1)//16).clamp(-32,95).float()/32
x=torch.stack((feature(pos),feature(neg)),1).unsqueeze(-1)
net=nn.Sequential(nn.Linear(1,8),nn.ReLU(),nn.Linear(8,1))
opt=torch.optim.Adam(net.parameters(),lr=.035)
for step in range(240):
    a,b=net(x).squeeze(-1).unbind(1)
    loss=nn.functional.softplus(b-a).mean()+.018*(a.square()+b.square()).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
with torch.no_grad():
    scores=net(torch.arange(-32,96).float()[:,None]/32).flatten()
    table=((scores-scores[32])*132).clamp(-96,480).round().int().tolist()
print(len(rows),table[::16])
Path('resonance.inc').write_bytes((','.join(map(str,table))+chr(10)).encode())
Path('chat.bin').write_bytes(data)
