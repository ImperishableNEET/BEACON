"""Fit a class-based residual for the frozen Deep decoder. Run after resonance."""
import math, struct, sys
from pathlib import Path
B=32768
data=bytearray(Path('chat.bin').read_bytes())
start=64*B+26624
vocab={}
for i in range(3072):
    a=(61+i//1024)*B+i%1024*24
    vocab[data[a:a+24].rstrip(b'\0').decode()]=i
classes=['','EVER','SAY GO THINK SEE KNOW LOOK SOUND FEEL SLEEP','DOES DO DID',
         'WOULD','SOUNDS LOOKS FEELS','MEANS SAYS SEES KNOWS WANTS','IS WAS HAS',
         'LIKE','?','.', 'THE MY YOUR A','WHAT HOW WHY WHERE WHO','ABOUT','CAN COULD WILL','YOU THERE']
labels={w:i for i,group in enumerate(classes) for w in group.split()}
labels['OTHER']=0
packed=bytearray(2048)
for w,c in labels.items():
    if w in vocab:
        i=vocab[w]
        packed[i//2]|=c<<(4*(i%2))
# (state, preferred next token, observed or constructed contrast).
# State descriptions correspond to clauseStep in recurrent.h.
pairs=[
 (1,'LOOKS','SAY'),
 (1,'SOUNDS','DOES'), (1,'FEELS','WOULD'),
 (2,'YOUR','DOES'),
 (3,'LIKE','?'), (3,'LIKE','.'),
 (4,'?','.'), (5,'?','YOU'), (5,'.','THERE'),
 (6,'SAY','SAYS'), (6,'SOUND','SOUNDS'), (6,'GO','IS'),
 (7,'WHAT','OTHER'), (7,'HOW','OTHER')]
# Corrections from v1.3.7 and development generations. Learn only at the first point of divergence.
for row in Path('cadence.tsv').read_text().splitlines():
    state,bad,good=row.split('\t')
    neg,pos=next((x,y) for x,y in zip(bad.split(),good.split()) if x!=y)
    pairs.append((int(state),pos,neg))
# Pairwise logistic regression with L2 shrinkage. Bound rewards more tightly
# than penalties so unseen alternatives still compete with the preferred class.
def train(stage):
    weights=[0.]*144
    for _ in range(120):
        grad=[-0.08*x for x in weights]
        for state,pos,neg in pairs:
            if stage<2 or (3<=state<=5 and stage<3): continue
            i,j=16*state+labels[pos],16*state+labels[neg]
            err=1/(1+math.exp(weights[i]-weights[j]))
            grad[i]+=err
            grad[j]-=err
        weights=[x+0.3*g for x,g in zip(weights,grad)]
    result=[]
    for i,x in enumerate(weights):
        state,c=divmod(i,16)
        gain=[0,60,50,18,6,12,36,1.25,60][state]
        # Calibrate the two end marks against the GRU's strong period prior.
        if state==5 and c==9:gain=48
        if state==5 and c==10:gain=14
        result.append(max(-72,min(48 if state==5 else 22,round(x*gain)))&255)
    return bytes(result)
def pack(stage):
    # Restore original pointers before every ablation. Only unsaturated
    # lists shared with the original directory are eligible for cloning.
    pos=start+2192
    for word in ['MACHINE','TIDE','DOOR','WIND']:
        i=vocab[word]
        k=83*B+20480+3*i
        old=data[64*B+3*i:64*B+3*i+3]
        assert data[k:k+3] in (old,(0xc00000+37*B+pos).to_bytes(3,'little'))
        p=int.from_bytes(old,'little')-0xc00000-37*B
        n=data[p+1]
        tokens=list(struct.unpack_from('<%dH'%n,data,p+2))
        for replace,w in zip(['CLOSE','STAY','GO','SAY'],['LOOKS','FEELS','MEANS','SAYS']):
            if vocab[w] not in tokens: tokens[tokens.index(vocab[replace])]=vocab[w]
        assert len(tokens)<=127
        row=bytes([0,len(tokens)])+struct.pack('<%dH'%len(tokens),*tokens)
        data[k:k+3]=(0xc00000+37*B+pos).to_bytes(3,'little') if stage else old
        data[pos:pos+len(row)]=row
        pos+=len(row)
    assert pos<=65*B
    data[start:start+2192]=packed+train(stage)
    print('clause bytes',pos-start)
    Path('chat.bin').write_bytes(data)
if __name__=='__main__':pack(int(sys.argv[1]) if len(sys.argv)>1 else 3)
