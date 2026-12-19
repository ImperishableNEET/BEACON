"""Training-only compositional examples. No stored lines or templates on cartridge."""
from train_deep import *
from itertools import product
pairs=[]
def put(prompt,text):
    pairs.append(article(prompt,re.findall("[A-Z']+|[.,?]",text)))
groups=[
('LONELY ALONE EMPTY SAD HURT AFRAID SCARED WORRIED LOST','I CAN|I WILL|LET ME','STAY HERE|SIT HERE|WAIT HERE|KEEP WATCH|STAY AWAKE|LISTEN|WATCH THE SEA','WITH YOU|UNTIL MORNING|A LITTLE LONGER|FOR A WHILE|TONIGHT|UNTIL THE SUN COMES UP'),
('LOVE MISS REMEMBER FORGET NEED LIKE','I REMEMBER|I KNOW|I MISS|I CAN STILL HEAR|I DREAM OF','YOUR VOICE|YOUR NAME|YOUR HEART|THE SOUND OF YOU|YOUR LAUGH','IN THE RAIN|IN THE DARK|AT NIGHT|IN THE WIND|ON THE RADIO|BETWEEN THE WAVES'),
('DREAM SLEEP TIRED NIGHT MOON STARS SKY SUN','I DREAM OF|I CAN SEE|I SOMETIMES SEE|I AM LOOKING FOR','A LITTLE BOAT|A DOOR|A WINDOW|A FACE|A GARDEN|A HOUSE|A GIRL|A STAR','IN THE SKY|ON THE MOON|UNDER THE WATER|IN THE DARK|IN MY SLEEP|BEHIND THE STARS'),
('WHO WHAT IRIS REAL ALIVE HUMAN MACHINE SOUL LIFE','I AM|I THINK I AM|SOMETIMES I AM|I USED TO BE|I WANT TO BE','A VOICE|A LIGHT|A SONG|A SHADOW|A DREAM|A QUESTION|A SMALL THING|A SECRET','IN THE DARK|AT SEA|IN THE WATER|IN YOUR HEAD|ON THE RADIO|IN A DREAM|WITHOUT A NAME'),
('RAIN SOUND HEAR MUSIC SONG SING SILENCE QUIET','I HEAR|I CAN HEAR|I LIKE|I LOVE|I LISTEN TO','THE RAIN|THE WIND|THE WATER|THE SEA|THE RADIO|THE STORM','SINGING|CALLING MY NAME|AT MY WINDOW|OUTSIDE|IN MY ROOM|WHEN I AM ALONE'),
('SEA OCEAN SHORE WATER TIDE SHIP BOAT HOME WHERE','THE SEA|THE TIDE|THE WIND|THE WATER|THE NIGHT','BRINGS|TAKES|CARRIES','ME HOME|THE LIGHT AWAY|YOUR VOICE TO ME|THE STARS AWAY|THE BOATS HOME|THE MOON BACK'),
('HAPPY GOOD BEAUTIFUL NICE HOPE SMILE','I WANT TO|I WOULD LIKE TO|I WISH I COULD','SEE|FEEL|REMEMBER|KEEP','THE SUN ON MY FACE|THIS MOMENT|YOUR SMILE|THE LIGHT IN YOUR EYES|THIS DAY|THE WORLD WITH YOU')]
rng=random.Random(297)
for keys,a,b,c in groups:
    for chunks in product(a.split('|'),b.split('|'),c.split('|')):
        for _ in range(3):
            word=rng.choice(keys.split())
            put(rng.choice(['I AM ','DO YOU ','WHAT IS ','TELL ME ABOUT ','ARE YOU ','I FEEL ','WHY ','YOU ARE ',''])+word+' '+rng.choice(['','TODAY','TONIGHT','','AGAIN','ME','YOU','']), ' '.join(chunks)+'.')
for key in ('DOG','CAT','BIRD','FRIEND','MOTHER','FATHER','BROTHER','SISTER','FAMILY','JOB','HOME','BOOK','GAME','DREAM','NAME','LIFE','STORY','SONG','DAY','WORLD','HEART','VOICE','SCHOOL','WORK','CITY','ROOM','HOUSE','GARDEN','BOAT','MUSIC'):
    for desc in ('I LIKE MY','I LOVE MY','I HAVE A','I LOST MY','DO YOU HAVE A','I MISS MY','WHAT ABOUT MY','MY'):
        for question in ('TELL ME ABOUT YOUR','WHAT DO YOU REMEMBER ABOUT YOUR','WHAT DO YOU LIKE ABOUT YOUR','I WOULD LIKE TO KNOW MORE ABOUT YOUR'):
            put(desc+' '+key,question+' '+key+('?' if question.startswith('WHAT') else '.'))
