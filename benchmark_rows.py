"""Shared set of complete-word reference replies."""
from train_recurrent import *
setup=Path('learn_chat.py').read_text().split('A=torch.nn.Parameter')[0].replace('Path("examples.json")','(ROOT/"examples.json")')
scope={'ROOT':ROOT}
exec(setup,scope)
seen=set()
data=[]
for prompt,words in test:
    line=' '.join(words)
    if line in seen or line in scope['originals'] or not all(ids.get(w,N)<3072 for w in words):continue
    seen.add(line)
    data.append(article(prompt,words))
