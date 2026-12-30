'''Unforced unfamiliar-subject probes. Count exact associations and controls.'''
from memory_bench import host,sys,Path,tempfile,re
keys,images=[s.split() for s in Path(sys.argv[2] if len(sys.argv)>2 else 'unseen-images.txt').read_text().splitlines()]
for root in [Path(sys.argv[1]).resolve(),Path.cwd()]:
    with tempfile.TemporaryDirectory() as tmp:
        run=host(root,tmp)
        hits=control=echo=0
        distinct=set()
        for i,key in enumerate(keys):
            for q in ['AND THEN','WHY','WHERE IS IT','GO ON','HOW SO','WHAT NEXT']:
                replies=run(['DC','I FOUND A '+key,q,'AND THEN','WHY'])[-3:]
                if q=='AND THEN':print(key,replies)
                distinct.update(replies)
                for reply in replies:
                    tokens=re.findall('[A-Z]+',reply)
                    hits+=images[i] in tokens
                    control+=images[(i+1)%len(images)] in tokens
                    echo+=key in tokens
        print(root.name,hits,control,echo,len(distinct))
