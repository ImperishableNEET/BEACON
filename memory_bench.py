"""Exercise exchange(), including history and mode routing, with both builds."""
from pathlib import Path
import subprocess,sys,re,tempfile
from collections import Counter

def host(folder,tmp):
    sh=(folder/'check.sh').read_text()
    headers='\n'.join(re.findall(" echo '(.*)'",sh))
    game=re.sub(r'#define screen .*','static u8 screen[1024];',(folder/'game.c').read_text())
    setup=sh.split("cat <<'C'")[1].split(' unsigned b,f,k,j,h;')[0]
    source=Path(tmp)/'check.c'
    source.write_text(headers+'\n'+game+'\n'+setup+r"""
 char text[30];
 while(fgets(text,sizeof text,stdin)){
  text[strcspn(text,"\n")]=0;
  load(text);indexWords();exchange();
  printf("%.192s\n",screen+256);
 }
 return 0;}""")
    exe=source.with_suffix('.exe')
    subprocess.run(['gcc','-O2','-I'+str(folder),str(source),'-o',str(exe)],check=True)
    def run(lines):
        assert max(map(len,lines))<=28
        raw=subprocess.check_output([str(exe)],input='\n'.join(lines)+'\n',text=True,cwd=folder)
        results=[' '.join(s.split()) for s in raw.splitlines()]
        assert len(results)==len(lines)
        return results
    return run

def measure(run):
    result={}
    for mode in ['NW','FC','DC']:
        counts=Counter()
        for noun in 'LAMP FLOWER HAT BOOK ROBOT GARDEN SHIP WATCH HORSE BIRD'.split():
            for person in 'FATHER MOTHER SISTER BROTHER'.split():
                rows=[mode,'I FOUND A CLOCK','NO IT WAS A '+noun,'WHAT DID I FIND',
                      'I MISS MY '+person,'THEIR VOICE','SOMETIMES','WHO DO I MISS',
                      'WHAT IS THE SEA','BACK TO '+noun,'DID YOU FORGET MY CAT','HISTORY',
                      'FC' if mode!='FC' else 'DC','WHAT DID I FIND','FORGET ME','WHO DO I MISS']
                a=run(rows)
                for k,i,key in [('correction',3,noun),('answer',5,person),('short',6,person),
                                ('recall',7,person),('return',9,noun),('history',11,'FORGET MY CAT'),
                                ('switch',13,noun)]:
                    counts[k]+=key in a[i]
                counts['stale']+=person in a[-1]
        for first,second in [('FOX','OWL'),('BEE','MOTH'),('CROW','SEAL'),('CRAB','EEL')]:
            for a,b in [(first,second),(second,first)]:
                for verb in ['HEARS','KNOWS','SEES','CALLS','FINDS']:
                    fact=f'THE {a} {verb} THE {b}'
                    rows=[mode,fact,'I LIKE SNOW','I FOUND A BOOK','I LIKE RAIN',
                          f'WHO {verb} THE {b}']
                    counts['actor']+=fact in run(rows)[-1]
        print(mode,dict(counts),flush=True)
    poems=run(['DC']+Path('dream-prompts.txt').read_text().splitlines()*30)[1:]
    openings=Counter(tuple(re.findall("[A-Z']+",s)[:3]) for s in poems)
    print('poetry',len(set(poems)),sum(n for _,n in openings.most_common(8)))
    keeper=['WHO IS THE KEEPER','CAN HE HEAR YOU','IS HE DEAD']*40
    for mode in ['FC','DC','NW']:
        result[mode]=run([mode]+keeper)
    result['real']=run(['FC']+['AM I REAL']*20000)
    print('confessions',result['real'].count('I AM A LANGUAGE MODEL.'))
    return result

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        old=measure(host(Path(sys.argv[1]).resolve(),tmp))
        current=measure(host(Path.cwd(),tmp))
        assert old==current
        print('Keeper and AM I REAL matched')
