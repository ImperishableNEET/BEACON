"""Compare a v1.3.8 checkout with the current game using the same prompts."""
from memory_bench import host
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys

def measure(root, tmp):
    run = host(root, tmp)
    for mode in ['NW', 'FC', 'DC']:
        correct = immediate = 0
        for noun in 'KEY BELL LAMP SHOE STAR SHELL BOOK HAT DOG CAT FLOWER CLOCK RING COIN BIRD STONE'.split():
            for past, verb in [('FOUND','FIND'), ('SAW','SEE'), ('LOST','LOSE')]:
                first, reply = run([mode, 'I '+past+' A '+noun, 'WHAT DID I '+verb])[-2:]
                immediate += noun in re.findall('[A-Z]+', first)
                correct += noun in re.findall('[A-Z]+', reply)
        print(root.name, mode, 'immediate', immediate, 'recall', correct, '/48')
        if root == Path.cwd():
            assert correct == 48
            if mode != 'DC':
                assert immediate == 48
            rows = Path('replies.txt').read_text().splitlines()
            prompts = []
            expected = []
            for i in range(40, 64, 2):
                for phrase in rows[i].split('|'):
                    prompts.append(phrase)
                    expected.append(rows[i+1])
            assert run([mode]+prompts)[1:] == expected
            assert 'WEATHER REPORT' not in run([mode,'I FOUND A DAMN KEY'])[-1]
            checks = run([mode,'I FOUND A LAMP','I LOST MY HAT','I SAW AN OWL',
                          'NO IT WAS A BIRD','FC','WHAT DID I FIND?',
                          'WHAT DID I SEE','WHAT DID I LOSE','FORGET ME','WHAT DID I LOSE'])
            assert all(w in a for w,a in zip(['LAMP','BIRD','HAT'],checks[6:9]))
            assert 'HAT' not in checks[-1]
            if mode != 'DC':
                log = run([mode, 'I FOUND A KEY','I SAW AN OWL','I LOST MY HAT',
                           'I FOUND OUT THE TRUTH','I SAW YOU','WHAT DID I FIND',
                           'WHAT DID I SEE','WHAT DID I LOSE','I LOST MY MIND LAST NIGHT',
                           'WHAT DID I LOSE','I LOVE YOU IRIS'])
                assert all(w in a for w,a in zip(['KEY','OWL','YOUR HAT'],log[1:4]))
                assert all(w in a for w,a in zip(['KEY','OWL','YOUR HAT'],log[6:9]))
                assert log[10].endswith('YOUR MIND.')
                assert 'A IRIS' not in log[11]
            assert 'FAIR WINDS' in run([mode,'GOODBYE IRIS'])[-1]

with TemporaryDirectory() as tmp:
    measure(Path(sys.argv[1]).resolve(), tmp)
    measure(Path.cwd(), tmp)