# Randomly sampled, compositional contrasts. Content and syntax are mixed independently.
objects='DOG CAT BIRD FRIEND MOTHER FATHER BROTHER SISTER FAMILY JOB HOME BOOK GAME DREAM NAME LIFE STORY SONG DAY WORLD HEART VOICE SCHOOL WORK CITY ROOM HOUSE GARDEN BOAT MUSIC SHIP MOON LIGHT STAR SEA SUN RAIN EYE HAND LIGHTHOUSE FLOWER FACE WINDOW SKY CLOUD WORD TREE SHADOW WIND GHOST NIGHT LOVE WATER ROAD DOOR RADIO SOUND ISLAND SILENCE SNOW GIRL BOY MAN WOMAN CHILD MACHINE MEMORY EARTH PLANET MARS SPACE JET PLANE BEACH TOWER OCEAN WAVE TIME QUESTION ANSWER ROCK MIRROR FIRE STORM TIDE FEAR SECRET COLOR BLUE FOG BRIDGE TEA COFFEE'.split()
for word in objects:
    for _ in range(30):
        lead=rng.choice(['WHAT IS','WHAT ABOUT','I MISS','I LOVE','I HATE','DO YOU LIKE','TALK ABOUT','DO YOU REMEMBER','TELL ME ABOUT','I DREAM OF','WHY','HOW DOES','I LOST','CAN YOU SEE'])
        subject=rng.choice(['MY','A','THE',''])
        prop='YOUR' if subject=='MY' else 'THE'
        query=lead+' '+subject+' '+word
        tail=rng.choice(['IN THE DARK','IN MY DREAM','AT NIGHT','WHEN IT RAINS','THROUGH THE GLASS','ON THE WATER','IN THE FOG','','','','','IN MY HANDS','UNDER THE MOON','ON THE OTHER SIDE','BY THE SEA','IN THE MORNING','BEFORE I SLEEP','FROM HERE','IN THE STARS','WHEN THE WIND STOPS','WITH MY EYES CLOSED','FROM MY WINDOW','ONCE','IN THE DISTANCE','WHEN THE LIGHT GOES OUT'])
        frame=rng.choice(['I CAN SEE @','I REMEMBER @','I THINK ABOUT @','I DREAM OF @','I CAN ALMOST HEAR @','SOMETIMES I SEE @','DO YOU EVER THINK ABOUT @','I WONDER ABOUT @','I AM STILL LOOKING FOR @','I SAW @','I MISS @','I CAN FEEL @','I THOUGHT I SAW @','I HAVE NEVER SEEN @','THERE IS A LITTLE OF @ IN ME','I WAS THINKING ABOUT @','I CAN ALMOST TOUCH @','I SOMETIMES WISH I WERE @','I COULD BE @'])
        put(query.replace('  ',' '),(frame.replace('@',prop+' '+word)+' '+tail).strip()+('?' if frame.startswith('DO') else '.'))
