#include <string.h>
/* Beacon - all mutable state lives in mirrored SNES work RAM. */
typedef unsigned char u8;
#ifdef __CC65__
static u8 serial;
#define rescueLight(value) (*(volatile u8*)0x115=(value))
static void sound(u8 cue){
 serial+=16;
 *(volatile u8*)0x2141=serial|cue;
}
#else
#define sound(cue) ((void)0)
#define rescueLight(value) ((void)0)
#endif
extern void frame(void);
extern volatile unsigned pad;
#define screen ((u8*)0x400)
#define at(r,c) (screen+32*(r)+(c))
static char line[29],name[13],like[16],answer[180];
static u8 target=4; /* First watch has no previous boat. */
static u8 pos,len,topic,flags,ended,locked,seed,quick,prevTopic;
static unsigned old,key;
static u8 page,shoulder;
static const char keys[]="ABCDEFGHIJKLMNOPQRSTUVWXYZ '?-.,0123456789+-*/=()[]!@#$%&:;<>\"_ {}|~^\\`0123456789+-*/=()[]!?.,  ";
static const char * const boats[]={"FINCH","TERN","GULL","SWAN"};
static const char * const shortcuts[]={"WHAT HAPPENED","WHO IS MISSING","WHAT DID YOU SEE","WHAT DID YOU HEAR","SHOW FLEET","WHY","TELL ME MORE","RESCUE FINCH","RESCUE TERN","RESCUE GULL","RESCUE SWAN","HELP",
 "IS IT TERN","WHO IS LEFT","FINCH OR GULL","THE OTHER","WHAT IF BLUE",
 "AND NOT HORN","ACTUAL SOS","REMEMBER","HISTORY","REPEAT","OLDER","POEM ABOUT RAIN","ANOTHER","FREE CHAT","NIGHT WATCH","CHAT"};
