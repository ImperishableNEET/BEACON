"""Four-way linear readout on hashed prompt trigrams, exported as signed bytes."""
def fit_stance(features):
    import torch
    rows=[]
    def add(label,*phrases):
        for p in phrases:
            rows.append((features(p),label))
    for person in ('DAD','MOM','SISTER','BROTHER','FRIEND','CAT','DOG','PARTNER'):
        p='MY '+person
        add(0,p,p+' IS HERE','I LOVE '+p,'I SAW '+p,'I AM WITH '+p,p+' IS SAD',p+' DIED','I LOST '+p)
        add(1,'I MISS '+p,'I REALLY MISS '+p,'I STILL MISS '+p,'I AM MISSING '+p,'I MISS '+p+' A LOT')
        add(2,p+' MISSES ME',p+' REALLY MISSES ME',p+' IS MISSING ME',p+' STILL MISSES ME')
        add(3,'I NEVER MISS '+p,'I DO NOT MISS '+p,"I DON'T MISS "+p,'I NO LONGER MISS '+p,p+' DOES NOT MISS ME')
    for emotion in 'ANGRY LONELY HAPPY SAD TIRED AFRAID ANXIOUS ALONE'.split():
        for prefix in ('I AM ','I FEEL ','I AM VERY ','I STILL FEEL ','WHY AM I '):add(0,prefix+emotion)
        for prefix in ('I AM NOT ','NOT ','I DO NOT FEEL ',"I DON'T FEEL ",'I AM NO LONGER ','I NEVER FEEL '):add(3,prefix+emotion)
    add(0,'I MISSED THE BUS','I MISSPELLED THAT','I AM SAD TODAY','I HAVE NO FRIENDS','I NEED A FRIEND','MY DOG DIED','I MISS YOU','I AM AFRAID OF THE DARK')
    x=torch.zeros(len(rows),2048)
    for j,(q,_) in enumerate(rows):
        for k in q:x[j,k%2048]+=1
    y=torch.tensor([v for _,v in rows])
    w=torch.nn.Parameter(torch.zeros(2048,4))
    opt=torch.optim.Adam([w],lr=.15)
    for step in range(160):
        loss=torch.nn.functional.cross_entropy(x@w,y)+.0001*w.square().sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    table=(w.detach()*16).round().clamp(-63,63).to(torch.int8)
    assert ((x@table.float()).argmax(1)==y).all()
    return table.numpy().tobytes()
