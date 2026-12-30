import os
import ctypes as c,sys
from PIL import Image
l=c.CDLL(sys.argv[1])
P,U,I,B=c.c_void_p,c.c_uint,c.c_int,c.c_bool
callbacks=[]
def cb(name,fn,r,*args):
 f=c.CFUNCTYPE(r,*args)(fn);callbacks.append(f);getattr(l,'retro_set_'+name)(f)
def env(cmd,p):
 if cmd==10:return True
 return False
def video(p,w,h,pitch):
 global img
 if p:img=(w,h,pitch,c.string_at(p,h*pitch))
button=-1
cb('environment',env,B,U,P)
cb('video_refresh',video,None,P,U,U,c.c_size_t)
cb('input_poll',lambda:None,None)
cb('input_state',lambda p,d,i,b:int(p==0 and (b in button if isinstance(button,tuple) else b==button)),c.c_short,U,U,U,U)
cb('audio_sample',lambda a,b:None,None,c.c_short,c.c_short)
cb('audio_sample_batch',lambda a,b:b,c.c_size_t,P,c.c_size_t)
l.retro_init()
class Game(c.Structure):_fields_=[('path',c.c_char_p),('data',c.c_char_p),('size',c.c_size_t),('meta',P)]
rom=open('Beacon.sfc','rb').read()
assert l.retro_load_game(c.byref(Game(b'Beacon.sfc',rom,len(rom),None)))
l.retro_get_memory_data.restype=P
def finish():
 # These are single-ROM subprocesses. Skip bsnes shutdown callbacks,
 # which can crash after the final successful frame in this core build.
 sys.stdout.flush()
 sys.stderr.flush()
 if os.name=="nt":
  # Avoid the libretro DLL's crashing Windows process-detach handler.
  c.windll.kernel32.TerminateProcess(P(-1),0)
 os._exit(0)
def run(n):
 for i in range(n):l.retro_run()
def press(k):
 global button
 button=k;run(1);button=-1;run(2 if k!=3 else 12)
def show():
 mem=c.string_at(l.retro_get_memory_data(2)+1024,896)
 return mem
def shot():
 w,h,pitch,b=img
 print(w,h,pitch)
 Image.frombytes('RGB',(w,h),b,'raw','BGRX',pitch).save('screen.png')
pos=0
def ask(s,expected):
 global pos
 for ch in s:
  if ch==' ':press(9);continue
  dest="ABCDEFGHIJKLMNOPQRSTUVWXYZ '?-.,".index(ch)
  while pos//8!=dest//8:press(5);pos=(pos+8)%32
  while pos%8!=dest%8:
   step=1 if (dest-pos)%8<=4 else -1
   press(7 if step==1 else 6);pos=(pos&24)|((pos+step)%8)
  press(8)
 assert s.encode() in show()[512:544],show()[512:544]
 global button
 button=3;run(1);button=-1
 for f in range(2,301):
  run(1)
  if show()[514]==95:break
 else:raise AssertionError(s)
 run(2)
 print('frames',f,repr(s))
 print(show()[256:448])
 assert expected.encode() in show()[256:448]
run(30)
if len(sys.argv)>2 and sys.argv[2]=="hybrid":
 for msg,want in [("DC","I CAN HEAR YOU"),("I FOUND A CLOCK","FOUND THE CLOCK"),
                  ("I SAW A FLOWER","FEAR CAME BACK"),("I LOST A BOOK","WONDER ABOUT THE BOOK"),
                  ("WHAT DID I FIND","CLOCK IS STILL"),("AND THEN","ALMOST TOUCH"),
                  ("WHY","SOMETIMES I AM A LIGHT"),("IS IT STILL THERE","THINK ABOUT THE FOG")]:
  ask(msg,want)
 finish()
if len(sys.argv)>2 and sys.argv[2]=="memory":
 for msg,want in [
  ("I FOUND A CLOCK",""),("NO IT WAS A RADIO","RADIO"),("FC","OPEN CHANNEL"),
  ("WHAT DID I FIND","RADIO"),("I MISS MY FATHER","FATHER"),("HIS VOICE","FATHER"),
  ("DC","I CAN HEAR YOU"),("SOMETIMES","FATHER"),("WHO DO I MISS","FATHER"),
  ("THE FOX HEARS THE OWL",""),("I LIKE SNOW","SNOW"),("WHO HEARS THE OWL","FOX"),
  ("WHO IS THE KEEPER","MAY"),("CAN HE HEAR YOU","RADIO"),("IS HE DEAD","ANSWER"),
  ("NW","DREAM"),("FORGET ME","CLEARED"),("HISTORY","NO MESSAGES")]:
  ask(msg,want)
 finish()