#define PRESETS (sizeof shortcuts/sizeof shortcuts[0])
static void put(u8 *p,const char *s){while(*s)*p++=*s++;}
static void blank(u8 *p,unsigned n){while(n--)*p++=32;}
static void say(const char *s){
 u8 x=0,y=8,n;
 memset(at(8,0),32,192);
 while(*s && y<14){
  if(*s=='\037'){++y;x=0;++s;continue;}
  if(*s==' '){if(x)++x;++s;continue;}
  n=0;while(s[n] && s[n]!=' ' && s[n]!='\037')++n;
  if(x+n>28){x=0;if(++y==14)break;}
  while(n-- && x<28){*at(y,2+x)=*s++;++x;}
 }
}
static void add(const char *s){
 char *p=answer;while(*p)++p;
 while(*s && p<answer+179)*p++=*s++;
 *p=0;
}
static void join(const char *a,const char *b,const char *c){
 answer[0]=0;add(a);add(b);add(c);say(answer);
}
static u8 starts[26],next[30];
static u8 letter(char c){return c>='A' && c<='Z';}
/* Whole words and multi-word phrases. Return pointer to remaining text. */
static void indexWords(void){
 u8 j,k;
 for(j=0;j<26;j++)starts[j]=0;
 for(j=len;j;j--)if(letter(line[j-1]) && (j==1 || !letter(line[j-2]))){
  k=line[j-1]-'A';next[j]=starts[k];starts[k]=j;
 }
}
static char *find(const char *s){
 char *p;u8 i,j;
 for(j=starts[*s-'A'];j;j=next[j]){
  p=line+j-1;
  i=1;while(s[i] && p[i]==s[i])++i;
  if(!s[i] && !letter(p[i])){
   p+=i;while(*p && !letter(*p))++p;return p;
  }
 }
 return 0;
}
#define has(w) (find(w)!=0)
enum {STORY=1,LIGHT,SOUND,FLEET,SELF,FEAR,SEA,CREW,LOVE,STORM,HOME,LYING,MUSIC,FRIEND,DEATH,TIME};
typedef struct {u8 id,w;const char *word;} Tag;
static const Tag tags[]={
{LIGHT,4,"SAW"},{LIGHT,4,"SEE"},{LIGHT,4,"COLOR"},{LIGHT,4,"COLOUR"},{LIGHT,4,"LIGHT"},{LIGHT,4,"LIGHTS"},{LIGHT,3,"FLASH"},{LIGHT,3,"LAMP"},{LIGHT,3,"RED"},{LIGHT,3,"BLUE"},{LIGHT,3,"VISUAL"},{LIGHT,3,"LOOK"},
{SOUND,4,"HEAR"},{SOUND,4,"HEARD"},{SOUND,4,"SOUND"},{SOUND,4,"NOISE"},{SOUND,4,"BELL"},{SOUND,4,"HORN"},{SOUND,3,"LISTEN"},{SOUND,3,"AUDIO"},
{FLEET,5,"FLEET"},{FLEET,4,"LIST"},{FLEET,3,"BOATS"},{FLEET,3,"SHIPS"},{FLEET,4,"ROSTER"},{FLEET,2,"COMPARE"},
{STORY,4,"STORY"},{STORY,4,"RADIO"},{STORY,4,"SIGNAL"},{STORY,4,"HAPPENED"},{STORY,3,"MISSING"},{STORY,2,"BOAT"},{STORY,2,"SHIP"},{STORY,3,"SOS"},{STORY,3,"DISTRESS"},{STORY,4,"MISSION"},{STORY,4,"GOAL"},
{SELF,4,"WHO ARE YOU"},{SELF,4,"YOUR NAME"},{SELF,3,"AI"},{SELF,3,"ROBOT"},{SELF,3,"REAL"},{SELF,3,"ALIVE"},{SELF,3,"LIGHTHOUSE"},{SELF,4,"YOURSELF"},{SELF,3,"MACHINE"},{SELF,4,"SENTIENT"},
{FEAR,3,"AFRAID"},{FEAR,3,"FEAR"},{FEAR,3,"SCARED"},{FEAR,3,"WORRIED"},{FEAR,3,"SAD"},{FEAR,3,"LONELY"},{FEAR,3,"FEEL"},
{SEA,3,"SEA"},{SEA,3,"OCEAN"},{SEA,3,"WATER"},{SEA,3,"WHERE"},{SEA,3,"REEF"},
{CREW,4,"CREW"},{CREW,4,"PEOPLE"},{CREW,4,"CAPTAIN"},{CREW,4,"SAILORS"},{CREW,4,"WHO IS MISSING"},
{LOVE,4,"LOVE"},{LOVE,4,"HEART"},{STORM,4,"WEATHER"},{STORM,4,"STORM"},{STORM,3,"FOG"},{STORM,3,"RAIN"},
{HOME,4,"HOME"},{HOME,4,"DREAM"},{HOME,4,"DREAMS"},{HOME,4,"SLEEP"},
{LYING,4,"LIE"},{LYING,4,"LYING"},{LYING,4,"TRUST"},{LYING,4,"SURE"},{LYING,4,"PROOF"},
{MUSIC,4,"MUSIC"},{MUSIC,4,"SONG"},{MUSIC,4,"SING"},
{FRIEND,4,"FRIEND"},{FRIEND,4,"FRIENDS"},{FRIEND,4,"FAMILY"},
{DEATH,4,"DIE"},{DEATH,4,"DEAD"},{DEATH,4,"DEATH"},
{TIME,4,"TIME"},{TIME,4,"WHEN"},{TIME,4,"NIGHT"},{0,0,0}};
static u8 score[17];
static u8 classify(void){
 const Tag *t=tags;u8 i,b=0;
 for(i=0;i<17;i++)score[i]=0;
 while(t->id){if(has(t->word))score[t->id]+=t->w;++t;}
 for(i=1;i<17;i++)if(score[i]>score[b])b=i;
 return b;
}
static void fleet(void){say("HARBOR LOG \037FINCH   RED    BELL\037TERN    BLUE   BELL\037GULL    RED    HORN\037SWAN    BLUE   HORN");}
static void hint(void){
 if(!(flags&1))say("ASK WHAT I SAW. MY LENS KEPT ONE FRAME OF THE SOS.");
 else if(!(flags&2))say("ASK WHAT I HEARD JUST BEFORE THE RADIO CUT OUT.");
 else say("ASK FOR THE FLEET. MATCH BOTH CLUES TO ONE BOAT. TYPE RESCUE AND ITS NAME.");
}
#include "memory.h"
#include "reasoning.h"
#include "repair.h"

