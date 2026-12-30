#include "chat_ids.h"
#include "keeper.inc"
typedef unsigned short token;
token context[4],cue;
#ifdef __CC65__
extern void makeHidden(void);
extern u8 __fastcall__ scoreBatch(token previous);
#define scoreAt(i,t) (*(volatile unsigned*)(0x3200u+(i)))
#define candidateAt(i,a) (*(volatile token*)(0x3300u+(i)))
#else
static u8 hvec[128];
static void makeHidden(void){
 int i,j,z;
 for(i=0;i<128;i++){
  z=world[(cue>=256?124:95)*32768+128*(cue&255)+i]-124;
  for(j=0;j<4;j++)z+=world[(35+12*j)*32768+128*context[j]+i];
  hvec[i]=z<0?0:z>30?15:z/2;
 }
}
static unsigned logit(unsigned t){
 unsigned i,s=0;
 for(i=0;i<128;i++)s+=hvec[i]*world[83*32768+128*t+i];
 return s;
}
#define scoreBatch(previous) 1
#define scoreAt(i,t) logit(t)
#define candidateAt(i,a) ((decoder && projectedFocus && (i)+2==2*batchCount)?projectedFocus:pairAt(a))
#endif
static u8 alternate,freeChat,lastCue,chatting,mode;
static u8 keeperReference;
static char noun[29],wordBuf[29];
static token firstWord;
static u8 keyword(char *s){
 unsigned a=0;u8 j;
 bank=255;
 for(j=0;s[j];j++)a=(a*31+s[j])&1023;
 while(farRead(a*24)){
  for(j=0;s[j]&&s[j]==farRead(a*24+j);j++);
  if(!s[j]&&!farRead(a*24+j))return farRead(a*24+23);
  a=(a+1)&1023;
 }
 return 0;
}
#ifndef __CC65__
static unsigned pairAt(unsigned a){return farRead(a)+256u*farRead(a+1);}
#endif
#include "recurrent.h"
static void saveImage(void){
 u8 i=countDeep;
 imagined[writeAt]=0;
 while(i){
  token w=sequence[--i];
  if(concrete(w)){imagined[writeAt]=w;break;}
 }
 finishThought();
 writeAt=(writeAt+1)&7;
}
static void generate(u8 c){
 unsigned v,best,w,t;
#ifndef __CC65__
 unsigned a;
#endif
 u8 j,n,k,index,used=0,extended=0;
 cue=c-1+(mode==2?0x1d00:mode?128:0);lastCue=c;chatting=1;
 /* The Keeper always uses his own cues and candidate lists. */
 decoder=(recurrentOnly && c!=CHAT_KEEPER)?2:0;
 expanded=decoder==2;
 if(!rng)rng=12341;
 for(j=0;j<4;j++)context[j]=1;
 for(k=0;k<28;k++){
  if(decoder!=2)makeHidden();
#ifndef __CC65__
  if(decoder)advanceState(context[0]);
#endif
  t=context[0];
  if(c==CHAT_KEEPER){
   for(j=0;j<sizeof(keeperWords)/sizeof(token);j++)if(keeperWords[j]==t)break;
   if(j==sizeof(keeperWords)/sizeof(token))break;
   t=4096u+j; /* Keeper directory entries */
  }
  if(!prepareBatch(t)){say("IRIS LINK LOST. RESET CONSOLE.");return;}
#ifndef __CC65__
  a=packedAddress+2;
#endif
  if(decoder)collectFollowers();
  n=batchCount;best=0;w=0;index=0;
  while(n--){
   t=candidateAt(index,a);
#ifndef __CC65__
   a+=2;
#endif
   v=candidateScore(index,t)+sampleNoise();index+=2;
   if(!k && t==firstWord && v>60)v-=60;
   if(t==2 && !*noun)continue;
   if(k>2 && t==context[1] && context[0]==context[2])continue;
   if(v>best){best=v;w=t;}
  }
  if(!w){
   if(decoder!=2 && c!=CHAT_KEEPER && !extended && mode==1 && used>0 && used<=60 && answer[used-1]=='.' && k<=13){
    extended=used;
    cue=0x1d00+(alternate?alternate:c)-1;
    for(j=0;j<4;j++)context[j]=1;
    continue;
   }
   break;
  }
  if(decoder)sequence[countDeep++]=w;
  if(!k)firstWord=w;
  if(w==2)strcpy(wordBuf,noun);
  else if(w>=3072)readPiece(w);
  else{bank=226+(w>>10);address=(w&1023)*24;extract(wordBuf,23);}
  if(used+strlen(wordBuf)>106)break;
  j=wordBuf[0]=='+';
  if(!j && used && w!=3 && w!=4 && w!=5)answer[used++]=' ';
  for(;wordBuf[j];j++)answer[used++]=wordBuf[j];
  for(j=3;j;j--)context[j]=context[j-1];
  context[0]=w;
 }
 if(used && answer[used-1]!='.' && answer[used-1]!='?'){
  for(j=used;j>0;j--)if(answer[j-1]=='.'||answer[j-1]=='?'){used=j;break;}
 }
 if(used && answer[used-1]!='.' && answer[used-1]!='?')answer[used++]='.';
 /* Compare only complete, non-overlapping endings of the optional extension. */
 if(extended>=12 && used>=extended+12){
  for(j=0;j<12 && answer[used-1-j]==answer[extended-1-j];j++);
  if(j==12)used=extended;
 }
 if(decoder==2)saveImage();
 answer[used]=0;
 say(used?answer:"TELL ME MORE.");
}
static u8 chatFollowup(void){
 return same(line,"MORE")||same(line,"AGAIN")||same(line,"GO ON")||
        same(line,"MORE?")||same(line,"AGAIN?")||same(line,"GO ON?")||
        same(line,"TELL ME MORE");
}
static void chat(void){
 u8 j=0,k,c=0,r,longest=0,keeperNamed,keeperPronoun,keeperFate;
 if(recurrentOnly)beginReply();
 if(chatting && chatFollowup()){
  if(lastCue==CHAT_KEEPER){mode=mode==2?0:mode+1;generate(lastCue);return;}
  if(recurrentOnly && (carryFocus || said[active])){
   encodePrompt();
   memoryRoute=1;
   queryRecall();
   seedDeep();
   generate(lastCue);
   return;
  }
  if(mode==1){mode=0;generate(CHAT_MORE);}else{mode=1;generate(lastCue);}return;
 }
 encodePrompt();
 mode=has("YOU")||has("YOUR")?1:has("MY")||has("I")?2:0;
 alternate=0;*noun=0;
 while(j<len){
  k=0;while(j<len && !letter(line[j]))++j;
  while(j<len && letter(line[j]))wordBuf[k++]=line[j++];
  wordBuf[k]=0;
  if(k){
   if(same(wordBuf,"IRIS") && has("LOVE YOU"))continue;
   if(recurrentOnly)attend();
   r=keyword(wordBuf);
   if(r && !same(wordBuf,"THINK") && !same(wordBuf,"FAVORITE") && !same(wordBuf,"FAVOURITE")){
    if(c && r!=c && !same(wordBuf,"LOVE") && !same(wordBuf,"YOU"))alternate=c;
    c=r;
   }
   if(k>=longest && !same(wordBuf,"TALK") && !same(wordBuf,"GENERATE") && !same(wordBuf,"ABOUT")&&!same(wordBuf,"THINK")&&!same(wordBuf,"WHAT") && !same(wordBuf,"MORE") && !same(wordBuf,"AGAIN")){
    longest=k;strcpy(noun,wordBuf);
   }
  }
 }
 c=refineCue(c);
 if(has("LOST MY JOB"))c=CHAT_JOBLESS;
 if(has("ABOUT ME")||has("OF ME"))c=CHAT_IDENTITY;
 if(has("JET")){c=CHAT_JET;mode=0;}
 keeperNamed=has("KEEPER");
 keeperPronoun=has("HE")||has("HIM");
 keeperFate=has("DEAD")||has("ALIVE")||has("DIED")||has("DIE");
 /* Keep the referent during pronoun follow-ups even when they use another cue. */
 keeperReference=keeperNamed || (keeperReference && keeperPronoun);
 if(c==CHAT_KEEPER || (keeperReference && keeperFate) ||
    (keeperReference && keeperPronoun && !c)){
  c=CHAT_KEEPER;
  mode=keeperFate?2:has("YOU")||has("HIM")?1:0;
 }
 if(!*noun)strcpy(noun,"THAT");
 if(!c && chatting && (has("THAT")||has("IT")||has("THEM")))c=lastCue;
 if(!c){mode=0;c=has("THINK")?CHAT_OPINION:has("WHAT")||has("HOW")?CHAT_QUESTION:CHAT_UNKNOWN;}
 if(recurrentOnly && c!=CHAT_KEEPER){
  memoryRoute=chatting && (has("IT")||has("THEM")||has("THEY")||has("MEANT")||has("THERE")||has("ACTUALLY"))?route():1;
  queryRecall();
  seedDeep();
 }
 generate(c);
}
