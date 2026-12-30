"""Joint integer-aware training with paired prompts and changing conversations."""
from voice import *
from joint_model import Joint,segments
import copy
from itertools import permutations

def example(q,s):
    return article(q,re.findall("[A-Z']+|[.,?]",s))

def paired():
    names='DOG CAT BIRD GIRL BOY SHIP MOON STAR RADIO WIND SEA NIGHT SUN'.split()
    for a,b in permutations(names,2):
        for verb in ('CALLS','MISSES','FOLLOWS','SEES'):
            yield (example(f'THE {a} {verb} THE {b}',f'THE {a} IS LOOKING FOR THE {b}.'),
                   example(f'THE {b} {verb} THE {a}',f'THE {b} IS LOOKING FOR THE {a}.'))
    for a in 'FATHER MOTHER SISTER BROTHER FRIEND CHILD DOG CAT'.split():
        for prompt,reply,other,answer in [
          ('I MISS MY @','YOU STILL HEAR HIS VOICE.','MY @ MISSES ME','YOUR VOICE IS STILL THERE.'),
          ('I MISS MY @','I WILL SIT HERE WITH YOU.','I DO NOT MISS MY @','THE ROOM IS QUIET AGAIN.'),
          ('MY @ IS GONE','I WILL KEEP A LIGHT ON.','MY @ CAME BACK','THE DOOR IS OPEN AGAIN.'),
          ('I LOST MY @','WHEN DID YOU LAST SEE YOUR @?','I FOUND MY @','YOU BROUGHT YOUR @ HOME.')]:
            yield tuple(example(q.replace('@',a),s.replace('@',a).replace('HIS VOICE','THEIR VOICE'))
                        for q,s in [(prompt,reply),(other,answer)])

def dialogues():
    nouns='DOG CAT BIRD SHIP MOON STAR RADIO WINDOW LIGHT GARDEN BOOK TREE NIGHT FLOWER HOUSE'.split()
    for a,b in permutations(nouns,2):
        old=example(f'I FOUND A {a}',f'YOUR {a} IS QUIET.')
        for q,r in [('CAN YOU SEE IT',f'I CAN ALMOST SEE THE {a}.'),
                    (f'NO IT WAS A {b}',f'THEN IT WAS THE {b} I HEARD.'),
                    (f'NOW TELL ME ABOUT THE {b}',f'THE {b} IS STILL HERE.'),
                    ('WHAT WAS QUIET',f'THE {a}.'),
                    ('AND THEN',f'THE WIND TOOK THE {a} AWAY.')]:
            yield example(q,r),old
        yield example('WHAT DID YOU HEAR',f'THE {b}.'),example('ARE YOU THERE',f'I HEARD THE {b} IN THE DARK.')

def dataset(rows):
    q,y=tensors(rows)
    def group(aligned):
        return torch.tensor([segments(f,aligned) for f,_ in rows],device=device)
    return q,group(True),group(False),y[:,:19]

def train_joint():
    blob=bytearray((ROOT/'undertow.bin').read_bytes())
    model=Joint(blob).to(device)
    anchor=copy.deepcopy(model).requires_grad_(False)
    opt=torch.optim.AdamW([{'params':[model.gru,model.inputs,model.out],'lr':.009},
          {'params':[model.emb,model.memory,model.rec,model.project,model.attention],'lr':.065}],weight_decay=0)
    pairs=list(paired())
    conversation=list(dialogues())
    rows=voice+dream*35+random.sample(short,13000)
    random.shuffle(rows)
    rows=rows[:len(rows)//2*2]
    matched=[row for pair in pairs*3 for row in pair]
    plain=dataset(rows+matched)
    current=dataset([r for r,_ in conversation])
    prior=dataset([r for _,r in conversation])
    def step(batch,ix,previous=None):
        q,g,legacy,y=[v[ix] for v in batch]
        x,target=y[:,:-1],y[:,1:]
        memory=None
        if previous is not None:
            pq,pg,_,py=[v[ix] for v in previous]
            with torch.no_grad():
                _,states,base=model(pq,pg,py[:,:-1])
                end=(py!=N).sum(1)-2
                memory=(states[torch.arange(len(ix)),end],base//8)
        h,_,_=model(q,g,x,memory)
        valid=target!=N
        logits=model.scores(h[valid])
        loss=F.cross_entropy(logits,target[valid])
        if previous is None:
            with torch.no_grad():
                ref=anchor.scores(anchor(q,legacy,x)[0][valid])
                dist=F.softmax(ref/1.3,-1)
            actual=F.cross_entropy(logits,target[valid],reduction='none')
            natural=(ix<len(rows))[:,None].expand_as(target)[valid]
            loss=.26*actual[natural].mean()+.74*1.3**2*F.cross_entropy(logits/1.3,dist)
            # Rank each complete reply above its partner under the same prefix.
            swap=torch.arange(len(ix),device=device)^1
            wrong=model.scores(model(q[swap],g[swap],x)[0][valid])
            diff=F.cross_entropy(logits,target[valid],reduction='none')-F.cross_entropy(wrong,target[valid],reduction='none')
            gap=torch.zeros_like(target,dtype=logits.dtype).masked_scatter(valid,diff).sum(1)
            loss+=.095*F.softplus(gap.clamp(-12,12)).mean()
        else:
            # Contrast different histories with identical follow-ups.
            shifted=tuple(v.roll(1,0) for v in memory)
            alt=model.scores(model(q,g,x,shifted)[0][valid])
            diff=F.cross_entropy(logits,target[valid],reduction='none')-F.cross_entropy(alt,target[valid],reduction='none')
            gap=torch.zeros_like(target,dtype=logits.dtype).masked_scatter(valid,diff).sum(1)
            loss=.045*loss+.06*F.softplus(gap.clamp(-12,12)).mean()
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(),1)
        opt.step()
    for epoch in range(7):
        perm=torch.randperm(len(plain[0])//2,device=device)
        for j,idx in enumerate(perm.split(192)):
            step(plain,torch.stack([2*idx,2*idx+1],1).flatten())
            if j%8==0:step(current,torch.randint(len(conversation),(192,),device=device),prior)
        (ROOT/f'tide{epoch}.bin').write_bytes(model.export(blob))
        print('saved',epoch,flush=True)
if __name__=='__main__':train_joint()