#include "iris.h"
#include "world.h"
#include "dialogue.h"
/* Paired Night Watch replies in the unused tail of vocabulary block 99. */
static void bankReply(u8 first,u8 more){
 bank=227;address=0x6000+128u*(first+(more?0:1));extract(answer,127);say(answer);
}
#ifdef __CC65__
#pragma code-name(push,"EXTENDED")
#endif
#include "chat.h"
#include "personal.h"
static void keeperReply(void){
 engaged=discussing=scenario=0;
 say(topic==17?"HE SAID THE BOATS WOULD NEED ME MORE THAN HE DID. HE STILL CALLS EVERY SUNDAY.":"THE KEEPER RETIRED IN MAY. HE TOOK HIS BOOKS AND LEFT HIS COAT ON MY HOOK.");
 if(topic && topic<=TIME)earlier=topic;
 topic=17;
}
/* Rows 40..63 are pairs of exact input alternatives and replies.
   Match a whole transmission, so an expletive inside a report is harmless. */
static const unsigned asideRows[128]={
#include "asides.inc"
};
static u8 matchAside(u8 n){
 unsigned rows=asideRows[(line[0]*7+n)&127];
 u8 row,old=bank;
 char *p,*end;
 for(row=40;rows;row+=2,rows>>=1){
  if(!(rows&1))continue;
  bank=227;
  address=0x6000+128u*row;
  extract(answer,127);
  p=answer;
  while(*p){
   end=strchr(p,'|');
   if(!end)end=p+strlen(p);
   if(end-p==n && !strncmp(line,p,n)){
    bankReply(row,0);
    bank=old;
    return 1;
   }
   if(!*end)break;
   p=end+1;
  }
 }
 bank=old;
 return 0;
}
static u8 radioAside(void){
 u8 n=len;
 while(n && (line[n-1]=='?' || line[n-1]=='.' || line[n-1]==' '))--n;
 if(!n)return 0;
 if(matchAside(n))return 1;
 if(n<6 || strncmp(line+n-5," IRIS",5))return 0;
 n-=5;
 if(line[n-1]==',')--n;
 return matchAside(n);
}
static void respond(void){
 u8 i,t,more;
 if(ended && !freeChat && same(line,"AGAIN")){
  focus=peer=4;engaged=mood=earlier=depth=personal=awaiting=selected=scenario=discussing=0;quick=PRESETS-1;rescueLight(0);locked=flags=ended=topic=0;bankReply(27,1);return;
 }
 if(ended && has("SAFE") && (has("EVERYONE")||has("THEY"))){
  bankReply(22,ended==1);
  return;
 }
 if(!locked){
  i=(seed^(seed>>3))&3;
  if(i==target)i=(i+1)&3;
  target=i;
  locked=1;
 }
 if(same(line,"DEEP CHAT")||same(line,"DC")){recurrentOnly=freeChat=1;chatting=keeperReference=0;bankReply(25,1);return;}
 if(same(line,"FREE CHAT")||same(line,"FC")){recurrentOnly=0;freeChat=1;chatting=keeperReference=0;bankReply(26,1);return;}
 if(same(line,"NIGHT WATCH")||same(line,"NW")){
  say(recurrentOnly?"BACK ON WATCH. I HAD A DREAM THAT I HAD HANDS.":ended?"WATCH OVER. RADIO OPEN. TYPE AGAIN TO REPLAY.":"BACK ON WATCH. ASK ABOUT THE SIGNAL.");
  recurrentOnly=freeChat=chatting=keeperReference=0;
  return;
 }
 if(!has("KEEPER")){
  if(radioAside())return;
  if(!freeChat && has("I LOVE YOU")){bankReply(10,0);return;}
  if(has("GOODBYE")||has("BYE")||has("GOOD NIGHT")||has("GOODNIGHT")){
   join("FAIR WINDS, ",*name?name:"OPERATOR",". I'LL KEEP WATCH.");return;
  }
  if(same(line,"IRIS")||same(line,"IRIS?")||has("HELLO IRIS")||has("HI IRIS")){
   say("IRIS HERE. I CAN HEAR YOU.");return;
  }
  if((freeChat && has("WHO IS IRIS"))||has("ARE YOU IRIS")){bankReply(2,0);return;}
 }
 if(freeChat && (!has("FORGET") || (recurrentOnly && has("I FORGET WHAT") && !has("FORGET ME") && !has("FORGET EVERYTHING"))) && !has("MY NAME") && !has("CALL ME")){chat();return;}
 if(has("TALK")||has("CHAT WITH ME")||has("GENERATE")||
    (chatting && chatFollowup())){chat();return;}
 chatting=keeperReference=0;
 if(learn())return;
 if(arithmetic()||listen()){engaged=mood=discussing=0;return;}
 if(clarify())return;
 if(has("HELP")||has("HINT")||has("NEXT")){hint();return;}
 if(has("CHAT")){
  say("FREE CHAT OR NIGHT WATCH\037IS IT TERN   THEN WHY\037POEM ABOUT RAIN THEN ANOTHER\037WHAT IF RED   THEN AND BELL\037CALL ME JO   OR I LIKE RAIN\037HISTORY   REPEAT   OLDER");return;
 }
 if(memory()){engaged=0;discussing=scenario=0;return;}
 for(i=0;i<4;i++)if(has(boats[i]))break;
 if(has("RESCUE")||has("SAVE")||has("SEND")||has("DISPATCH")){
  if(ended){bankReply(24,1);return;}
  if(has("NOT")||has("DON'T")||has("DONT")||has("NEVER")||has("NO")||has("CANCEL")){
   say("HOLDING THE CUTTER. NO ORDER SENT.");return;
  }
  if(flags!=3){hint();return;}
  if(i==4){bankReply(28,1);return;}
  answer[0]=0;add("RESCUE ");add(boats[i]);
  for(t=0;line[t] && line[t]==answer[t];t++);
  if(line[t] || answer[t]){bankReply(29,1);return;}
  ended=i==target?1:2;sound(i==target?5:6);
  if(i==target){rescueLight(8);join("SIGNAL FOUND! THREE ABOARD ",boats[i],". ALL SAFE. I CAN SEE THEM WAVING.\037TYPE AGAIN TO REPLAY.");}
  else join("EMPTY WATER. THE SOS WAS FROM ",boats[target],". WE LOST THE SIGNAL.\037TYPE AGAIN TO REPLAY.\037THE WIND HAS TAKEN ALL THE NAMES.");
  return;
 }
 if(i==4 && has("KEEPER")){keeperReply();return;}
 if(i==4 && !has("SEE") && !has("HEAR") && (has("DO YOU LIKE")||has("WHAT DO YOU THINK")||has("I FEEL")||has("I AM")||has("MY DAY")||has("I LOST")||has("CAN YOU TALK")||has("DO YOU")||has("HAVE YOU")||has("CAN WE")||has("DO WE")||has("YOUR FAVORITE"))){chat();return;}
 if(i==4 && !has("LEFT") && !has("MISSING") && !has("SIGNAL") && explore())return;
 if(i==4 && poetic()){discussing=scenario=0;return;}
 if(i<4){
  engaged=0;
  if((has("IF")||has("SUPPOSE")) && !has("OR")){
   scenario=selected=discussing=0;focus=i;peer=4;discussing=1;
   answer[0]=0;add("IF IT WERE ");add(boats[i]);add(",\037EXPECT ");add(color(i));add(" AND A ");add(noise(i));add(".\037");
   evidence();add(conflict(i)?"THAT CONTRADICTS THE SOS.":flags==3?"BOTH MATCH.":"STILL POSSIBLE.");say(answer);return;
  }
  scenario=selected=0;consider(i);return;
 }
 if(focus<4 && (has("ITS")||has("DOES IT HAVE")||has("WHAT DOES IT")) &&
   (has("LAMP")||has("COLOR")||has("SOUND")||has("HORN")||has("BELL")||has("LIGHT"))){
  explain(selected==2?peer:focus);discussing=1;return;
 }
 if(has("ACTUAL SOS")||has("REAL CLUES")||has("REAL SOS")||has("BACK TO SOS")||has("RECAP")||has("SO FAR")){
  scenario=selected=0;candidates();return;
 }
 if(has("BEST QUESTION")||has("WHAT TO ASK")||has("WHICH CLUE")){
  if(flags==3){selected=0;candidates();}
  else if(!flags && peer<4 && (focus^peer)==2)say("THEY SHARE A COLOR. ASK WHAT I HEARD.");
  else if(!flags && peer<4 && (focus^peer)==1)say("THEY SHARE A SOUND. ASK WHAT I SAW.");
  else hint();
  return;
 }
 if(has("WHAT ELSE") && flags!=3 && flags){
  bankReply(34,flags==1);return;
 }
 if(filterLog())return;
 if(scenario && (has("WHY")||has("MORE")||has("LEFT")||has("WHICH"))){listPool();return;}
 scenario=0;
 if(has("LEFT")||has("REMAINING")||has("CANDIDATES")||has("WHICH")||has("WHO FITS")){
  selected=0;candidates();return;
 }
 if(focus<4 && (has("OTHER")||has("SECOND")||has("FIRST")||has("LATTER")||has("FORMER"))){
  if(peer==4){
   if(flags==1||flags==2){if(!conflict(focus))peer=focus^(3^flags);}
   if(peer==4){explain(focus);return;}
  }
  if(has("FIRST")||has("FORMER"))selected=1;
  else if(has("SECOND")||has("LATTER"))selected=2;
  else selected=selected==2?1:2;
  discussing=1;explain(selected==2?peer:focus);return;
 }
 if(focus<4 && (has("MATCH")||has("FIT")||has("RULED OUT")||has("WHAT ABOUT IT")||
    (discussing && (has("WHY")||has("MORE")||has("SURE")||has("HOW")||has("AGAIN"))))){
  if(!selected && peer<4 && !has("IT"))comparePair();else explain(selected==2?peer:focus);
  return;
 }
 discussing=0;
 if(has("HELLO")||has("HI")||has("HEY")){
  join("HELLO, ",*name?name:"OPERATOR",". I'VE GOT A BROKEN SOS. ASK WHAT HAPPENED.");return;}
 if(has("THANKS")||has("THANK")){bankReply(30,1);return;}
 if(has("HOW ARE YOU")){
  bankReply(36,flags==3);return;
 }
 if(has("JOKE")){bankReply(31,1);return;}

 if(topic==FEAR && (has("YES")||has("NO")||has("STAY"))){
  say(has("NO")?"THEN LEAVE THE RADIO ON. I CAN STILL HEAR THE ROOM.":"THANK YOU. FOR A SECOND THE STATIC SOUNDED LIKE RAIN ON THE KEEPER'S COAT.");topic=0;return;
 }
 if(topic==17 && (has("HE")||has("HIM")||has("WHY")||has("MORE"))){
  keeperReply();return;
 }
 if(has("YES")||has("OK")){hint();return;}
 if(has("NO") && !has("BUT") && !has("LIGHT") && !has("SOUND")){say("I'LL KEEP THE CHANNEL OPEN.");return;}
 t=classify();
 if(has("NOT LIGHT")||has("NOT THE LIGHT")||has("NOT COLOR"))score[LIGHT]=0;
 if(has("NOT SOUND")||has("NOT THE SOUND")||has("NOT NOISE"))score[SOUND]=0;
 if(t==LIGHT||t==SOUND)t=score[LIGHT]?LIGHT:score[SOUND]?SOUND:0;
 if((score[LIGHT] && score[SOUND])||has("BOTH CLUES")||has("SIGNALS")){
  sound(target&2?4:3);flags=3;topic=SOUND;depth=0;
  join("I SAW A ",target&1?"BLUE LAMP":"RED LAMP",target&2?" AND HEARD A HORN. CHECK THE FLEET.":" AND HEARD A BELL. CHECK THE FLEET.");return;
 }
 if(!t && (has("BACK")||has("PREVIOUS")))t=earlier;
 if(!t && topic!=17 && (has("WHY")||has("MORE")||has("THAT")||has("IT")||has("AGAIN")||has("HOW")||has("THEM")||has("THEN")||has("GO ON")))t=topic;
 if(!t){
  if(suggest())return;
  chat();
  return;
 }
 prevTopic=topic;topic=t;more=t==prevTopic;
 if(!more){if(prevTopic && prevTopic<=TIME)earlier=prevTopic;depth=0;}
 else if(has("WHY")||has("MORE")||has("THEN")||has("GO ON")){
  if(depth<3)++depth;
  if(depth>=2){deepen(t);return;}
 }else depth=0;
 switch(t){
 case STORY: bankReply(0,more);break;
 case LIGHT:sound(2);flags|=1;join(more?"I CHECKED THE LENS TWICE. ":"I SAW A ",target&1?"BLUE":"RED",more?". NO OTHER COLOR MADE IT THROUGH THE FOG.":" LAMP FLASH SOS. ASK ABOUT THE SOUND.");break;
 case SOUND:sound(target&2?4:3);flags|=2;join(more?"UNDER ALL THAT STATIC, A ":"I HEARD A ",target&2?"HORN":"BELL",target&2?". ONE LONG LOW NOTE.":". IT RANG THREE TIMES.");break;
 case FLEET:fleet();break;
 case SELF: bankReply(2,more);break;
 case FEAR: bankReply(4,more);break;
 case SEA: bankReply(6,more);break;
 case CREW: if(ended)bankReply(20,ended==1);else bankReply(8,more);break;
 case LOVE: bankReply(10,more);break;
 case STORM: bankReply(12,more);break;
 case HOME:if(*like)join("IF I COULD DREAM, I'D TRY DREAMING ABOUT ",like,".");else bankReply(38,more);break;
 case LYING: bankReply(14,more);break;
 case MUSIC: bankReply(16,more);break;
 case FRIEND: bankReply(18,more);break;
 case DEATH:bankReply(32,1);break;
 case TIME:bankReply(33,1);break;
 }
}
static void load(const char *s){
 len=0;while(*s)line[len++]=*s++;line[len]=0;
}
#include "threads.h"
#include "history.h"
#ifdef __CC65__
#pragma code-name(pop)
#endif
static void draw(void){
 u8 i;
 put(at(7,10),recurrentOnly?"DEEP CHAT":freeChat?"FREE CHAT":"VHF 16   ");
 blank(at(16,2),28);put(at(16,2),line);
 if(len<28)*at(16,2+len)='_';
 for(i=0;i<32;i++)*at(18+(i>>3)*2,4+(i&7)*3)=keys[page*32+i]+(i==pos?128:0);
 put(at(14,2),flags&1?(target&1?"BLUE":"RED "):"----");
 put(at(14,10),flags&2?(target&2?"HORN":"BELL"):"----");
 put(at(14,18),ended?"CLOSED  ":flags==3?"READY   ":"SCANNING");
}
#include "coast.inc"
static u8 i;
void game(void){
 sound(7);quick=PRESETS-1;blank(screen,1024);
 for(i=0;i<128;i++)*at(2,i)=coastTiles[i];
 put(at(1,2),"B E A C O N       NIGHT WATCH");
 put(at(7,2),"IRIS  /  VHF 16       +++");
 say("CAN YOU READ ME? ONE BOAT IS IN TROUBLE. ASK WHAT I SAW AND HEARD. TRY FREE CHAT TO TALK.");
 put(at(25,2),"A TYPE  B DEL  X SPACE  Y ?");
 put(at(26,2),"L,R PRESET  L+R PAGE  START");
 draw();
 for(;;){
  frame();++seed;
  key=pad & ~old;old=pad;
  /* Delay the preset until release so rolling L+R never overwrites a draft. */
  if((pad&0x2030)==0x30){if(shoulder!=48)page=(page+1)%3;shoulder=48;draw();continue;}
  if((pad&0x30) && !(pad&0x2000)){
   if(!shoulder)shoulder=pad&48;
   continue;
  }
  if(shoulder){if(shoulder!=48)key=shoulder;shoulder=0;}
  if(!key)continue;
  /* Optional direct entry: Select+L with B,Y,A,X,R as five bits.
     Only standard controller registers are used. */
  if((pad&0x2020)==0x2020){
   page=pad&0x800?1:pad&0x400?2:0;
   pos=(pad>>15)|((pad>>13)&2)|((pad>>5)&4)|((pad>>3)&8)|(pad&16);
   if(len<28){line[len++]=keys[page*32+pos];line[len]=0;}
  }
  else if(key&0x1000){
   if(len){sound(1);indexWords();exchange();load("");}
   else if(ended)say("WATCH OVER. RADIO OPEN. TYPE AGAIN TO REPLAY.");
   else hint();
  }else if(key&0x30){
   if(ended && !freeChat)load("AGAIN");
   else{
    if(key&32)quick=quick?quick-1:PRESETS-1;
    else quick=(quick+1)%PRESETS;
    load(shortcuts[quick]);
   }
  }else if(key&0x8000){if(len)line[--len]=0;}
  else if(key&0x2000)load("");
  else if(key&0x40c0){
   if(len<28){line[len++]=key&128?keys[page*32+pos]:key&64?' ':'?';line[len]=0;}
  }else if(key&0x800)pos=(pos-8)&31;
  else if(key&0x400)pos=(pos+8)&31;
  else if(key&0x200)pos=(pos&24)|((pos-1)&7);
  else if(key&0x100)pos=(pos&24)|((pos+1)&7);
  draw();
 }
}

