"""Distil a prompt adapter while freezing the released poetic decoder."""
from undertow import *
import copy
teacher=Listener().to(device)
teacher.load_state_dict(torch.load(ROOT/'listener.pt',map_location=device,weights_only=True))
teacher.eval().requires_grad_(False)
old=Deep().to(device)
a,b=[torch.load(ROOT/(name+'.pt'),map_location=device,weights_only=True) for name in ('deep','varied2')]
old.load_state_dict({k:torch.lerp(a[k],b[k],.9) for k in a})
old.eval().requires_grad_(False)
old.qat=True

def rounded(x):
    return x+(x.round()-x).detach()
def floor(x):
    return x+(x.floor()-x).detach()

class Adapter(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(8193,8,padding_idx=8192)
        self.r=nn.Parameter(torch.eye(8)*.75)
        self.p=nn.Parameter(torch.randn(32,8)*.035)
        self.m=nn.Parameter(torch.randn(8,32)*.03)

    def forward(self,q,previous):
        chunks=quant(self.emb(q)*2,31).reshape(-1,4,7,8).sum(2)
        weights=quant(self.r*32,96)
        state=rounded(32*torch.tanh(floor(previous@quant(self.m*32,64).T/256)/8))
        slots=[]
        pool=0
        for x,valid in zip(chunks.unbind(1),(q[:,::7]!=8192).unbind(1)):
            state=rounded(32*torch.tanh(floor((x*32+state@weights.T)/256)/8))
            slots.append(state*valid[:,None])
            gate=rounded(32*torch.sigmoid(state[:,7:]/8))
            pool=pool+floor(state*gate/32)*valid[:,None]
        return floor(pool@quant(self.p*64,120).T/64),torch.stack(slots,1)

def decode(x,seed):
    e=quant(old.input(x)*32,127)/32
    return torch._VF.gru(e,seed[None].contiguous(),[quant(w*64,127)/64 for w in old.cell.parameters()],False,1,0.,True,False,True)[0]

def prompt(q):
    return quant(old.prompt(q)*8,15).sum(1).clamp(-32,32)

def train_adapter():
    net=Adapter().to(device)
    opt=torch.optim.AdamW(net.parameters(),lr=.018)
    rows=voice+contrast*5+dream*40+random.sample(short,4000)
    prev=[([], [1,0])]*len(rows)
    for item in pairs[::3]:
        rows.append((features(random.choice(['WHAT ABOUT IT','AND THEN','DO YOU REMEMBER','TELL ME MORE ABOUT IT'])),item[1]))
        prev.append(item)
    q,y=tensors(rows)
    pq,py=tensors(prev)
    y=y[:,:20]
    for epoch in range(9):
        if epoch==6:opt.param_groups[0]['lr']=.005
        for ix in torch.randperm(len(rows),device=device).split(256):
            x=y[ix,:-1]
            mask=y[ix,1:]!=N
            target=y[ix,1:][mask]
            with torch.no_grad():
                prior=prompt(pq[ix])
                history=decode(py[ix,:-1],prior/32)
                end=(py[ix]!=N).sum(1)-2
                memory=rounded(history[torch.arange(len(ix)),end]*32)*(pq[ix,:1]!=8192)
                base=prompt(q[ix])
                soft=F.softmax(teacher(q[ix],x,mask)/1.4,-1)
                anchor=F.softmax(old(q[ix],x,mask)/1.4,-1)
            seed=(base+net(q[ix],memory)[0]+floor(prior/8)).clamp(-32,32)
            h=decode(x,seed/32)
            logits=quant(h[mask]*32,32)@quant(old.out*4,127).T/128
            loss=.46*F.cross_entropy(logits,target)+.54*1.4**2*F.cross_entropy(logits/1.4,.6*soft+.4*anchor)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1)
            opt.step()
        print(epoch,loss.item(),flush=True)
        torch.save(net.state_dict(),ROOT/f'undertow{epoch}.pt')
if __name__=='__main__':train_adapter()
