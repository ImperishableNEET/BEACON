from memory_bench import *
import shutil
pairs=[('CLOCK','TIME HANDS HOUR WAITING LATE STILL'),('BOOK','WORDS STORY LETTER READ PAPER NAME'),('BIRD','FLY SKY WIND AIR FREE AWAY'),('RADIO','VOICE HEAR SONG MUSIC SOUND QUIET'),('TREE','GREEN LEAVES FOREST ROOTS GROUND EARTH'),('SHIP','WATER SEA SHORE WAVES RETURN HOME'),('DOOR','ROOM OPEN HOUSE INSIDE EMPTY ALONE'),('STAR','LIGHT NIGHT DARK SKY DREAM SLEEP')]
# Reference off removes the pointer; Afterimage off zeros its GRU read.
# Each prompt replays the same prefix. The last three counts exclude that repeated first answer.
for root in [Path(sys.argv[1]).resolve(),Path.cwd()]:
 for off in (False,True):
  with tempfile.TemporaryDirectory() as tmp:
    dst=Path(tmp)
    for f in root.iterdir():
        if f.suffix in ['.c','.h','.inc','.sh','.bin','.sfc','.txt']:shutil.copy(f,dst)
    if off:
        p=dst/'recall.h'
        p.write_text(p.read_text().replace('if(readToken)deepFocus[0]=readToken;', 'if(readToken)memset(deepFocus,0,sizeof deepFocus);').replace('residual[i]=readToken', 'residual[i]=0').replace('imageQuery[8]=readToken','imageQuery[8]=0'))
    run=host(dst,tmp)
    hits=wrong=copies=0; later=[0,0,0]
    for i,(x,words) in enumerate(pairs):
        for q in ['AND THEN','WHY','HOW SO','WHAT NEXT','THEN WHAT','GO ON']:
            a=run(['DC','I FOUND A '+x,'I SAW A FLOWER','I LOST A STONE','WHAT DID I FIND',q,'WHY','AND THEN'])[-4:]
            if q=='AND THEN':print(x,a)
            for j,reply in enumerate(a):
                t=set(re.findall('[A-Z]+',reply))
                hits+=bool(t.intersection(words.split()))
                wrong+=bool(t.intersection(pairs[(i+1)%len(pairs)][1].split()))
                copies+=x in t
                if j:
                    later[0]+=bool(t.intersection(words.split()))
                    later[1]+=bool(t.intersection(pairs[(i+1)%len(pairs)][1].split()))
                    later[2]+=x in t
    print(root.name,off,hits,wrong,copies,later,flush=True)
