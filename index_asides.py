"""Index parser alternatives by initial and length. Exact matching follows."""
from pathlib import Path

rows = Path('replies.txt').read_text().splitlines()
assert len(rows) == 64
masks = [0] * 128
for group, row in enumerate(rows[40::2]):
    for phrase in row.split('|'):
        assert 0 < len(phrase) <= 28
        masks[(ord(phrase[0]) * 7 + len(phrase)) % 128] |= 1 << group
Path('asides.inc').write_bytes((','.join(map(str,masks))+'\n').encode())
