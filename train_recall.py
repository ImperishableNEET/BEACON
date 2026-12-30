"""Train a contextual teacher and distill action scores for episodic attention."""
import torch, random, json, sys, re, tempfile
from torch import nn
from pathlib import Path
from memory_bench import host
torch.manual_seed(322)
torch.set_num_threads(4)
rng=random.Random(132)
names='CLOCK GARDEN KEY HOUSE DOG CAT RING BOOK TREE LAMP TRAIN STONE FLOWER STAR BOAT WINDOW'.split()
writes=['I FOUND A|I PICKED UP A|I HAVE A','I HEARD A|I COULD HEAR A','I SAW A|I NOTICED A','I LOST A|I MISPLACED MY']
reads=['WHAT DID I FIND|WHAT HAD I FOUND|WHAT DID I PICK UP|WHAT WAS FOUND','WHAT WAS THAT SOUND|WHAT DID I HEAR|WHAT DID I HEAR BEFORE','WHAT DID I SEE|WHAT HAD I SEEN|WHAT DID I NOTICE','WHAT DID I LOSE|WHAT WAS LOST|WHAT DID I MISPLACE',
 'WHAT DID YOU SEE|WHAT DID YOU SAY BEFORE|WHAT WAS THERE|WHAT DID YOU DREAM OF|IN YOUR DREAM|WHAT DID YOU IMAGINE THEN|WHAT WAS THERE AGAIN|WHAT DID YOU HEAR|WHAT DID YOU MEAN',
 'WHERE DID IT GO|CAN YOU SEE IT|WHERE IS THAT NOW|IS IT NEAR|CAN YOU FIND IT|WHAT ABOUT IT|IS IT THERE|IS IT STILL HERE|WHERE HAS IT GONE']
# Parallel event contrasts and indirect requests
for i,(past,base) in enumerate(zip(['FOUND','HEARD','SAW','LOST'],['FIND','HEAR','SEE','LOSE'])):
    reads[i]+='|'+'|'.join(p+' WHAT I '+past for p in ['REMEMBER','TELL ME','SAY AGAIN','RECALL','I FORGOT','DO YOU KNOW','DO YOU RECALL','CAN YOU SAY','REMIND US'])
    reads[i]+='|WHAT I '+past+'|WHAT DID I '+base+' AGAIN|WHAT WAS IT I '+past+'|WHAT THING DID I '+base
    reads[4]+='|WHAT DID YOU '+base+'|REMEMBER WHAT YOU '+past
reads.append('AND THEN|THEN WHAT|WHY|HOW SO|GO ON|WHAT NEXT|MORE|TELL ME MORE|AND AFTER THAT|WHAT HAPPENS NEXT|WHY IS THAT|HOW COME|REALLY|AND NOW|WHAT ABOUT THAT|DOES IT STILL WORK|IS IT STILL THERE|DID IT STOP')
def bag(s):
    a=b=32
    result=torch.zeros(512)
    for ch in s[:28]:
        c=ord(ch) if 'A'<=ch<='Z' else 32
        result[((31*a+b)*31+c)%512]+=1
        a,b=b,c
    return result
def pick(s):return rng.choice(s.split('|'))
def episode():
    topics=list(range(4))
    rng.shuffle(topics)
    events=[]
    for k in topics:
        events.append((pick(writes[k])+' '+rng.choice(names),k+1))
        if rng.random()<.5:events.append((pick('NO IT WAS A|NO I MEANT THE|ACTUALLY A')+' '+rng.choice(names),11))
    for i in range(rng.randint(4,16)):
        k=rng.randrange(6)
        events.append((pick(reads[k]),k+5))
        if rng.random()<.42:
            for _ in range(rng.randint(1,3)):events.append((pick(reads[6]),12))
    return events
external=json.loads((Path(sys.argv[2])/'examples.json').read_text())[0]
with tempfile.TemporaryDirectory() as tmp:
    run=host(Path(sys.argv[1]).resolve(),tmp)
    pool={}
    for _ in range(20):
        sequence=episode()
        for (q,k),reply in zip(sequence,run(['DC']+[q for q,_ in sequence])[1:]):
            pool.setdefault(k,[]).append(reply)
n=900
x=torch.zeros(n,24,1024)
y=torch.full((n,24),-100,dtype=torch.long)
for i in range(n):
    prev=''
    turns=episode()
    for _ in range(2):turns.insert(rng.randrange(len(turns)),(rng.choice(external)[0],0))
    for j,(q,k) in enumerate(turns[:24]):
        x[i,j,:512]=bag(q)
        x[i,j,512:]=bag(prev)
        y[i,j]=k
        prev=rng.choice(pool[k]) if k else " ".join(rng.choice(external)[1])
teacher=nn.GRU(1024,64,batch_first=True)
head=nn.Linear(64,13)
opt=torch.optim.Adam([*teacher.parameters(),*head.parameters()],lr=.008)
for epoch in range(8):
    for ix in torch.randperm(n).split(64):
        z=head(teacher(x[ix])[0])
        loss=nn.functional.cross_entropy(z.flatten(0,1),y[ix].flatten())
        opt.zero_grad()
        loss.backward()
        opt.step()
with torch.no_grad():
    soft=torch.cat([head(teacher(t)[0]) for t in x.split(64)])[y>=0]
    target=.35*soft.softmax(1)+.65*nn.functional.one_hot(y[y>=0],13)
inputs=x[:,:,:512][y>=0]
student=nn.Linear(512,13)
opt=torch.optim.Adam(student.parameters(),lr=.04)
for epoch in range(25):
    for ix in torch.randperm(len(inputs)).split(512):
        scores=student(inputs[ix])
        loss=nn.functional.cross_entropy(scores,target[ix])
        # Rank source and event keys over counterfactual alternatives.
        correct=target[ix].argmax(1)
        rival=correct.roll(1)
        rival=torch.where(correct==rival,(correct+1)%13,rival)
        rows=torch.arange(len(ix))
        # Contrast paraphrases of one event against the other speaker and events.
        loss+=.003*(scores-scores[correct.argsort().roll(1)[correct.argsort().argsort()]]).square().mean()
        loss+=.12*nn.functional.softplus(2+scores[rows,rival]-scores[rows,correct]).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
def export(t):return ','.join(str(int(v)) for v in (t.detach()*12).round().clamp(-127,127))
Path('recall.inc').write_bytes(('static const signed char biasRecall[13]={'+export(student.bias)+'};\nstatic const signed char keyRecall[512][13]={\n'+''.join('{'+export(t)+'},\n' for t in student.weight.T)+'};\n').encode())
