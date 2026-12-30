# Host-only diagnostics of prefix routing and secondary attention.
import shutil
from memory_bench import *
with tempfile.TemporaryDirectory() as tmp:
    dst=Path(tmp)
    for f in Path.cwd().iterdir():
        if f.suffix in ['.c','.h','.inc','.sh','.bin','.sfc','.txt']:shutil.copy(f,dst)
    p=dst/'recall.h'
    p.write_text(p.read_text().replace('if(top>1536)subjectVector(second,other);',
      'fprintf(stderr,"source %d second %d score %d prefix %d\\n",source,second,top,fallback[source]); if(top>1536)subjectVector(second,other);'))
    run=host(dst,tmp)
    for a,b in [('CLOCK','WATCH'),('RADIO','SONG'),('SHIP','BOAT'),('CLOCK','BOOK'),('GUITARIST','STONE'),('CLOCKWORK','BOOK')]:
        print(a,b,flush=True)
        print(run(['DC','I FOUND A '+a,'AND THEN','I SAW A '+b,'WHAT DID I FIND','WHY']),flush=True)
