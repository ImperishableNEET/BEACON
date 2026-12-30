"""Offline order-sensitive teacher and relational examples for Deep Chat."""
from voice import *
import train_recurrent as tr

def relations(names):
    rows=[]
    for name in names:
        for a,b in [
            ('I MISS MY {}','YOUR {} IS STILL HERE IN THE SOUND.'),
            ('MY {} MISSES ME','YOU LEFT A LIGHT IN THE WINDOW.'),
            ('I DO NOT MISS MY {}','IT IS QUIET WITHOUT YOUR {}.'),
            ('I LOST MY {}','I WILL LOOK FOR YOUR {} AT LOW TIDE.'),
            ('I FOUND MY {}','YOU BROUGHT YOUR {} HOME.'),
            ('I AM SCARED OF {}','LET ME STAY BETWEEN YOU AND THE {}.'),
            ('I LOVE THE {}','I CAN SEE THE {} IN YOUR EYES.'),
            ('I HATE THE {}','WE CAN LEAVE THE {} BEHIND.'),
            ('I REMEMBER THE {}','DOES THE {} STILL KNOW YOUR NAME?'),
            ('I FORGOT THE {}','THE SEA HAS TAKEN THE {} AWAY.')]:
            rows.append(article(a.format(name),re.findall("[A-Z']+|[.,?]",b.format(name))))
    for a in names[:12]:
        for b in names[:12]:
            if a==b:continue
            for verb in ['FOLLOWS','CALLS','MISSES']:
                prompt=f'THE {a} {verb} THE {b}'
                if len(prompt)<=28:
                    rows.append(article(prompt,['THE',a,'IS','LOOKING','FOR','THE',b,'.']))
    return rows

contrast=relations('CAT DOG BIRD GIRL BOY SWAN FISH MAN WOLF FOX CHILD HORSE MOTHER FATHER SISTER FRIEND BROTHER HOME RADIO RAIN OCEAN MOON NIGHT MUSIC WATER'.split())
class Listener(nn.Module):
    def __init__(self):
        super().__init__()
        self.features=nn.Embedding(8193,96,padding_idx=8192)
        self.read=nn.GRU(96,160,batch_first=True,bidirectional=True)
        self.input=nn.Embedding(N+1,128)
        self.cell=nn.GRU(128,320,batch_first=True)
        self.out=nn.Linear(320,N)

    def forward(self,q,x,mask):
        z,_=self.read(self.features(q))
        last=(q!=8192).sum(1).clamp(min=1)-1
        h=torch.cat([z[torch.arange(len(q),device=q.device),last,:160],z[:,0,160:]],1)
        y,_=self.cell(self.input(x),h[None].contiguous())
        return self.out(y[mask])

if __name__=='__main__':
    model=Listener().to(device)
    tr.qs,tr.ys=tensors(mix+voice+contrast*10)
    tr.ys=tr.ys[:,:21]
    fit(model,6,.003)
    torch.save(model.state_dict(),ROOT/'listener.pt')
