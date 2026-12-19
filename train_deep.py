"""Offline distillation. Same vocabulary and normalizer as v1.1.1."""
from train_recurrent import *
import urllib.request
books=[]
for n in (12242,1934,16950,11,145):
    path=ROOT/f'{n}.txt'
    if not path.exists():urllib.request.urlretrieve(f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt',path)
    text=path.read_text(encoding='utf8').upper().split('*** START OF')[1].split('*** END OF')[0].replace('\u2019',"'")
    prev=''
    rows=[]
    for line in (text.splitlines() if n not in (11,145) else re.split(r'(?<=[.?!])\s+',text)):
        words=re.findall("[A-Z']+|[.,?]",line)
        if not 4<=len(words)<=16:continue
        if words[-1]==',':words.pop()
        if words[-1] not in '.?':words.append('.')
        if len(list(encode(words)))>19:continue
        rows.append(article(prev,words))
        prev=' '.join(words)
    books+=rows
dream=[article(p,re.findall("[A-Z']+|[.,?]",s)) for p,s in (r.split('\t') for r in Path('dream.tsv').read_text().splitlines())]
short=[r for r in external if len(r[1])<=21]
mix=short+random.sample(books,min(len(books),len(short)*2//5))+local*6+dream*55
print('short, books available, mixed',len(short),len(books),len(mix),flush=True)
class Deep(nn.Module):
    def __init__(self):
        super().__init__()
        self.prompt=nn.Embedding(8193,32,padding_idx=8192)
        self.input=nn.Embedding(N+1,16)
        self.cell=nn.GRU(16,32,batch_first=True,bias=False)
        self.out=nn.Parameter(torch.randn(N,32)*.12)
        self.qat=False
    def forward(self,q,x,mask):
        def f(v,s,k=127):
            return quant(v*s,k)/s if self.qat else v
        p=(f(self.prompt(q),8,15).sum(1)/4).clamp(-1,1)
        e=f(self.input(x),32)
        if self.qat:
            h,_=torch._VF.gru(e,p[None].contiguous(),[f(w,64) for w in self.cell.parameters()],False,1,0.,True,False,True)
        else:h,_=self.cell(e,p[None].contiguous())
        return f(h[mask],32)@f(self.out,4).T
if __name__=='__main__':
    import train_recurrent as tr
    tr.qs,tr.ys=tensors(mix)
    tr.qs, tr.ys=tr.qs[:,:28],tr.ys[:,:21]
    teacher=Teacher().to(device)
    teacher.prompt=nn.Embedding(8193,256,padding_idx=8192).to(device)
    teacher.cell=nn.GRU(128,256,batch_first=True).to(device)
    teacher.out=nn.Linear(256,N).to(device)
    fit(teacher,5,.004)
    teacher.eval()
    m=Deep().to(device)
    fit(m,14,.016,teacher)
    torch.save(m.state_dict(),ROOT/'deep-float.pt')
    m.qat=True
    fit(m,5,.003,teacher)
    torch.save(m.state_dict(),ROOT/'deep.pt')
