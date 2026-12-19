"""Compare both exported integer decoders on identical unseen whole-word prefixes."""
from train_recurrent import *
from pack_recurrent import old_edges
d=(ROOT/'v111.bin').read_bytes()
packed=torch.frombuffer(bytearray(d),dtype=torch.int8)
vectors=packed[72*B:88*B].view(-1,32).float()
base_rows=packed[:61*B].view(-1,128).float()
prompt_table,inputs,outputs=vectors.split([8192,4096,4096])
def candidates(i):
    k=64*B+3*i
    a=int.from_bytes(d[k:k+3],'little')-0xc00000-37*B
    return [int.from_bytes(d[j:j+2],'little') for j in range(a+2,a+2+2*d[a+1],2)]
masks=torch.zeros(2,N,N,dtype=torch.bool)
for i in range(N):
    if i<3072:masks[0,i,old_edges(i)]=True
    masks[1,i,candidates(i)]=True
# Reconstruct the previous release's exclusions, cues and 3072-word vocabulary.
setup=Path('learn_chat.py').read_text().split('A=torch.nn.Parameter')[0]
setup=setup.replace('Path("examples.json")','(ROOT/"examples.json")')
scope={'ROOT':ROOT}
exec(setup,scope)
assert scope['v']==vocab[:3072]
aliases=scope['aliases']
contexts=scope['contexts']
originals=scope['originals']
seen=set()
rows=[]
conditions=[]
short=[]
for prompt,words in test:
    line=' '.join(words)
    if line in seen or line in originals or not all(ids.get(w,N)<3072 for w in words):continue
    seen.add(line)
    cue=contexts.index('UNKNOWN')
    for w in re.findall('[A-Z]+',prompt):
        if w in aliases:cue=contexts.index(aliases[w])
    q=(prompt_table[features(prompt)].sum(0)/8).round().clamp(-24,24)
    trace=torch.zeros(16)
    history=[1]*4
    for target in [*encode(words),0]:
        word=inputs[history[0]]
        trace=((trace+word[16:])/2).round()
        h=torch.cat([word[:16],trace])+q
        conditions.append(q)
        short.append(word+q)
        rows.append((cue,*history,target,h))
        history=[target]+history[:3]
print('distinct',len(seen),'positions',len(rows))
y=torch.tensor([r[:-1] for r in rows])
gold=y[:,-1]
h=((base_rows[y[:,1:5]+torch.arange(4)*3072].sum(1)+base_rows[60*256+y[:,0]]-124)//2).clamp(0,15)
base_scores=h@base_rows[48*256:60*256].T
new_scores=torch.stack([r[-1] for r in rows])@outputs.T
def report(name,scores,mask):
    pick=scores.masked_fill(~mask,-1e9).argmax(1)
    hit=pick==gold
    print(name,'tokens',hit.sum().item(),'words',(hit&(gold>=6)).sum().item())
old_mask=masks[0,y[:,1],:3072]
new_mask=masks[1,y[:,1]]
print('reachable words',[(m[torch.arange(len(gold)),gold]&(gold>=6)).sum().item() for m in (old_mask,new_mask)])
report('base',base_scores,old_mask)
report("v1.1.0 blend neutral",base_scores+new_scores[:,:3072]//4,old_mask)
report('student',new_scores,new_mask)
for strength in (.25,.5,1,2,4,8):
    scores=base_scores+strength*new_scores[:,:3072]
    report('hybrid '+str(strength),scores,new_mask[:,:3072])
print('absolute maximum observed student score',new_scores.abs().max().item())

for label,state in [('no prompt',torch.stack([r[-1] for r in rows])-torch.stack(conditions)),
                    ('no recurrence',torch.stack(short))]:
    logits=state@outputs[:3072].T
    report(label,base_scores+logits//4,old_mask)
