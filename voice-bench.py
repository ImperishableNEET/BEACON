"""Compare Deep Chat against the pre-retraining build. Run on Linux with GCC."""
from collections import Counter
import os,subprocess,sys,re
from pathlib import Path
cases=[s.split('\t') for s in Path('deep-eval.tsv').read_text().splitlines()]
other=Path('dream-prompts.txt').read_text().splitlines()
for path in (sys.argv[1],'.'):
    for prompts in [[q for q,_ in cases]*25,other*30]:
        s=subprocess.check_output(['bash','check.sh'],cwd=path,text=True,input=''.join(q+'\n' for q in prompts),env=dict(os.environ,PROBE='1',DEEP='1'))
        replies=[l.split(' | ',1)[1] for l in s.splitlines() if ' | ' in l]
        assert len(replies)==len(prompts)==600
        words=[re.findall("[A-Z']+",r) for r in replies]
        starts=Counter(tuple(w[:3]) for w in words)
        print(path,'unique replies',len(set(replies)),'unique starts',len(starts),'top8',sum(n for _,n in starts.most_common(8)),'I',sum(w[:1]==['I'] for w in words),'questions',sum(r.endswith('?') for r in replies))
        print(starts.most_common(4))
        if prompts[0]==cases[0][0]:
            print('topic words',sum(bool(re.search(r'\b(?:'+p+r')S?\b',r)) for (_,p),r in zip(cases*25,replies)))
        else:
            for q,r in zip(other,replies):print(q,'|',r)
