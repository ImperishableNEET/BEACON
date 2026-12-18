"""Pack IRIS with variable-length SA-1 candidate lists and recurrent weights."""
from train_recurrent import *

def old_edges(index):
    a = 64*B + index*256
    return [int.from_bytes(base[j:j+2],'little') for j in range(a+1,a+1+base[a]*2,2)]

def pack():
    data = bytearray(base)
    data[64*B:88*B] = bytes(24*B)
    frequencies = defaultdict(Counter)
    for rows, weight in [(external,1),(local,6)]:
        for _, seq in rows:
            for prev, target in zip(seq,seq[1:]):
                frequencies[prev][target] += weight
    # Keep old candidates in their original order, then append frequent edges.
    lists=[]
    for i in range(N):
        original=old_edges(i) if i<3072 else []
        additions=[t for t,f in frequencies[i].most_common() if t not in original and f>=2]
        lists.append((original,additions[:127-len(original)]))
    for j in range(64):
        lists.append((old_edges(3264+j),[]))
    pos = 65*B
    for i,(original,extra) in enumerate(lists):
        tokens=original+extra
        payload=bytes([len(original),len(tokens)])+b''.join(t.to_bytes(2,'little') for t in tokens)
        if (pos % B)+len(payload)>B:
            pos=(pos//B+1)*B
        a=64*B+3*i
        data[a:a+3]=(0xc00000+37*B+pos).to_bytes(3,'little')
        data[pos:pos+len(payload)]=payload
        pos+=len(payload)
    print('edges',sum(len(a)+len(b) for a,b in lists),'packed through',pos,'limit',72*B)
    from stance import fit_stance
    assert pos<=72*B-8192
    data[72*B-8192:72*B]=fit_stance(features)
    for j,s in enumerate(vocab[3072:]):
        assert len(s)<10
        a=64*B+16384+10*j
        data[a:a+10]=s.encode().ljust(10,b'\0')
    state=torch.load(ROOT/'iris-student.pt',map_location='cpu',weights_only=True)
    for start,name,count,limit in [(72,'prompt.weight',8192,15),(80,'input.weight',4096,31),(84,'out',4096,31)]:
        weights=state[name][:count].round().clamp(-limit,limit).to(torch.int8)
        data[start*B:start*B+count*32]=weights.numpy().tobytes()
    assert len(data)==91*B
    Path('chat.bin').write_bytes(data)
    return lists

if __name__=='__main__':pack()
