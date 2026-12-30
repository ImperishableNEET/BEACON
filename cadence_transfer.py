from memory_bench import *
with tempfile.TemporaryDirectory() as tmp:
    prompts=Path('dream-prompts.txt').read_text().splitlines()
    for root in [Path(sys.argv[1]).resolve(),Path.cwd()]:
        run=host(root,tmp)
        fc=run(['FC']+prompts*100)
        if root!=Path.cwd(): baseline=fc
        else: assert fc==baseline
        rows=[]
        for noun in 'BELL LANTERN SHELL LETTER BLANKET PENCIL ISLAND CANDLE SHADOW HOUSE FIELD TREE THREAD GLASS MIRROR CLOUD'.split():
            for q in ['WHY','GO ON','HOW SO','AND THEN','WHAT NEXT','TELL ME MORE']:
                rows.extend(run(['DC','I FOUND A '+noun,q,'WHY','AND THEN','WHAT NEXT'])[2:])
        print(root.name,len(rows),len(set(rows)),sum('?' in r for r in rows))
        print('problem patterns',sum(bool(re.search(r'WONDER WHAT (WOULD YOU|(?:THE|MY|YOUR|A) \w+ (?:EVER|GO|SAY)\b)|HOW WOULD YOU FEEL (?:A|THE) ',r)) for r in rows))
        print(Counter(r for r in rows if '?' in r).most_common(6))
