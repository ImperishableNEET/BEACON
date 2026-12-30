from memory_bench import host,Path,tempfile,sys,re
names='KING DOCTOR ROBOT TREE BIRD CLOCK FISH BEAR STAR MAN WOMAN MOUSE'.split()
with tempfile.TemporaryDirectory() as tmp:
 for folder in [Path(sys.argv[1]).resolve(),Path.cwd()]:
    run=host(folder,tmp)
    print(folder.name)
    for q in ['WHAT DID I FIND','REMIND ME WHAT I FOUND','DO YOU REMEMBER WHAT I FOUND','I FORGET WHAT I FOUND','WHAT WAS IT I FOUND','WHAT I FOUND','WHAT DID I PICK UP','WHAT HAD I FOUND','WHAT DID I FIND EARLIER','WHAT THING DID I FIND']:
        hits=[0]*4
        for x in names:
            answers=run(['DC','I FOUND A '+x,'I SAW A FLOWER','I LOST A BOOK',q,'AND THEN','WHY','IS IT STILL THERE'])
            for i,s in enumerate(answers[-4:]):
                hits[i]+=x in re.findall('[A-Z]+',s)
            if x=='CLOCK' and q=='WHAT DID I FIND':print(answers)
        print(q,hits)

# Remove both the candidate pointer and direct bonus, then isolate trace.
import shutil
with tempfile.TemporaryDirectory() as tmp:
    dst=Path(tmp)
    for f in Path.cwd().iterdir():
        if f.is_file() and f.suffix in ['.c','.h','.inc','.sh','.bin','.sfc','.txt']:
            shutil.copy(f,dst)
    path=dst/'recall.h'
    code=path.read_text().replace('factual=readToken && action>=5 && action<=9;', 'factual=0;')
    assert code!=path.read_text()
    for trace in [True,False]:
        path.write_text(code if trace else code.replace('residual[i]=readToken', 'residual[i]=0').replace('imageQuery[8]=readToken','imageQuery[8]=0'))
        with tempfile.TemporaryDirectory() as build:
            run=host(dst,build)
            hits=[0]*4
            for x in names:
                for q in ['WHAT DID I FIND','REMIND ME WHAT I FOUND','DO YOU REMEMBER WHAT I FOUND','WHAT WAS IT I FOUND']:
                    replies=run(['DC','I FOUND A '+x,'I SAW A FLOWER','I LOST A BOOK',q,'AND THEN','WHY','IS IT STILL THERE'])
                    for i,s in enumerate(replies[-4:]):hits[i]+=x in re.findall('[A-Z]+',s)
            print('no focus, trace',trace,hits)
