"""Distil a synthetic dialogue teacher into integer trigram scores."""
import random
from pathlib import Path

def features(text):
    a=b=32
    for c in text:
        v=ord(c) if c.isalpha() else 32
        yield ((a*31+b)*31+v)%512
        a,b=b,v

def conversations():
    rng=random.Random(121)
    for _ in range(3000):
        old,new=rng.sample('BOOK HORSE BOAT DAY DOG CAT CLOCK HOUSE LAMP FLOWER'.split(),2)
        turns=[('I FOUND A '+old,1),('CAN YOU SEE IT',2),
               ('WHAT DID YOU MEAN',1),('NO IT WAS A '+new,3),
               ('WHERE DID IT GO',2),('TELL ME ABOUT THE SEA',1),
               ('BACK TO THE '+new,2),('WHAT DID YOU SAY',1),
               ('I SAW THE '+old,1),('WHERE IS THAT',2),
               ('NOT THAT THE '+new,3),('WHAT ABOUT IT',2)]
        for q,t in turns[:rng.randint(4,12)]:
            yield q,t
        for i,group in enumerate([
            'WHY|WHAT WAS THERE|WHAT DID YOU HEAR|WHAT WAS THAT SOUND|WHAT DO YOU MEAN|WHO WAS THERE|MORE|GO ON|TELL ME MORE|WHAT DID YOU DREAM|WHAT DID YOU SEE',
            'IS IT HERE|DO YOU REMEMBER IT|WHAT WAS IT|WHERE HAS IT GONE|WHAT ABOUT THEM|DID YOU SEE IT|WHAT DID I SAY|WHERE ARE THEY|WHAT WAS HIS NAME',
            'NO I SAID |ACTUALLY A |I MEANT |NO IT IS A |NO I MEANT |NOT A |INSTEAD I SAW A ']):
            q=rng.choice(group.split('|'))
            yield q+(new if i==2 else ''),i+1

def teach(baseline):
    """Offline GRU sees prior IRIS replies. The student only sees the current line."""
    import torch
    from torch import nn
    from memory_bench import host
    import tempfile
    torch.manual_seed(27)
    torch.set_num_threads(3)
    dialogues=[]
    for q,label in conversations():
        if q.startswith("I FOUND A "):
            dialogues.append([])
        dialogues[-1].append((q,label))
    with tempfile.TemporaryDirectory() as tmp:
        run=host(baseline.resolve(),tmp)
        samples={}
        for turns in dialogues[:100]:
            replies=run(['DC']+[q for q,_ in turns])[1:]
            for (q,_),r in zip(turns,replies):
                samples.setdefault(q,[]).append(r)
    rng=random.Random(987)
    x=torch.zeros(len(dialogues),15,1024)
    y=torch.full((len(dialogues),15),-100,dtype=torch.long)
    def bag(q):
        return torch.bincount(torch.tensor(list(features(q)),dtype=torch.long),minlength=512)
    for i,turns in enumerate(dialogues):
        last=''
        for j,(q,label) in enumerate(turns):
            x[i,j,:512]=bag(q)
            x[i,j,512:]=bag(last)
            y[i,j]=label-1
            last=rng.choice(samples.get(q,['']))
    encoder=nn.GRU(1024,48,batch_first=True)
    head=nn.Linear(48,3)
    opt=torch.optim.Adam(list(encoder.parameters())+list(head.parameters()),lr=.008)
    for epoch in range(12):
        for idx in torch.randperm(len(x)).split(128):
            out=head(encoder(x[idx])[0])
            loss=nn.functional.cross_entropy(out.flatten(0,1),y[idx].flatten())
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            predicted=torch.cat([head(encoder(batch)[0]).argmax(-1) for batch in x.split(128)])
        errors=int(((predicted!=y)&(y!=-100)).sum())
        print('teacher',epoch,errors,flush=True)
        if errors==0:break
    for i,turns in enumerate(dialogues):
        for j,(q,_) in enumerate(turns):
            yield q,int(predicted[i,j])+1

def train(baseline):
    weights=[[0]*512 for _ in range(3)]
    for text,label in teach(baseline):
        f=list(features(text))
        scores=[sum(w[k] for k in f) for w in weights]
        best=max(range(3),key=scores.__getitem__)
        if best!=label-1:
            for k in f:
                weights[label-1][k]+=1
                weights[best][k]-=1
    assert max(abs(v) for w in weights for v in w)<128
    return weights

if __name__=='__main__':
    import sys
    Path(sys.argv[2] if len(sys.argv)>2 else 'routes.inc').write_bytes(('static const signed char routes[3][512]={\n'+
        ''.join('{'+','.join(map(str,w))+'},\n' for w in train(Path(sys.argv[1])))+'};\n').encode())
