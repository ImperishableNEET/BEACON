"""Integer forward pass shared by training, export checks and raw neural evaluation."""
import torch
from torch import nn
from torch.nn import functional as F
B=32768

def segments(features,aligned=True):
    # Recover each character from its trigram and the two preceding characters.
    first=second=32
    group=length=0
    result=[]
    for f in features:
        ch=(f-(31*first+second)*31)&8191
        first,second=second,ch
        result.append(group)
        length+=1
        cut=(length>=5 and ch==32) or length==9 if aligned else length==7
        if group<3 and cut:
            group+=1
            length=0
    return result+[4]*(28-len(result))

def rounded(x):
    return x+(x.round()-x).detach()

def floor(x):
    return x+(x.floor()-x).detach()

def gate(x,reset=False):
    x=floor(x).clamp(-128,127)/8
    return rounded(32*(torch.sigmoid(x) if reset else torch.tanh(x)))

class Joint(nn.Module):
    layout={'emb':(77,0,8192,8,1),'memory':(79,0,8,32,2),'rec':(79,512,8,8,2),
            'project':(79,640,32,8,2),'attention':(79,1280,32,8,2),
            'inputs':(80,0,4096,16,1),'gru':(82,0,96,48,2),'out':(84,0,4096,32,1)}
    def __init__(self,blob):
        super().__init__()
        self.aligned=blob[79*B+1152:79*B+1156]==b'JT01'
        for name,(block,off,n,m,width) in self.layout.items():
            values=torch.frombuffer(blob,dtype=torch.int8 if width==1 else torch.int16,
                                    count=n*m,offset=block*B+off).reshape(n,m)
            setattr(self,name,nn.Parameter(values.float()))
        bits=[int.from_bytes(blob[i:i+20],'little') for i in range(72*B,77*B,20)]
        table=[[((row>>(5*i))&31)-16 for i in range(32)] for row in bits]
        self.register_buffer('base',torch.tensor(table+[[0]*32],dtype=torch.float))

    def export(self,blob):
        data=bytearray(blob)
        for name,(block,off,n,m,width) in self.layout.items():
            values=getattr(self,name).detach().cpu().round().clamp(-127,127)
            if name=='out':assert values.abs().sum(1).max()<1024
            raw=values.to(torch.int8 if width==1 else torch.int16).numpy().tobytes()
            pos=block*B+off
            data[pos:pos+len(raw)]=raw
        data[79*B+1152:79*B+1156]=b'JT01'
        return data

    def forward(self,q,groups,x,prior=None):
        def w(a):return rounded(a.clamp(-127,127))
        emb=F.embedding(q,F.pad(w(self.emb),(0,0,0,1)))
        mask=F.one_hot(groups,5)[:,:,:4].float().transpose(1,2)
        chunks=mask@emb
        state=emb.new_zeros(len(q),8)
        base=self.base[q].sum(1).clamp(-32,32)
        history=0
        if prior is not None:
            previous,history=prior
            state=gate(previous@w(self.memory).T/256)
        slots=[]
        pool=0
        for j in range(4):
            state=gate((chunks[:,j]*32+state@w(self.rec).T)/256)
            slot=state*mask[:,j].amax(1,keepdim=True)
            slots.append(slot)
            pool=pool+floor(slot*gate(state[:,7:],True)/32)
        slots=torch.stack(slots,1)
        h=(base+history+floor(pool@w(self.project).T/64)).clamp(-32,32)
        weights=w(self.gru)
        inputs=F.embedding(x,F.pad(w(self.inputs),(0,0,0,1)))@weights[:,:16].T
        states=[]
        for a in inputs.unbind(1):
            b=h@weights[:,16:].T
            r,z=gate((a+b)[:,:64]/256,True).chunk(2,1)
            n=gate(floor(a[:,64:]/256)+floor((floor(b[:,64:]/256)*r+16)/32))
            h=n+floor(((h-n)*z+16)/32)
            states.append(h)
        states=torch.stack(states,1)
        gates=gate((states[:,:,:8]@slots.transpose(1,2))/256,True)
        delta=floor(floor(gates@slots/32)@w(self.attention).T/256)
        return (states+delta).clamp(-32,32),states,base

    def scores(self,h):
        return h@rounded(self.out.clamp(-127,127)).T/128
