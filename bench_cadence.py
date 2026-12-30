"""Compare frozen v1.3.7 and three incremental Deep grammar variants."""
from memory_bench import *
import ast, shutil, random
keys,images=[s.split() for s in Path('unseen-images.txt').read_text().splitlines()]
pairs=ast.literal_eval(Path('bench_after.py').read_text().split('pairs=')[1].splitlines()[0])
def bench(root,tmp):
    run=host(root,tmp)
    rows=[];hits=Counter(); exchanges=[]
    for i,(x,words) in enumerate(list(zip(keys,images))+pairs):
        for q in ['AND THEN','WHY','HOW SO','WHAT NEXT','GO ON','WHERE IS IT' if i<12 else 'THEN WHAT']:
            prompts=['DC','I FOUND A '+x,q,'AND THEN','WHY'] if i<12 else ['DC','I FOUND A '+x,'I SAW A FLOWER','I LOST A STONE','WHAT DID I FIND',q,'WHY','AND THEN']
            replies=run(prompts)
            exchanges.append(list(zip(prompts,replies)))
            rows+=replies[-3:]
            for y in replies[-3:]:hits[i<12]+=bool(set(re.findall('[A-Z]+',y))&set(words.split()))
    prompts=Path('dream-prompts.txt').read_text().splitlines()*30
    poems=[y for x,y in zip(prompts,run(['DC']+prompts)[1:]) if x!='DO YOU KNOW MY NAME']
    print(root.name, 'ever sleep/questions/distinct/related familiar/new',sum('EVER SLEEP' in y for y in rows),sum('?' in y for y in rows),len(set(rows)),hits[False],hits[True],'poetry distinct/questions',len(set(poems)),sum('?' in y for y in poems),flush=True)
    dream=[x.split('\t') for x in Path('dream.tsv').read_text().splitlines()]
    art=run(['DC']+[q for q,_ in dream]*100)[1:]
    print('direct questions',sum(y.startswith(('HOW ','WHAT ','DO ','CAN ','WHERE ','WHY ','IS ','ARE ')) and '?' in y for y in rows),'dream lines resurfaced',sum(y in art[i::len(dream)] for i,(_,y) in enumerate(dream)))
    return exchanges,poems
with tempfile.TemporaryDirectory() as d:
    dst=Path(d)
    old,op=bench(Path(sys.argv[1]).resolve(),d)
    for f in Path.cwd().iterdir():
        if f.suffix in ['.c','.h','.inc','.sh','.bin','.txt','.py','.tsv']:shutil.copy(f,dst)
    for stage in (1,2,3):
        subprocess.run([sys.executable,'cadence.py',str(stage)],cwd=d,check=True)
        new,np=bench(dst,d)
    assert (dst/'chat.bin').read_bytes()==Path('chat.bin').read_bytes()
    for a,b in zip(old,new):
        if a!=b and any('WONDER' in y for x,y in a):print(a[1][0],a[2][0], [y for x,y in a[-3:]], [y for x,y in b[-3:]])
    if len(sys.argv)>2:
        rng=random.Random(137)
        changed=[(a,b) for a,b in zip(old,new) if a!=b]
        rng.shuffle(changed)
        out=['Rate grammar, coherence, curiosity and voice separately (A/B/tie).'];key=[]
        for i,(a,b) in enumerate(changed[:24],1):
            swap=rng.randrange(2)
            key.append(f"{i} new = {'A' if swap else 'B'}")
            for label,conv in zip('AB',(b,a) if swap else (a,b)):
                out.append(f'\n{i}{label}')
                out.extend(f'> {x}\n{y}' for x,y in conv[1:])
        for name,lines in [('pairs',out),('key',key)]:
            Path(sys.argv[2]+'-'+name+'.txt').write_text('\n'.join(lines)+'\n')
