"""Exact normalized reply overlap. Pass the training directory followed by reply files."""
from voice import *
pool={tuple(seq[1:-1]) for _,seq in mix+voice}
for file in sys.argv[2:]:
    lines=Path(file).read_text().splitlines()
    hits=sum(tuple(encode(re.findall("[A-Z']+|[.,?]",s))) in pool for s in lines)
    print(file,hits,len(lines))
