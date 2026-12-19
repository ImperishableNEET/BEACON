"""Compile WordNet 3.0 and custom dialogue into 35 indexed LoROM banks."""
from zipfile import ZipFile
import re,struct,collections,pathlib
P=pathlib.Path
z=ZipFile('wordnet.zip')
license=z.read('wordnet/LICENSE')
P('WORDNET-LICENSE.txt').write_bytes(license)
def clean(s):
 return ' '.join(s.upper().replace('_',' ').replace('/',' OR ').split())
entries={}
priority=collections.Counter()
for part in ('noun','verb','adj','adv'):
 records={}
 for raw in z.read('wordnet/data.'+part).decode('latin1').splitlines():
  if not raw[0].isdigit():continue
  left,gloss=raw.split('|',1);f=left.split();n=int(f[3],16)
  names=[clean(w.split('(')[0]) for w in f[4:4+n*2:2]]
  links=f[5+n*2:]
  records[f[0]]=names,clean(gloss.split(';')[0].split('"')[0]),[links[j+1] for j in range(0,len(links)-3,4) if links[j] in ('@','~','!','@i')]
 for raw in z.read('wordnet/index.'+part).decode('latin1').splitlines():
  if raw.startswith(' '):continue
  f=raw.split();word=clean(f[0]);count=int(f[2])
  if not re.fullmatch('[A-Z][A-Z0-9 +.-]{1,23}',word):continue
  rank=int(f[-count-1])*100+count*3-len(word)-30*word.count(' ')+(part=='noun')*5
  if word in entries and priority[word]>=rank:continue
  names,desc,links=records[f[-count]]
  if len(desc)<5:continue
  related=[s for s in names if s!=word]+[records[x][0][0] for x in links if x in records]
  nxt=next((s for s in related if s!=word and len(s)<21),'')
  entries[word]=(desc,nxt);priority[word]=rank
for row in P('talk.txt').read_text().splitlines():
 if not row:continue
 keys,a,b=row.upper().split('|')
 for key in keys.split(','):
  entries[key]=(a,chr(1)+b);priority[key]=99999
# Words from IRIS's own world rank too low in WordNet to survive packing.
entries['IRIS']=("I'M IRIS, THE LIGHTHOUSE COMPUTER. THE KEEPER LEFT ME HIS RADIO AND HIS BAD HABITS.",
 chr(1)+'AN IRIS IS ALSO THE PART OF AN EYE THAT DECIDES HOW MUCH LIGHT GETS IN.')
entries['HULL']=('THE MAIN BODY OF A BOAT OR SHIP.','SHIP')
entries['BUOY']=('A FLOATING MARKER THAT GUIDES BOATS OR WARNS OF DANGER.','BEACON')
for word in 'LIGHTHOUSE IRIS BOWLINE FOGHORN BUOY LIFEBOAT HULL SOS'.split():priority[word]=99998
def hashkey(s):
 h=0
 for c in s.encode():h=(h*31+c)&65535
 return h
banks=[[] for _ in range(35)]
sizes=[769]*35
sizes[0]+=len(license)+2
for word in sorted(entries,key=lambda w:-priority[w]):
 desc,rel=entries[word]
 if len(desc)>109:desc=desc[:106].rsplit(' ',1)[0]+'...'
 raw=(word+'\0'+desc+'\0'+rel+'\0').encode('ascii','replace')
 h=hashkey(word);bank=(h&255)%35
 if sizes[bank]+len(raw)+1<=32768:
  banks[bank].append((h>>8,bytes([len(raw)+1])+raw));sizes[bank]+=len(raw)+1
out=bytearray()
for i,items in enumerate(banks):
 data=bytearray(512)
 if i==0:data+=license+b'\0'
 grouped=collections.defaultdict(list)
 for h,b in items:grouped[h].append(b)
 for j in range(256):
  struct.pack_into('<H',data,j*2,len(data))
  data+=b''.join(grouped[j])+b'\0'
 assert len(data)<=32768
 out+=data.ljust(32768,b'\xff')
P('world.bin').write_bytes(out)
print(sum(map(len,banks)), 'entries;',len(out)-sum(sizes),'bytes spare')
