import json,gzip,re,hashlib
from collections import Counter
from pathlib import Path
rows={};counts=Counter()
for raw in gzip.open('corpus.gz'):
 d=json.loads(raw)
 if d['lang']=='en' and d.get('text'):rows[d['message_id']]=d
train=[];test=[]
for d in rows.values():
 if d['role']!='assistant' or d.get('parent_id') not in rows:continue
 p=rows[d['parent_id']]['text']
 dest=test if int(hashlib.sha256(d['message_tree_id'].encode()).hexdigest(),16)%20==0 else train
 for line in re.findall(r"[^.!?\n]+[.!?]",d['text']):
  words=re.findall("[A-Z']+|[.,?]",line.upper())
  if 4<=len(words)<=18 and len(line)<=104:
   dest.append((p.upper(),words))
   if dest is train:counts.update(words)
print(len(rows),len(train),len(test))
Path('examples.json').write_text(json.dumps([train,test,counts.most_common(4000)]))
