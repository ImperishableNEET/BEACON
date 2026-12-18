"""Run the native SA-1 batch worker against a byte-level reference."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CASES = [(0, 0), (1, 0), (1, 128), (127, 0), (128, 0), (255, 0), (256, 0),
         (1023, 0), (1024, 128), (2048, 0), (3071, 0), (1, 0x1d00)]
PROBE = """
 {
 static const token inputs[][2]={{CASES}};
 volatile unsigned char *result=(volatile unsigned char*)0x1200;
 u8 i,j,count;
 for(i=0;i<sizeof inputs/sizeof inputs[0];i++){
  do{frame();}while(!(pad&0x1000));
  context[0]=inputs[i][0];context[1]=1;context[2]=127;context[3]=128;
  cue=inputs[i][1];makeHidden();
  result[1]=scoreBatch(context[0]);
  bank=229+(context[0]>>7);
  count=farRead((context[0]&127)*256u);
  result[2]=count;
  for(j=0;j<count*2;j++){
   result[3+j]=((volatile u8*)0x3300)[j];
   result[257+j]=((volatile u8*)0x3200)[j];
  }
  result[0]=i+1;
  do{frame();}while(pad&0x1000);
 }
 do{frame();}while(!(pad&0x1000));
 *(volatile u8*)0x2200=0x20;
 result[1]=scoreBatch(1);
 result[0]=255;
 for(;;)frame();
 }
"""

def row(model, block, token):
    offset = block * 32768 + token * 128
    return model[offset:offset+128]

def expected(model, previous, cue):
    rows = [row(model, i*12, token)
            for i,token in enumerate([previous,1,127,128])]
    rows.append(row(model, 89 if cue>=256 else 60, cue&255))
    hidden = [max(0,min(15,(sum(values)-124)//2)) for values in zip(*rows)]
    offset = 64*32768 + previous*256
    count = model[offset]
    tokens = model[offset+1:offset+1+count*2]
    scores = bytearray()
    for i in range(0, len(tokens), 2):
        token = int.from_bytes(tokens[i:i+2],"little")
        score = sum(a*b for a,b in zip(hidden,row(model,48,token)))
        scores.extend(score.to_bytes(2,"little"))
    return tokens, scores

def main():
    sys.argv[1] = str(Path(sys.argv[1]).resolve())
    model = (ROOT/"chat.bin").read_bytes()
    harness = (ROOT/"test.py").read_text().split("run(30)",1)[0]
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        names = ("game.c boot.s infer.s chat.s build.sh rom.cfg audio.py "
                 "iris.bin world.bin chat.bin tiles.bin sea.attr sea.pal sea.bin replies.txt notices.py LICENSE")
        for name in names.split():
            shutil.copyfile(ROOT/name,temp/name)
        for path in ROOT.glob("*.h"):
            shutil.copyfile(path,temp/path.name)
        shutil.copytree(ROOT/"audio",temp/"audio")
        game = temp/"game.c"
        src = game.read_text()
        at = src.index(" for(;;){",src.index("void game(void)"))
        probe = PROBE.replace("{CASES}",",".join("{%d,%d}"%case for case in CASES))
        game.write_text(src[:at]+probe+src[at:])
        subprocess.run(["bash","build.sh"],cwd=temp,check=True)
        os.chdir(temp)
        try:
            emu = {"__name__":"batch_probe"}
            exec(harness,emu)
            emu["run"](30)
            address = emu["l"].retro_get_memory_data(2)+0x1200
            read = lambda: emu["c"].string_at(address,511)
            total=0
            for index,(previous,cue) in enumerate(CASES,1):
                emu["press"](3)
                got = read()
                assert got[:2]==bytes((index,1)), (index,got[:3])
                tokens,scores=expected(model,previous,cue)
                assert got[2]==len(tokens)//2, (previous,cue,got[2])
                assert got[3:3+len(tokens)]==tokens, (previous,cue)
                assert got[257:257+len(scores)]==scores, (previous,cue)
                total+=len(tokens)//2
            emu["press"](3)
            assert read()[0]!=255, "Timeout returned too soon"
            emu["run"](40)
            assert read()[:2]==b"\xff\0", "Timed-out worker failed to return control"
            print(f"{total} exact scores across {len(CASES)} batches. Worker timeout recovered.")
        finally:
            os.chdir(ROOT)
    emu["finish"]()

if __name__=="__main__":
    main()
