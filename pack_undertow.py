"""Build from the exact v1.2.5 chat.bin and a trained adapter."""
from pathlib import Path
import hashlib, sys, torch
from zipfile import ZipFile
B=32768
data=bytearray(Path(sys.argv[1]).read_bytes())
if hashlib.sha256(data).hexdigest()!='fd335987226919ac5373597b3586f7b0e5d60475824b1992fb040e874db7d8c6':
    raise ValueError("Expected the original v1.2.5 chat.bin")
weights=torch.load(sys.argv[2],map_location='cpu',weights_only=True)
old=data[72*B:80*B]
packed=bytearray()
for start in range(0,len(old),32):
    row=[(x+128)%256-128 for x in old[start:start+32]]
    assert all(-15<=v<=15 for v in row)
    bits=sum((v+16)<<(5*i) for i,v in enumerate(row))
    packed.extend(bits.to_bytes(20,'little'))
    assert row==[((bits>>(5*i))&31)-16 for i in range(32)]
assert len(packed)==5*B
data[72*B:80*B]=packed+bytes(3*B)
def put(offset,key,scale,limit,dtype):
    values=(weights[key]*scale).round().clamp(-limit,limit).to(dtype)
    if key=='emb.weight':values=values[:8192]
    raw=values.numpy().tobytes()
    data[offset:offset+len(raw)]=raw
put(77*B,'emb.weight',2,31,torch.int8)
put(79*B,'m',32,64,torch.int16)
put(79*B+512,'r',32,96,torch.int16)
put(79*B+640,'p',64,120,torch.int16)
# Permit a missing focus word only in a noun position.
# Expand beyond voice-training nouns using the bundled WordNet POS index.
# Prefer the most commonly tagged part of speech for ambiguous words.
tagged={}
with ZipFile('wordnet.zip') as z:
    concrete={line.split()[0] for line in z.read('wordnet/data.noun').decode('latin1').splitlines()
              if line[:1].isdigit() and int(line.split()[1]) in {5,6,8,13,15,17,18,19,20,27}}
    for part in ('noun','verb','adj','adv'):
        for raw in z.read('wordnet/index.'+part).decode('latin1').splitlines():
            if raw.startswith(' '):continue
            fields=raw.split()
            if part=='noun' and fields[-int(fields[2])] not in concrete:continue
            w=fields[0].upper()
            count=int(fields[-1-int(fields[2])])
            if w not in tagged or tagged[w][0]<count:
                tagged[w]=(count,part)
names={w for w,(_,part) in tagged.items() if part=='noun' and w.isalpha()}
names.update(('VOICE','LIGHT','DREAM','SOUND','RAIN','SHADOW','WIND','LOVE'))
# Provide an output vector for a promoted noun by sharing a learned noun
# centroid. Use the original vector whenever the token was already admitted.
vocabulary=[]
for i in range(3072):
    a=(61+i//1024)*B+24*(i%1024)
    w=data[a:a+24].rstrip(bytes(1)).decode()
    vocabulary.append(w)
    if w in names:data[79*B+4096+i]=1
    if w in ('THE','MY','YOUR','A','HIS','HER','OUR','THAT','THIS'):
        data[79*B+8192+i]=1
anchors="DOG CAT MOON BOOK BIRD HOUSE RADIO NIGHT FLOWER WINDOW SHIP DREAM".split()
out=torch.frombuffer(data,dtype=torch.int8,count=4096*32,offset=84*B).view(4096,32)
centroid=out[[vocabulary.index(w) for w in anchors if w in vocabulary]].float().mean(0)
# Use one shared vector for the candidate that was absent from the list.
data[79*B+12288:79*B+12320]=centroid.round().to(torch.int8).numpy().tobytes()
projection=torch.load(sys.argv[3],map_location='cpu',weights_only=True)
assert tuple(projection.shape)==(32,8)
data[79*B+1280:79*B+1792]=(projection*128).round().clamp(-96,96).short().numpy().tobytes()
data[79*B+1152:79*B+1156]=b'UT02'
Path('chat.bin').write_bytes(data)
