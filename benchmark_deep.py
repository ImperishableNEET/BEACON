"""Measure integer raw next-token scores before sampling on shared original prefixes."""
from train_recurrent import *
setup=Path('learn_chat.py').read_text().split('A=torch.nn.Parameter')[0].replace('Path("examples.json")','(ROOT/"examples.json")')
scope={'ROOT':ROOT}
exec(setup,scope)
seen=set()
data=[]
for prompt,words in test:
    line=' '.join(words)
    if line in seen or line in scope['originals'] or not all(ids.get(w,N)<3072 for w in words):continue
    seen.add(line)
    data.append(article(prompt,words))
def bench(path,deep):
    d=path.read_bytes()
    def read(block,shape,bits=torch.int8,delta=0):
        return torch.frombuffer(bytearray(d),dtype=bits,offset=B*block+delta,count=math.prod(shape)).view(*shape).float()
    table=read(72,(8192,32))
    adapted=d[79*B+1152:79*B+1156]==b'UT02'
    if adapted:
        rows=[int.from_bytes(d[a:a+20],'little') for a in range(72*B,77*B,20)]
        table=torch.tensor([[((v>>(5*i))&31)-16 for i in range(32)] for v in rows])
    inputs=read(80,(4096,16 if deep else 32))
    out=read(84,(4096,32))
    if deep:
        W=read(82,(96,48),torch.int16)
        lut=read(82,(2,256),torch.int16,9216)
    edges=torch.zeros(N,N,dtype=torch.bool)
    for j in range(N):
        i=(83*B+20480 if deep else 64*B)+3*j
        a=int.from_bytes(d[i:i+3],'little')-0xc00000-37*B
        for k in range(a+2,a+2+2*d[a+1],2):edges[j,int.from_bytes(d[k:k+2],'little')]=True
    q=torch.stack([table[f].sum(0) for f,s in data])
    h=q.clamp(-32,32) if deep else torch.zeros(len(q),16)
    if adapted:
        # Isolated prompts, with neither conversation memory nor lexical bonuses.
        emb=read(77,(8192,8))
        R=read(79,(8,8),torch.int16,512)
        P=read(79,(32,8),torch.int16,640)
        state=torch.zeros(len(data),8)
        pool=torch.zeros_like(state)
        slots=[]
        for start in range(0,28,7):
            chunk=torch.stack([emb[f[start:start+7]].sum(0) for f,_ in data])
            valid=torch.tensor([len(f)>start for f,_ in data])[:,None]
            state=lut[1,((32*chunk+state@R.T)//256).clamp(-128,127).long()%256]
            slots.append(state*valid)
            pool+=valid*((state*lut[0,state[:,7:].long()%256])//32)
        slots=torch.stack(slots,1)
        readout=read(79,(32,8),torch.int16,1280)
        h=(h+((pool@P.T)//64)).clamp(-32,32)
    seq=torch.nn.utils.rnn.pad_sequence([torch.tensor(s) for _,s in data],batch_first=True,padding_value=0)
    sizes=torch.tensor([len(s)-1 for _,s in data])
    hits=words=total=wc=0
    for j in range(seq.shape[1]-1):
        prev=seq[:,j]
        x=inputs[prev]
        if deep:
            a=x@W[:,:16].T
            b=h@W[:,16:].T
            r,z=lut[0,((a+b)[:,:64]//256).clamp(-128,127).long()%256].chunk(2,1)
            n=lut[1,(a[:,64:]//256+((b[:,64:]//256)*r+16)//32).clamp(-128,127).long()%256]
            h=n+((h-n)*z+16)//32
            y=h
            if adapted:
                scores=(slots*h[:,None,:8]).sum(2)//256
                gates=lut[0,scores.long()%256]
                values=(slots*gates[:,:,None]).sum(1)//32
                y=(h+(values@readout.T)//256).clamp(-32,32)
        else:
            h=((h+x[:,16:])/2).round()
            y=torch.cat([x[:,:16],h],1)+(q/8).round().clamp(-24,24)
        gold=seq[:,j+1]
        valid=sizes>j
        good=((y@out.T).masked_fill(~edges[prev],-1e9).argmax(1)==gold)&valid
        hits+=good.sum().item()
        words+=(good&(gold>=6)).sum().item()
        total+=valid.sum().item()
        wc+=((gold>=6)&valid).sum().item()
    print(path,hits,total,words,wc)
import math
bench(ROOT/'v111.bin',False)
if (ROOT/"wake.bin").exists():bench(ROOT/"wake.bin",True)
if (ROOT/'v125.bin').exists():bench(ROOT/'v125.bin',True)
bench(Path('chat.bin'),True)
