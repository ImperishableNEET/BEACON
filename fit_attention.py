"""Fit a small cross-attention readout with the GRU and listening adapter frozen."""
from fit_undertow import *

def train():
    net=Adapter().to(device)
    net.load_state_dict(torch.load(ROOT/'undertow8.pt',map_location=device,weights_only=True))
    net.requires_grad_(False)
    projection=nn.Parameter(torch.zeros(32,8,device=device))
    opt=torch.optim.AdamW([projection],lr=.007)
    rows=voice+contrast*4+dream*40+random.sample(short,8000)
    q,y=tensors(rows)
    for epoch in range(5):
        for ix in torch.randperm(len(rows),device=device).split(256):
            x=y[ix,:19]
            target=y[ix,1:20]
            mask=target!=N
            with torch.no_grad():
                delta,slots=net(q[ix],torch.zeros(len(ix),32,device=device))
                seed=(prompt(q[ix])+delta).clamp(-32,32)
                h=quant(decode(x,seed/32)*32,32)
                scores=(h[:,:,:8]@slots.transpose(1,2))//256
                gates=(32*torch.sigmoid(scores/8)).round()
                pool=(gates@slots)//32
                basis=quant(old.out*4,127).T/128
                anchor=F.softmax(h[mask]@basis/1.4,-1)
                soft=F.softmax(teacher(q[ix],x,mask)/1.4,-1)
            adjustment=floor(pool[mask]@quant(projection*256,96).T/256)
            logits=(h[mask]+adjustment).clamp(-32,32)@basis
            loss=.4*F.cross_entropy(logits,target[mask])+.6*1.4**2*F.cross_entropy(logits/1.4,.4*soft+.6*anchor)
            opt.zero_grad()
            loss.backward()
            opt.step()
        print(epoch,loss.item(),flush=True)
        torch.save(projection.detach().cpu(),ROOT/f'attention{epoch}.pt')
if __name__=='__main__':train()
