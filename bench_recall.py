"""Forced-history neural test and actual Deep Chat detours. Run with a v1.3.2 tree."""
from memory_bench import host,Path,sys,subprocess,tempfile,re
from itertools import combinations
import numpy as np

blob=Path('chat.bin').read_bytes()
vocab=[blob[61*32768+i//1024*32768+i%1024*24:61*32768+i//1024*32768+i%1024*24+24].strip(b'\0').decode() for i in range(3072)]
names='KING DOCTOR ROBOT TREE BIRD CLOCK FISH BEAR STAR MAN WOMAN MOUSE'.split()
qs=['WHERE IS IT','WHERE DID IT GO','CAN YOU STILL SEE IT','WHERE HAS IT GONE','IS IT STILL HERE','WHAT BECAME OF IT','CAN YOU FIND IT','IS IT NEARBY','IS IT FAR AWAY','WHICH WAY DID IT GO']
images=['WHAT WAS THERE','WHAT DID YOU SEE','WHAT DID YOU NOTICE','WHAT WAS IN THE ROOM','WHAT DID YOU FIND','WHAT DID YOU HEAR','WHAT WAS IT','WHAT DID YOU MEAN','WHAT WAS THERE AGAIN','WHAT DID YOU SPOT']
def raw(folder,tmp):
    chain="--chain" in sys.argv
    sh=(folder/'check.sh').read_text()
    headers='\n'.join(re.findall(" echo '(.*)'",sh))
    game=re.sub(r'#define screen .*','static u8 screen[1024];',(folder/'game.c').read_text())
    setup=sh.split("cat <<'C'")[1].split(' unsigned b,f,k,j,h;')[0]
    src=Path(tmp)/'raw.c'
    src.write_text(headers+'\n#include <math.h>\n'+game+'\n'+setup+r"""
 char prompt[30];int word,n,i,j,prev;
 recurrentOnly=1;
 while(scanf("%d %d %[^\n]",&n,&word,prompt)==3){
  load(prompt);indexWords();encodePrompt();
  memoryRoute=chatting && (has("IT")||has("THEM")||has("THEY")||has("MEANT")||has("THERE")||has("ACTUALLY"))?route():1;
#ifdef RECALL
  memset(deepFocus,0,sizeof deepFocus);
  deepFocus[0]=n>0 && !has("AWAKE")?word:0;
  queryRecall();
#endif
  seedDeep();prev=1;
  for(i=0;i<n;i++){
   int next;scanf("%d",&next);
   advanceState(prev);prev=next;
  }
  if(n>0)advanceState(prev);
#ifdef RECALL
  if(n>0){countDeep=1;sequence[0]=word;saveImage();}
#endif
  chatting=1;
  if(n<0){
   int targets[4]={25,word,3,0};
   for(i=0;i<4;i++){
   advanceState(prev);prev=targets[i];
   for(j=0;j<32;j++)printf("%d ",activation[j]);
   puts("");}chatting=0;
  }
 }
 return 0;}""")
    exe=src.with_suffix('.exe')
    flags=['-DRECALL'] if (folder/'recall.h').exists() else []
    subprocess.run(['gcc','-I'+str(folder),*flags,'-O2',str(src),'-o',str(exe)],check=True)
    batch=[]
    for group in (qs,images):
        for q in group:
            for x in names:
                w=vocab.index(x)
                prior='I SAW THE '+x if group==qs else 'ARE YOU AWAKE'
                seq=' '.join(str(vocab.index(t)) for t in ['THERE','WAS','A',x,'.'])
                for t in names:
                    batch.append(f'5 {w} {prior}\n{seq}\n-1 {vocab.index(t)} {q}\n')
    if chain:
        batch=[]
        neutral=' '.join(str(vocab.index(t)) for t in ['THERE','WAS','A','BOOK','.'])
        for depth in [1,2]:
            for q in ['AND THEN','WHY','IS IT STILL THERE','WHAT NEXT','HOW SO','WHERE IS IT','CAN YOU SEE IT','WHAT ABOUT IT','THEN WHAT','WHY IS THAT']:
                for x in names:
                    w=vocab.index(x)
                    for t in names:
                        history=f'5 {w} I FOUND A {x}\n{neutral}\n'
                        for turn in ['WHAT DID I FIND','AND THEN'][:depth]:
                            history+=f'5 0 {turn}\n{neutral}\n'
                        batch.append(history+f'-1 {vocab.index(t)} {q}\n')
    if "--images" in sys.argv:
        batch=[]
        keys="CLOCK BOOK BIRD RADIO TREE SHIP DOOR STAR DOG TRAIN STONE HOUSE".split()
        if "--novel" in sys.argv:
            keys="HOUR PAGE PLANE MUSIC WOOD FISH WALL PLANET PET CITY MOUNTAIN BED".split()
        print("OOV",[x for x in keys if x not in vocab])
        neutral=' '.join(str(vocab.index(t)) for t in ['THERE','WAS','A','BOOK','.'])
        groups=["TIME STORY SKY SOUND GARDEN WATER ROOM NIGHT FRIEND ROAD EARTH HOME","HAND VOICE WIND SONG RAIN SHORE WINDOW DARK HEART WORLD WAVES DOOR"]
        if "--fresh" in sys.argv:
            assert "--drift" in sys.argv
            words,groups[0]=Path('unseen-images.txt').read_text().splitlines()
            keys=words.split()
        if "--drift" in sys.argv:groups[1]=groups[0]
        for depth,targets in enumerate(groups):
            for q in ['AND THEN','WHY','IS IT STILL THERE','WHAT NEXT','HOW SO','WHERE IS IT','CAN YOU SEE IT','WHAT ABOUT IT','THEN WHAT','WHY IS THAT']:
                for x in keys:
                    w=vocab.index(x)
                    for t in targets.split():
                        history=f'5 {w} I FOUND A {x}\n{neutral}\n'
                        if depth and "--drift" in sys.argv:
                            history+=(f'5 0 AND THEN\n{neutral}\n')*3
                        elif depth:history+=f'5 0 WHAT DID I FIND\n{neutral}\n'
                        batch.append(history+f'-1 {vocab.index(t)} {q}\n')
    data=subprocess.check_output([str(exe)],cwd=folder,input=''.join(batch),text=True)
    h=np.fromstring(data,sep=' ').reshape(-1,4,32)
    out=np.frombuffer(blob,np.int8,4096*32,84*32768).reshape(4096,32)
    logits=h@out.astype(float).T/128
    targets=np.array([[25,vocab.index(t),3,0] for t in names]*240)
    if "--images" in sys.argv:
        targets=np.array([[25,vocab.index(t),3,0] for group in groups for _ in range(120) for t in group.split()])
    logp=np.take_along_axis(logits,targets[:,:,None],2)[:,:,0]-np.log(np.exp(logits).sum(2))
    m=logp.sum(1).reshape(20,12,12)
    for part in (m[:10],m[10:]):
        gaps=np.array([part[:,i,i]+part[:,j,j]-part[:,i,j]-part[:,j,i] for i,j in combinations(range(12),2)])
        print((gaps>1e-7).sum(0),int((gaps>1e-7).sum()),int((abs(gaps)<1e-7).sum()))
with tempfile.TemporaryDirectory() as tmp:
    for folder in [Path(sys.argv[1]).resolve(),Path.cwd()]:
        print(folder.name,flush=True)
        raw(folder,tmp)
        if "--chain" in sys.argv or "--images" in sys.argv:continue
        run=host(folder,tmp)
        for question in ['WHAT DID I PICK UP','WHAT HAD I FOUND','WHAT DID I FIND EARLIER',
                         'WHAT THING DID I FIND','REMIND ME WHAT I FOUND','WHAT WAS I CARRYING',
                         'WHAT DID I LOSE','WHAT IS THE SEA LIKE']:
            turns=[['DC','I FOUND A '+x,'I SAW A FLOWER','I LOST A BOOK',question] for x in names]
            replies=[run(turn)[-1] for turn in turns]
            print(question,sum(bool(re.search(r'\b'+x+r'\b',s)) for x,s in zip(names,replies)),
                  'book',sum('BOOK' in s.split('.') [0].split() for s in replies))
