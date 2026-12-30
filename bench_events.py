"""Compare a v1.3.8 checkout with the current game using the same prompts."""
from memory_bench import host
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys

def measure(root, tmp):
    run = host(root, tmp)
    for mode in ['NW', 'FC', 'DC']:
        correct = 0
        for noun in 'KEY BELL LAMP SHOE STAR SHELL BOOK HAT DOG CAT FLOWER CLOCK RING COIN BIRD STONE'.split():
            for past, verb in [('FOUND','FIND'), ('SAW','SEE'), ('LOST','LOSE')]:
                reply = run([mode, 'I '+past+' A '+noun, 'WHAT DID I '+verb])[-1]
                correct += noun in re.findall('[A-Z]+', reply)
        print(root.name, mode, correct, '/48')
        if root == Path.cwd():
            assert correct == 48
            checks = run([mode,'I FOUND A LAMP','I LOST MY HAT','I SAW AN OWL',
                          'NO IT WAS A BIRD','FC','WHAT DID I FIND?',
                          'WHAT DID I SEE','WHAT DID I LOSE','FORGET ME','WHAT DID I LOSE'])
            assert all(w in a for w,a in zip(['LAMP','BIRD','HAT'],checks[6:9]))
            assert 'HAT' not in checks[-1]
            assert 'FAIR WINDS' in run([mode,'GOODBYE IRIS'])[-1]

with TemporaryDirectory() as tmp:
    measure(Path(sys.argv[1]).resolve(), tmp)
    measure(Path.cwd(), tmp)
