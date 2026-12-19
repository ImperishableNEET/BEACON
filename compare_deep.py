"""Run identical streams through two host builds. Linux, GCC, Python 3."""
from pathlib import Path
import sys,subprocess,os,random,re,statistics
old=sys.argv[1]
cases=[s.split('\t') for s in Path('deep-eval.tsv').read_text().splitlines()]
def run(path,qs,deep=True):
    env=dict(os.environ,PROBE='1')
    env.pop('DEEP',None)
    if deep:env['DEEP']='1'
    s=subprocess.check_output(['bash','check.sh'],cwd=path,text=True,input=''.join(q+'\n' for q in qs),env=env)
    result=[l.split(' | ',1)[1] for l in s.splitlines() if ' | ' in l]
    assert len(qs)==len(result)
    return result
qs=[q for q,_ in cases]*20
assert max(map(len,qs))<=28
def loops(s):
    w=s.split()
    return len(set(zip(w,w[1:],w[2:])))<len(w)-2
groups=[]
for path in (old,'.'):
    replies=run(path,qs)
    print(path,'hits',sum(bool(re.search(r'\b(?:'+pat+r')S?\b',r)) for (_,pat),r in zip(cases*20,replies)),
          'of',len(qs),'unique',len(set(replies)),'loops',sum(map(loops,replies)),
          'median words',statistics.median(len(s.split()) for s in replies))
    groups.append(replies)
    if '--save' in sys.argv:
        Path('deep-current.txt' if path=='.' else 'deep-old.txt').write_text('\n'.join(replies)+'\n')
rng=random.Random(702)
review=['# Which reply sounds more like IRIS?', '', 'For each pair, pick the reply that makes sense and still surprises you. A tie or neither is fine. The key is at the end. Each column is randomized per row.', '', '| Prompt | A | B |','|---|---|---|']
key=[]
for i,(q,_) in enumerate(cases):
    pair=[g[i] for g in groups]
    rng.shuffle(pair)
    print(q,*pair,sep=' | ')
    review.append('| '+q+' | '+' | '.join(pair)+' |')
    key.append('AB'[pair.index(groups[1][i])])
if '--save' in sys.argv:
    review.extend(['','<details><summary>New model answer key</summary>','',' '.join(key),'','</details>',''])
    Path('DEEP-PAIRS.md').write_text('\n'.join(review))
keeper=['WHO IS THE KEEPER','CAN HE HEAR YOU','IS HE DEAD']*40
assert run(old,keeper)==run('.',keeper)
free=Path('neural-prompts.txt').read_text().splitlines()*10+qs
assert run(old,free,False)==run('.',free,False)
print('identical',len(keeper),'Keeper and',len(free),'Free Chat replies')
# Pronoun probes. The second prompt has no noun from the first.
follow=[('DOG','DOG'),('STAR','STAR'),('RADIO','RADIO'),('MOON','MOON'),('BOOK','BOOK'),('TREE','TREE'),('FLOWER','FLOWER'),('SHIP','SHIP')]
stream=[s for noun,_ in follow for s in ('I FOUND A '+noun,'CAN YOU SEE IT')]*12
for path in (old,'.'):
    out=run(path,stream)[1::2]
    print(path,'pronoun echoes',sum(bool(re.search(r'\b'+key+r'S?\b',s)) for (_,key),s in zip(follow*12,out)),'of',len(out))