if len(sys.argv)>2 and sys.argv[2] in ("chat","unseen","deep","stance","carry"):
 ask("DEEP CHAT" if sys.argv[2] in ("deep","carry") else "FREE CHAT","")
 for q in open("dream-memory.txt" if sys.argv[2]=="carry" else "stance-prompts.txt" if sys.argv[2]=="stance" else "unseen.txt" if sys.argv[2]=="unseen" else "neural-prompts.txt").read().splitlines():
  ask(q,"")
  print("CHAT"," ".join(show()[256:448].decode().split()))
 ask("NIGHT WATCH","BACK ON WATCH")
 finish()
if len(sys.argv)>2 and sys.argv[2]=="echo":
 ask("DEEP CHAT","I CAN HEAR YOU")
 ask("NIGHT WATCH","I HAD A DREAM")
 ask("WHY ARE YOU SAD","")
 for _ in range(12):
  ask("DO YOU HAVE HANDS","")
  text=" ".join(show()[256:448].decode().split())
  assert text and text.count("HAVE HANDS.")<=1 and text.count("FOR A BODY.")<=1
 finish()
if len(sys.argv)>2 and sys.argv[2]=="setting":
 ask("WHO IS IRIS?","KEEPER")
 ask("MORE","EYE")
 for word,part in [("IRIS","KEEPER"),("LIGHTHOUSE","TOWER"),("BOWLINE","KNOT"),
                   ("FOGHORN","WARNING"),("BUOY","MARKER"),("LIFEBOAT","RESCUE"),
                   ("HULL","BODY"),("SOS","DISTRESS")]:
  ask("DEFINE "+word,part)
 last=None
 for _ in range(6):
  ask("SEE AND HEAR","HEARD")
  clues=show()[448:480]
  boat=int(b"BLUE" in clues)+2*int(b"HORN" in clues)
  assert boat!=last
  last=boat
  ask("RESCUE "+["FINCH","TERN","GULL","SWAN"][boat],"ALL SAFE")
  ask("AGAIN","NEW WATCH")
 finish()
if len(sys.argv)>2 and sys.argv[2]=="aliases":
 ask("DC","I CAN HEAR YOU")
 ask("NW","I HAD A DREAM")
 ask("FC","OPEN CHANNEL")
 ask("NW","BACK ON WATCH")
 assert " ".join(show()[256:448].decode().split())=="BACK ON WATCH. ASK ABOUT THE SIGNAL."
 finish()
if len(sys.argv)>2 and sys.argv[2]=="wake":
 def back(expected):
  ask("NIGHT WATCH","BACK ON WATCH")
  assert " ".join(show()[256:448].decode().split())=="BACK ON WATCH. "+expected
  assert b"VHF 16" in show()[224:256]
 normal="ASK ABOUT THE SIGNAL."
 back(normal)
 ask("DEEP CHAT","I CAN HEAR YOU")
 ask("WHO IS THE KEEPER","LEFT IN MAY")
 back("I HAD A DREAM THAT I HAD HANDS.")
 back(normal)
 ask("DEEP CHAT","I CAN HEAR YOU")
 ask("FREE CHAT","OPEN CHANNEL")
 back(normal)
 finish()
if len(sys.argv)>2 and sys.argv[2]=="keeper":
 ask("DEEP CHAT","I CAN HEAR YOU")
 ask("WHO IS THE KEEPER","LEFT IN MAY")
 ask("CAN HE HEAR YOU","HIS VOICE")
 ask("IS HE DEAD","NEVER CHANGES")
 ask("FREE CHAT","OPEN CHANNEL")
 ask("TALK ABOUT DOGS","DOG")
 finish()