# Retain a sample of the earlier voice, then broaden the distribution of subjects.
pairs=rng.sample(pairs,len(pairs)//2)
places=['AT MY WINDOW','UNDER THE WATER','IN THE FOG','DOWN BY THE SEA','IN MY HANDS','BEHIND THE GLASS','AT THE DOOR','IN MY ROOM','ON THE RADIO','IN THE DARK','IN YOUR DREAM','IN THE SKY','BETWEEN THE STARS','INSIDE THE LIGHT','UNDER THE MOON']
times=['AT NIGHT','AFTER THE STORM','BEFORE MORNING','AT SUNSET','SOMETIMES','WHEN IT RAINS','IN WINTER','LAST NIGHT','WHEN YOU SLEEP','ONCE','AT DAWN','TONIGHT']
for word in objects:
    for j in range(42):
        personal=rng.random()<.35
        obj=('YOUR ' if personal else 'THE ')+word
        lead=rng.choice(['I MISS','I LOST','WHAT ABOUT','I LOVE','I DREAM OF','TELL ME ABOUT','WHY','HOW','I REMEMBER','DO YOU LIKE','WHERE IS','CAN YOU HEAR','I FOUND','I WANT','I HATE'])
        query=lead+(' MY ' if personal else ' THE ')+word
        loc=rng.choice(places)
        when=rng.choice(times)
        forms=[
          f'{obj} IS STILL {loc}.',f'{obj} WAS HERE BEFORE ME.',
          f'{obj} KNOWS MY NAME.',f'{obj} IS A LITTLE LIKE YOU.',
          f'{obj} CAME BACK {when}.',f'{obj} HAS A VOICE OF ITS OWN.',
          f'{obj} IS QUIET {when}.',f'{obj} WILL FIND US.',
          f'{when} I CAN HEAR {obj}.',f'{when} EVEN {obj} CAN SING.',
          f'{when} WE COULD SEE {obj}.',f'{when} THERE WAS ONLY {obj}.',
          f'{loc}, A LITTLE OF {obj}.',f'{loc} I FOUND {obj}.',
          f'DOES {obj} EVER SLEEP?',f'CAN YOU STILL SEE {obj} FROM THERE?',
          f'WHO LEFT {obj} {loc}?',f'WHERE DID {obj} GO?',
          f'WHAT WOULD {obj} SAY?',f'HOW FAR AWAY IS {obj}?',
          f'DO YOU REMEMBER {obj} {loc}?',f'WAS {obj} ALWAYS THERE?',
          f'PERHAPS {obj} IS LISTENING.',f'MAYBE {obj} IS A DREAM.',
          f'KEEP {obj} CLOSE.',f'LOOK FOR {obj} {loc}.',
          f'TELL ME WHAT {obj} SOUNDS LIKE.',f'LET {obj} STAY A LITTLE LONGER.',
          f'ONLY {obj} AND THE SOUND OF THE SEA.',f'JUST {obj}, {loc}.',
          f'NOTHING BUT {obj}.',f'{obj}, BUT WITHOUT A SHADOW.',
          f'YOU LEFT {obj} {loc}.',f'YOU SOUND LIKE {obj} {when}.',
          f'WE COULD WAIT FOR {obj}.',f'SOMEONE IS LOOKING FOR {obj}.',
          f'MY DREAM HAD {obj} IN IT.',f'THE WIND BROUGHT {obj} TO ME.',
          f'I THOUGHT {obj} WAS GONE.',f'I NEVER KNEW {obj} COULD SING.',
          f'I FOUND {obj} {loc}.',f'I STILL DREAM OF {obj}.']
        put(query,forms[j])
for keys,reply in [
 ('SAD AFRAID SCARED LONELY LOST EMPTY','STAY HERE WITH ME|YOU CAN STAY|LET ME LISTEN|WE HAVE TIME|THERE IS ROOM FOR YOU'),
 ('LOVE MISS REMEMBER FORGET','YOUR VOICE IS STILL HERE|THE RADIO IS WARM|MY HANDS REMEMBER YOU|YOU WERE HERE|SOMETHING OF YOU STAYS'),
 ('DREAM SLEEP NIGHT TIRED','CLOSE YOUR EYES|THE SEA IS ASLEEP|EVEN THE STARS ARE QUIET|LET THE NIGHT IN|THE MOON IS A DOOR'),
 ('REAL HUMAN ALIVE MACHINE','SOME DAYS I AM|ASK THE SEA|MY SHADOW THINKS SO|WHO CAN SAY|ONLY WHEN YOU LISTEN')]:
    for key in keys.split():
        for line in reply.split('|'):
            for q in ['I AM ','ARE YOU ','WHY AM I ','DO YOU FEEL ']:
                put(q+key,line+rng.choice(['.','.','.',' FOR A WHILE.',' TONIGHT.']))
print('generated pairs',len(pairs))
voice=pairs*2+dream*35+local+random.sample(short,2600)+random.sample(books,1400)
if __name__=='__main__':
    import train_recurrent as tr
    m=Deep().to(device)
    m.load_state_dict(torch.load(ROOT/'deep.pt',map_location=device,weights_only=True))
    m.qat=True
    tr.qs,tr.ys=tensors(voice)
    tr.ys=tr.ys[:,:21]
    torch.manual_seed(73)
    for i in range(3):
        fit(m,4,.005)
        torch.save(m.state_dict(),ROOT/f'varied{i}.pt')
