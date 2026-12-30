"""Rule-free scoring. No candidate list, sampling, lexical bonuses or grammar."""
from train_recurrent import *
from joint_model import Joint,segments
from itertools import combinations
from test_listener import probe
import tempfile
from benchmark_rows import data,scope
order=list(range(len(data)))
random.Random(15).shuffle(order)
wrong=[]
for i,(f,s) in enumerate(data):
    j=order[i]
    while data[j][0]==f:j=(j+1)%len(data)
    wrong.append((data[j][0],s))

# Additional evaluation, disjoint from the original word-only benchmark.
known={tuple(w) for _,w in train}
extra=[]
for prompt,words in test:
    key=tuple(words)
    if key in known or ' '.join(words) in scope['originals']:continue
    if all(ids.get(w,N)<3072 for w in words):continue
    item=article(prompt,words)
    if len(item[1])<=33:
        known.add(key)
        extra.append(item)

def encode_batch(rows):
    q,y=tensors(rows)
    assert max(len(s) for f,s in rows)<=33
    g=torch.tensor([segments(f,net.aligned) for f,s in rows],device=device)
    return q,g,y

def score(rows,previous=None):
    q,g,y=encode_batch(rows)
    memory=None
    if previous:
        pq,pg,py=encode_batch(previous)
        _,states,base=net(pq,pg,py[:,:-1])
        old=states[torch.arange(len(rows)),(py!=N).sum(1)-2]
        trace=base//(4 if net.aligned else 8)
        if routed:
            weights=torch.tensor([int(x) for x in re.findall(r'-?\d+',Path('routes.inc').read_text().split('=',1)[1])],device=device).view(3,512)
            scores=(weights[:,q%512]*(q!=8192)).sum(2).T
            allowed=[]
            for f,_ in rows:
                a=b=32
                text=''
                for v in f:
                    c=(v-(31*a+b)*31)&8191
                    text+=chr(c)
                    a,b=b,c
                allowed.append(bool(set(text.split()) & {'IT','THEM','THEY','MEANT','THERE','ACTUALLY'}))
            route=torch.where(torch.tensor(allowed,device=device),scores.argmax(1),0)[:,None]
            old=torch.where(route==1,0,old)
            trace=torch.where(route>0,base//8,trace)
        memory=(old,trace)
    h=net(q,g,y[:,:-1],memory)[0]
    target=y[:,1:]
    valid=target!=N
    logits=net.scores(h[valid])
    loss=F.cross_entropy(logits,target[valid],reduction='none')
    return (torch.zeros_like(target,dtype=loss.dtype).masked_scatter(valid,loss).sum(1),
            len(loss),int((logits.argmax(1)==target[valid]).sum()))

def row(p,r):
    assert len(p)<=28
    return article(p,re.findall("[A-Z']+|[.,?]",r))
def probes():
    for a,b in combinations('KING DOCTOR ROBOT SAILOR HORSE WOLF FISH BEAR GHOST MAN WOMAN MOUSE'.split(),2):
        for v in ['HEARS','FINDS','KNOWS']:
            yield 'roles',[(row(f'THE {x} {v} THE {y}',f'THE {x} IS NEAR THE {y}.'),None) for x,y in [(a,b),(b,a)]]
        for kind,p,q in [('history','I SAW THE @','WHERE IS IT'),('answer','ARE YOU AWAKE','WHAT WAS THERE'),
                         ('correction','I SAW THE #','NO I MEANT THE @'),('switch','I SAW THE #','LET US TALK ABOUT THE @')]:
            yield kind,[(row(q.replace('@',x),f'THE {x}.'),row(p.replace('@',x).replace('#',y),
                'THERE WAS A '+(x if kind in ['answer','history'] else y)+'.')) for x,y in [(a,b),(b,a)]]
    for x in 'KING DOCTOR ROBOT SAILOR HORSE WOLF FISH BEAR GHOST MAN WOMAN MOUSE'.split():
        for v in ['MISS','LOVE','REMEMBER','NEED']:
            yield 'negation',[(row(f'I {v} THE {x}','YOU STILL THINK OF THEM.'),None),
                (row(f'I DO NOT {v} THE {x}','IT IS QUIET NOW.'),None)]

@torch.no_grad()
def parity(folder):
    prompts=Path('dream-prompts.txt').read_text().splitlines()+[
        'WHEN WILL THE TIDE COME BACK','A B C D E F G H I J K L M N',
        'NO','HELLO','ABCDEFGHIJKLMNOPQRSTUVWXYZAB','THE CAT BIT THE BAT']
    with tempfile.TemporaryDirectory() as tmp:
        host=probe(folder.resolve(),Path(tmp),'order')(prompts)
    q,g,_=encode_batch([row(p,'THE') for p in prompts])
    h=net(q,g,torch.tensor([[1,25]]*len(prompts),device=device))[0]
    scores=(net.scores(h[:,1])*128).int().cpu()
    assert torch.equal(scores[:,:3072],torch.tensor(host)[:,32:]),'C score mismatch'

@torch.no_grad()
def report():
    a,n,hits=score(data)
    b=score(wrong)[0]
    print(len(data),n,hits,round(float(a.sum()/n),5),round(float(b.sum()/n),5),int((a<b).sum()),int((a==b).sum()))
    token_count=correct=0
    total=0.
    for start in range(0,len(extra),256):
        losses,size,hits=score(extra[start:start+256])
        token_count+=size
        total+=float(losses.sum())
        correct+=hits
    if extra:print('additional',len(extra),token_count,correct,round(total/token_count,5))
    # Greedy free running, independent cold starts. Keep even malformed tokens.
    cases=[line.split('\t') for line in Path('deep-eval.tsv').read_text().splitlines()]
    q,g,_=encode_batch([row(prompt,'THE') for prompt,_ in cases])
    seq=torch.ones(len(cases),1,dtype=torch.long,device=device)
    for step in range(18):
        logits=net.scores(net(q,g,seq)[0][:,-1])
        seq=torch.cat([seq,logits.argmax(1,keepdim=True)],dim=1)
    answers=[' '.join(vocab[t] for t in tokens).split('<END>')[0].strip().replace(' +','') for tokens in seq[:,1:].tolist()]
    print('greedy',len(set(answers)),sum(bool(re.search(r'\b(?:'+pat+r')S?\b',r)) for (_,pat),r in zip(cases,answers)),len(cases),answers[:3])
    groups=defaultdict(list)
    for kind,pair in probes():groups[kind].extend(pair)
    for kind,items in groups.items():
        rows,prev=zip(*items)
        swap=[(rows[i^1][0],s) for i,(f,s) in enumerate(rows)]
        history=[prev[i^1] for i in range(len(prev))] if prev[0] else None
        gap=(score(swap,history)[0]-score(rows,prev if history else None)[0]).reshape(-1,2).sum(1)
        print(kind,int((gap>0).sum()),int((gap==0).sum()),len(gap),end=' / ')
    print(flush=True)
for path in [ROOT/'undertow.bin']+([Path(p) for p in sys.argv[2:]] or [Path('chat.bin')]):
    routed=path.resolve()==Path('chat.bin').resolve()
    print(path,end=' ')
    net=Joint(bytearray(path.read_bytes())).to(device)
    if (path.parent/'listener.h').exists() and path.name=='chat.bin':
        parity(path.parent)
    report()