if len(sys.argv)>2 and sys.argv[2]=="topics":
 ask("WHO IS THE KEEPER","RETIRED IN MAY")
 ask("MORE","EVERY SUNDAY")
 ask("TELL ME ABOUT THE KEEPER","EVERY SUNDAY")
 ask("FREE CHAT","OPEN CHANNEL")
 ask("TALK ABOUT DOGS","DOG")
 ask("TALK MORE ABOUT SPACE","")
 assert any(word in show()[256:448] for word in (b"EARTH",b"LIGHT",b"STARS"))
 assert b'DOG' not in show()[256:448]
 ask("MORE?","")
 assert b'DOG' not in show()[256:448]
 ask("TALK ABOUT DOGS AGAIN","DOG")
 ask("WHO IS THE KEEPER","LEFT IN MAY")
 ask("MORE","HIS VOICE")
 ask("DID HE DIE","NEVER CHANGES")
 ask("DO YOU MISS HIM","")
 ask("CAN HE HEAR YOU","HIS VOICE")
 ask("DO YOU MISS HIM","")
 ask("IS HE COMING BACK","LEFT IN MAY")
 ask("DO YOU MISS HIM","")
 ask("WHERE DID HE GO","LEFT IN MAY")
 ask("DO YOU MISS HIM","")
 ask("IS HE DEAD","NEVER CHANGES")
 ask("DO YOU LOVE HIM","")
 ask("IS HE DEAD","NEVER CHANGES")
 ask("TALK ABOUT DOGS","")
 ask("IS HE DEAD","")
 assert b"NEVER CHANGES" not in show()[256:448]
 ask("NIGHT WATCH","BACK ON WATCH")
 finish()
if len(sys.argv)>2 and sys.argv[2]=="world":
 ask("WHAT IS GRAVITY","MOON")
 ask("MORE","RELATIVITY")
 ask("TEACH MIRA IS MY CAT","MY CAT")
 ask("WHO IS MIRA","MY CAT")
 ask("DEFINE VOLCANO","VOLCANO")
 ask("TELL ME ABOUT SPACE","STARS")
 ask("BACK","VOLCANO")
 ask("DEFINE ZZXQ","KNOW ENOUGH")
 ask("I WANT TO FLY","WHAT WOULD")
 ask("BECAUSE I LOVE BIRDS","ENOUGH")
 ask("WHAT IS MY GOAL","BIRDS")
 press(8)
 press((10,11))
 press(8)
 press((10,11))
 press(8)
 tables=["ABCDEFGHIJKLMNOPQRSTUVWXYZ '?-.,","0123456789+-*/=()[]!@#$%&:;<>\"_ ","{}|~^"+chr(92)+chr(96)+"0123456789+-*/=()[]!?.,  "]
 assert show()[514:517]==bytes(ord(t[pos]) for t in tables),show()[514:517]
 finish()
if len(sys.argv)>2 and sys.argv[2]=="model":
 for title in ["HOPE","RAIN","DREAM","NIGHT","FRIEND","LONELY","ANOTHER"]:
  ask("POEM ABOUT "+title if title!="ANOTHER" else title,".")
  print("TEXT"," ".join(show()[256:448].decode().split()))
 finish()
if len(sys.argv)>2 and sys.argv[2]!="post":
 run(int(sys.argv[2]))
 ask('NOT SOUND BUT LIGHT','LAMP')
 status=show()[448:480]
 assert b'----' in status and b'SCANNING' in status
 ask('WHO IS LEFT','STILL POSSIBLE')
 assert (b'TERN' in show()[256:448])==(b'BLUE' in status)
 ask('HEAR','HEARD')
 status=show()[448:480]
 target=int(b'BLUE' in status)+2*int(b'HORN' in status)
 print("CASE",target)
 for i,boat in enumerate(['FINCH','TERN','GULL','SWAN']):
  ask('IS IT '+boat,boat)
  ask('WHY',['BOTH MATCH','LAMP RULES','SOUND RULES','BOTH SIGNALS'][target^i])
 ask('RESCUE TERN?','TO COMMIT')
 ask('A '*13+'AA','')
 ask('S '*13+'SS','')
 ask('T '*13+'TT','')
 ask('W '*13+'WW','')
 for ch in ("BCDEFGHIJKLMNOPQRUVXYZ" if sys.argv[2]=="0" else ""):ask((ch+" ")*13+ch*2,"")
 ask('WHAT DID YOU SEE AND HEAR???','AND HEARD')
 ask('RESCUE '+['FINCH','TERN','GULL','SWAN'][target],'ALL SAFE')
 finish()
