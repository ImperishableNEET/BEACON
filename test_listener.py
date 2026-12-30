"""Compare released and new host decoders, including lexical ablations. Requires GCC."""
from pathlib import Path
import tempfile,subprocess,os,re,sys
from itertools import combinations

def probe(folder,work,ablation):
    harness=(folder/'check.sh').read_text()
    source=(folder/'game.c').read_text()
    chat=(folder/'chat.h').read_text()
    rec=(folder/'recurrent.h').read_text()
    if ablation=='no focus':
        rec=rec.replace('if(t==deepFocus[0]', 'if(0 && (t==deepFocus[0]').replace('t==deepFocus[2]){','t==deepFocus[2])){')
        assert 'if(0 &&' in rec
    if ablation in ('no focus','static lists'):
        rec=rec.replace('if(decoder)adaptCandidates(prev);','projectedFocus=0;')
    if ablation in ('no adapter','no readout'):
        rec=rec.replace(' readAttention();','')
    if ablation=='no adapter':
        listener=(folder/'listener.h').read_text()
        assert '+(sum>>6)' in listener
        rec=rec.replace('#include "listener.h"',listener.replace('+(sum>>6)',''))
    source=source.replace('#include "chat.h"',chat.replace('#include "recurrent.h"',rec))
    source=re.sub(r'#define screen .*','static u8 screen[1024];',source)
    headers='\n'.join(re.findall(" echo '(.*)'",harness))
    tail=harness.split("cat <<'C'")[1].split('\nC\n')[0]
    if ablation=='order':
        # Cold prompts, before focus bonuses or candidate pruning. Compare the
        # next-word preference after supplying the prefix THE in both directions.
        tail=tail.replace('load(s);indexWords();chat();', """
          load(s);indexWords();chatting=0;encodePrompt();seedDeep();
          for(int i=0;i<32;i++)printf("%d ",gruState[i]);
          advanceState(1);advanceState(25);
          for(unsigned t=0;t<3072;t++)printf("%d ",recurrentDot(t));
          """).replace('printf("%s | %s', 'printf(" | %s%s')
    code=work/'host.c'
    code.write_text(headers+'\n'+source+'\n'+tail)
    exe=work/'host.exe'
    subprocess.run(['gcc','-O2','-I'+str(folder),str(code),'-o',str(exe)],check=True)
    def run(rows):
        out=subprocess.check_output([str(exe)],input='\n'.join(rows)+'\n',text=True,
                                    cwd=folder,env=dict(os.environ,PROBE='1',DEEP='1'))
        if ablation=='order':
            return [list(map(int,line.split(' | ')[0].split())) for line in out.splitlines() if ' | ' in line]
        results=[line.split(' | ',1)[1] for line in out.splitlines() if ' | ' in line]
        assert len(rows)==len(results)
        return results
    return run

def mentions(run,items):
    answers=run([q for q,_ in items])
    return sum(bool(re.search(r'\b(?:'+term+r')S?\b',a)) for a,(_,term) in zip(answers,items))

if __name__=='__main__':
    old=Path(sys.argv[1]).resolve()
    new=Path.cwd()
    standard=[line.split('\t') for line in Path('deep-eval.tsv').read_text().splitlines()]*25
    nouns='BRIDGE FLOWER TOWER ISLAND SHADOW WINDOW DOOR GARDEN ROAD CANDLE TREE CLOUD MIRROR ROOM LIGHT SHIP VOICE SONG STORM MOON'.split()
    fresh=[(pattern.replace('@',w),w) for pattern in
           ['HAS MY @ GONE QUIET','A @ WOKE ME UP','I WOULD SAVE THE @',
            'THE @ WAS NEVER MINE','WHY PAINT A @ BLUE','I CAN STILL SEE A @'] for w in nouns]
    rare=[(q.replace('@',w),w) for w in
          'CLOCK DOCTOR METAL WINTER TRAIN ENGINE ROBOT BOX KING BATTERY CAMERA ALIEN BED CAR PARK'.split()
          for q in ['I REMEMBER THE @','I FOUND A @','I DREAM OF A @','WHAT ABOUT MY @']]
    assert max(len(q) for q,_ in fresh)<=28
    follow='DOG STAR RADIO MOON BOOK TREE FLOWER SHIP'.split()*12
    stream=[q for w in follow for q in ['I FOUND A '+w,'CAN YOU SEE IT']]
    with tempfile.TemporaryDirectory() as tmp:
        blob=(old/'chat.bin').read_bytes()
        vocab=[blob[off:off+24].rstrip(bytes(1)).decode() for i in range(3072)
               for off in [(61+i//1024)*32768+24*(i%1024)]]
        assert vocab[25]=='THE'
        names='DOG CAT BIRD MAN GIRL BOY CHILD KING DOCTOR ROBOT'.split()
        swaps=[(a,b,v) for a,b in combinations(names,2) for v in ('SEES','HEARS','FINDS')]
        prompts=[f'THE {x} {v} THE {y}' for a,b,v in swaps for x,y in [(a,b),(b,a)]]
        for folder in [old,new]:
            scores=probe(folder,Path(tmp),'order')(prompts+['THE CAT BIT THE BAT','THE BAT BIT THE CAT'])
            wins=ties=0
            for (a,b,v),left,right in zip(swaps,scores[::2],scores[1::2]):
                i,j=32+vocab.index(a),32+vocab.index(b)
                change=left[i]-left[j]-right[i]+right[j]
                wins+=change>0
                ties+=change==0
            print(folder.name,'subject preference shifts',wins,'ties',ties,'of',len(swaps),
                  'cat/bat differing dimensions',sum(x!=y for x,y in zip(scores[-2][:32],scores[-1][:32])))
        for folder,ablation in [(old,'full'),(old,'no focus'),(new,'no adapter'),
                                (new,'no readout'),(new,'static lists'),(new,'no focus'),(new,'full')]:
            run=probe(folder,Path(tmp),ablation)
            echoes=sum(bool(re.search(r'\b'+w+r'S?\b',r)) for w,r in zip(follow,run(stream)[1::2]))
            print(folder.name,ablation,mentions(run,standard),mentions(run,fresh),mentions(run,rare),echoes)
