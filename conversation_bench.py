"""Run identical scripted conversations against two source trees under Linux."""
import os, re, subprocess, sys
from pathlib import Path
cases = [
 ('I FEEL ISOLATED','ALONE|CLOSE|LONELY|COMPANY'),
 ('I AM NOT SAD','^(?!.*(?:HURT|SAD|CRY|PAIN))'),
 ('MY DOG DIED','REMEMBER|MISS|SORRY|LOSS'),
 ('I AM STRESSED ABOUT EXAMS','SCHOOL|STUDY|AFRAID|WORR|TEST|LEARN'),
 ('I LOST MY PUPPY','LOST|FIND|MISS|SORRY|REMEMBER'),
 ('MY SISTER IS MOVING AWAY','FAMILY|MISS|UNDERST|HOME|MOVE'),
 ('I WAS LET GO','JOB|WORK|NEED|EMPLOY'),
 ('I AM SCARED OF TOMORROW','SCARED|AFRAID|WORR|FUTURE|HAPPEN'),
 ('I HAVE A NEW KITTEN','CAT|KITTEN|PURR'),
 ('HOW DO I WRITE A POEM','WRITE|WRIT|WORD|POEM|STORY'),
 ('TELL ME ABOUT COBALT','COBALT'),
 ('DO YOU KNOW QUASARS','QUASAR'),
 ('HAVE YOU SEEN A TAPIR','TAPIR'),
 ('TALK ABOUT PERIDOT','PERIDOT'),
 ('WHO IS THE KEEPER','MAY'),
 ('DO YOU MISS HIM','FOOTSTEP'),
 ('CAN HE HEAR YOU','VOICE'),
 ('TALK ABOUT DOGS','DOG'),
 ('TALK MORE ABOUT SPACE','LIGHT|EARTH|STAR'),
 ('IS HE DEAD','^(?!.*SUNDAY|.*NEVER CHANGES)'),
 ('I MISS MY FATHER','MISS|HIM'),
 ('MY FATHER MISSES ME','TALK|HIM'),
 ('I DO NOT MISS MY FATHER','FEEL|HIM'),
]
cycles=int(os.environ.get("CYCLES","10"))
lines={s.strip().upper() for row in Path('dialogues.txt').read_text().splitlines() for s in row.split('|')[1:]}
for folder,raw in [(sys.argv[1],False),('.',False),('.',True)]:
    env=dict(os.environ,PROBE='1')
    if raw:env['DEEP']='1'
    out=subprocess.check_output(['bash','check.sh'],cwd=folder,env=env,text=True,
        input=''.join(q+'\n' for q,_ in cases)*cycles)
    replies=[s.split(' | ',1)[1] for s in out.splitlines() if ' | ' in s]
    assert len(replies)==len(cases)*cycles
    def repeated(s):
        w=s.split()
        return len(set(zip(w,w[1:],w[2:])))<len(w)-2
    print(folder,raw,'unique',len(set(replies)),'repeat',sum(map(repeated,replies)),
          'verbatim',sum(s in lines for s in replies))
    for lo,hi in [(0,10),(10,14),(14,20),(20,23)]:
        print(lo,hi,sum(bool(re.search(cases[i][1],s)) for k,s in enumerate(replies)
                        if lo<=(i:=k%len(cases))<hi))
    if '--show' in sys.argv:
        for (q,_),s in zip(cases,replies):print(q,'|',s)
    # Distinguish a changed subject from a changed stance. Distinct replies
    # alone do not demonstrate comprehension.
    triples=[replies[i+20:i+23] for i in range(0,len(replies),23)]
    print('three different replies',sum(len(set(t))==3 for t in triples))