run(30);shot()
assert b'CAN YOU READ' in show()
for win in (True,False):
 for j in range(5):
  press(11);press(3)
 m=show()
 assert b'HARBOR LOG' in m and b'READY' in m,m
 target=int(b'BLUE' in m[448:480])+2*int(b'HORN' in m[448:480])
 for j in range(3+(target^int(not win))):press(11)
 press(3)
 print(show()[256:448])
 assert (b'ALL SAFE' if win else b'EMPTY WATER') in show()
 if not win:
  assert " ".join(show()[256:448].decode().split()).endswith("TYPE AGAIN TO REPLAY. THE WIND HAS TAKEN ALL THE NAMES.")
 if "post" in sys.argv:
  ask("IS EVERYONE SAFE?","ALL THREE" if win else "LISTENING")
  ask("HOW IS THE CREW?","KEEPER" if win else "LISTENING")
  ask("WHO ARE YOU?","KEEPER")
  ask("RESCUE TERN","NO SECOND DISPATCH")
  ask("FREE CHAT","OPEN CHANNEL")
  ask("MY NAME IS ROWAN","COPY THAT, ROWAN.")
  ask("WHAT IS MY NAME?","ROWAN")
  ask("DEEP CHAT","I CAN HEAR YOU")
  ask("WHAT IS MY NAME?","ROWAN")
  ask("NIGHT WATCH","I HAD A DREAM")
  ask("ARE THEY SAFE?","ALL THREE" if win else "LISTENING")
  ask("RESCUE SWAN","NO SECOND DISPATCH")
 press(11);press(3)
 assert b'NEW WATCH' in show()
if "post" in sys.argv:finish()
ask('CALL ME JO','COPY THAT, JO')
ask('WHO AM I','JO')
ask('I LIKE RAIN','RAIN')
ask('DREAM','RAIN')
ask('WHO ARE YOU','IRIS')
ask('WHY','MISS THEM')
ask('WHAT DID YOU SEE AND HEAR','AND HEARD')
ask('IS IT TERN','TERN')
ask('WHY','TERN')
ask("DON'T RESCUE TERN",'HOLDING')
assert b'READY' in show()
ask('SWAN OR FINCH','FINCH')
ask('THE OTHER','FINCH')
ask('WHO IS LEFT','STILL POSSIBLE')
actual=show()[448:480]
ask('WHAT IF BLUE','SWAN')
ask('AND NOT HORN','TERN')
assert b'SWAN' not in show()[256:448]
ask('AND RED','NO BOAT')
ask('ACTUAL SOS','STILL POSSIBLE')
assert actual==show()[448:480]
ask('WAS IT NOT RED','RECORDING' if b'BLUE' in actual else "DOESN'T FIT")
ask('I LIKE THE SEA','THE SEA')
ask('BECAUSE IT IS VAST','REMEMBER WHY')
ask('REMEMBER','IT IS VAST')
ask("I DON'T LIKE THE SEA",'DISLIKE')
ask('REMEMBER','DISLIKE')
assert b'VAST' not in show()[256:448]
ask('FORGET ME','CLEARED')
assert " ".join(show()[256:448].decode().split())=="I CLEARED YOUR DETAILS. I LEAVE A LIGHT WHERE YOUR VOICE WAS."
ask('WHO AM I','NEVER')
ask('ARE YOU AFRAID','STAY')
ask('YES','THANK YOU')
ask('LIGTH','DID YOU MEAN LIGHT')
ask('YES','LAMP')
ask('TERMM','') # two edits, no automatic action
ask('TERN OR GULL','TERN')
ask('SECOND','GULL')
ask('WHY','GULL')
ask('FIRST','TERN')
ask('KEEPER','RETIRED')
ask('WHY','SUNDAY')
ask('RESCUE TERNN','NO ORDER SENT')
assert b'READY' in show()
ask('MUSIC','SANG')
ask('MORE','WALTZ')
ask('GO ON','FOGHORN')
ask('STORM','FOG')
ask('BACK','SANG')
ask('WHAT IF FINCH','EXPECT RED')
previous=show()[256:448]
ask('ITS SOUND','BELL')
ask('REPEAT','BELL')
ask('OLDER','EXPECT RED')
assert previous==show()[256:448]
ask('HISTORY','WHAT IF FINCH')
ask('FORGET ME','CLEARED')
assert " ".join(show()[256:448].decode().split())=="I CLEARED YOUR DETAILS. I LEAVE A LIGHT WHERE YOUR VOICE WAS."
ask('HISTORY','NO MESSAGES')
ask('CHAT','HISTORY')
for j in range(12):press(11)
assert b"HELP" in show()[512:544]
press(11)
assert b"IS IT TERN" in show()[512:544]
press(3)
assert b"TERN" in show()[256:448]
finish()
