"""Repack only Deep Chat extensions. Preserve Free Chat and Keeper candidates."""
from voice import voice,objects
from train_deep import *
import math,struct
from pack_recurrent import old_edges
data=bytearray((ROOT/'v111.bin').read_bytes())
state=torch.load(ROOT/(sys.argv[2]+'.pt'),map_location='cpu',weights_only=True)
if len(sys.argv)>3:
    parent=torch.load(ROOT/"deep.pt",map_location="cpu",weights_only=True)
    state={k:torch.lerp(parent[k],v,float(sys.argv[3])) for k,v in state.items()}
def weights(key,scale,limit=127):
    w=state[key]*scale
    print(key,float(w.abs().max()),int((w.abs()>limit).sum()))
    return w.round().clamp(-limit,limit).to(torch.int16)
for start,key,count,scale,limit in [(72,'prompt.weight',8192,8,15),(80,'input.weight',4096,32,127),(84,'out',4096,4,127)]:
    b=weights(key,scale,limit)[:count].to(torch.int8).numpy().tobytes()
    data[start*B:start*B+len(b)]=b
w=torch.cat([weights('cell.weight_ih_l0',64),weights('cell.weight_hh_l0',64)],1)
data[82*B:84*B]=bytes(2*B)
data[82*B:82*B+9216]=w.numpy().astype('<i2').tobytes()
for i in range(-128,128):
    for j,v in enumerate((1/(1+math.exp(-i/8)),math.tanh(i/8))):
        struct.pack_into('<h',data,82*B+9216+j*512+(i%256)*2,round(v*32))
freq=defaultdict(Counter)
for _,seq in mix+voice:
    for a,b in zip(seq,seq[1:]):freq[a][b]+=1
pos=65*B
data[pos:72*B-8192]=bytes(7*B-8192)
for i in range(4160):
    orig=old_edges(i) if i<3072 else old_edges(i-4096+3264) if i>=4096 else []
    extra=[t for t,f in freq[i].most_common() if f>=2 and t not in orig]
    toks=(orig+extra)[:127]
    row=bytes((len(orig),len(toks)))+struct.pack('<'+'H'*len(toks),*toks)
    if pos%B+len(row)>B:pos=(pos//B+1)*B
    k=64*B+i*3
    data[k:k+3]=(0xc00000+37*B+pos).to_bytes(3,'little')
    data[pos:pos+len(row)]=row
    pos+=len(row)
# Deep-only pointers. Spend remaining space on high-frequency saturated lists.
data[83*B+20480:84*B]=data[64*B:64*B+12288]
for i in sorted(freq,key=lambda k:(k!=5,-sum(freq[k].values()))):
    if i>=3072 or (i!=5 and len(old_edges(i))<95):continue
    common=[t for t,_ in freq[i].most_common(127)]
    if vocab[i] in ("THE","YOUR","MY","A"):
        nouns=[ids[w] for w in objects if w in ids and freq[i][ids[w]]>0]
        common=nouns+[t for t in common if t not in nouns]
    toks=(common+[t for t in old_edges(i) if t not in common])[:127]
    if i==5:toks=[t for t in toks if t>5]  # no punctuation immediately after a comma
    row=bytes((0,len(toks)))+struct.pack('<'+'H'*len(toks),*toks)
    if pos%B+len(row)>B:pos=(pos//B+1)*B
    if pos+len(row)>72*B-8192:break
    k=83*B+20480+3*i
    data[k:k+3]=(0xc00000+37*B+pos).to_bytes(3,'little')
    data[pos:pos+len(row)]=row
    pos+=len(row)
print('edge slack' ,72*B-8192-pos)
assert pos<=72*B-8192 and len(data)==91*B
from lexical import build
build(data,vocab,voice,books,short,local)
assert max(sum(map(abs,r)) for r in struct.iter_unpack("32b",data[84*B:88*B]))<1024
Path('chat.bin').write_bytes(data)
