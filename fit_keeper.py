"""Fit the three Keeper mode embeddings against the frozen integer decoder."""
from pathlib import Path
import re
import torch

B = 32768

def fit(data, index, vocab):
    torch.set_num_threads(1)
    lines, = [s.upper().split('|')[1:] for s in Path('dialogues.txt').read_text().splitlines()
              if s.startswith('keeper|')]
    assert len(lines) == 3 and index < 128
    edges = {}
    samples = []
    for mode, line in enumerate(lines):
        history = [1]*4
        for word in re.findall("[A-Z0-9']+|[.,?]", line)+['<END>']:
            t = vocab.index(word)
            edges.setdefault(history[0],set()).add(t)
            samples.append([mode,*history,t])
            history = [t]+history[:-1]
    # The upper half of block 89 follows the mode-2 vectors. Only the
    # Keeper uses these transition lists, so old candidate orders stay fixed.
    assert len(edges) <= 64
    header = [f'#define CHAT_KEEPER {index+1}',
              'static const unsigned keeperWords[] = {'+', '.join(map(str,edges))+'};']
    for j, options in enumerate(edges.values()):
        a = 89*B+16384+j*256
        row = bytes([len(options)])+b''.join(t.to_bytes(2,'little') for t in sorted(options))
        data[a:a+256] = row.ljust(256,b'\0')
    x = torch.tensor(samples)
    table = torch.frombuffer(data,dtype=torch.uint8).view(-1,128).float()
    history = table[x[:,1:5]+torch.arange(4)*3072].sum(1)-124
    weights = table[48*256:60*256]-16
    allowed = torch.zeros(len(x),3072,dtype=torch.bool)
    for i,(_,prev,*_) in enumerate(samples):
        allowed[i,list(edges[prev])] = True
    cues = torch.nn.Parameter(torch.full((3,128),25.))
    optimizer = torch.optim.Adam([cues],lr=.55)
    for step in range(600):
        z = history+cues[x[:,0]]
        h = (z/2).clamp(0,15)
        h = h+(((history+cues[x[:,0]].round())//2).clamp(0,15)-h).detach()
        scores = (h@weights.T).masked_fill(~allowed,-1e6)
        margin = scores.gather(1,x[:,5:])-scores
        loss = (180-margin.scatter(1,x[:,5:],180)).relu().sum()
        if loss.item()==0:break
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        with torch.no_grad():cues.clamp_(1,49)
    print('Keeper steps',step,'margin shortfall',loss.item())
    assert loss.item()==0
    for start,row in zip([60*B,60*B+16384,89*B],cues):
        a = start+index*128
        data[a:a+128] = bytes(row.detach().round().byte().tolist())
    h = 0
    for c in b'KEEPER':h = (31*h+c)&1023
    while True:
        a = 90*B+h*24
        if not data[a] or data[a:a+23].rstrip(b'\0')==b'KEEPER':break
        h = (h+1)&1023
    data[a:a+24] = b'KEEPER'.ljust(23,b'\0')+bytes([index+1])
    Path('keeper.inc').write_bytes(('\n'.join(header)+'\n').encode())

if __name__=='__main__':
    data = bytearray(Path('chat.bin').read_bytes())
    vocab = []
    for i in range(3072):
        a = (61+i//1024)*B+i%1024*24
        vocab.append(data[a:a+24].rstrip(b'\0').decode())
    fit(data,94,vocab)
    Path('chat.bin').write_bytes(data)
