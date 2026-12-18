"""Read SAMPLES=1 bash check.sh output on stdin. Reconstruct training text without training."""
import sys,random
from pathlib import Path
source=Path('train.py').read_text()
exec(source[source.index('rng='):source.index('L=max(')])
training={' '.join(vocab[i] for i in row[3:]).replace(' .','.') for row in samples}
texts=set()
correct=total=0
for line in sys.stdin:
 if not line.startswith('SAMPLE '):continue
 _,theme,text=line.strip().split(' ',2)
 texts.add(text)
 for w in text.replace('.','').split():
  for col in groups.values():
   if w in col:
    total+=1
    correct+=col[int(theme)-1]==w
print(len(texts),'distinct,',len(texts-training),'absent from training,',correct,total,'theme hits / classified words')
