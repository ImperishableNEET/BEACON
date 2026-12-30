/* Quantized GRU. Input and gruState Q5, matrices Q6, gate arguments Q3. */
static int stance[4];
#ifdef __CC65__
#define features ((volatile token*)0x3100)
#else
static token features[28];
#endif
static u8 recurrentOnly, decoder, expanded;
#ifdef __CC65__
#pragma code-name(push, "DECODER")
#define recurrentScore(index,t) (*(volatile int*)(0x3500u+(index)))
#define batchCount (*(volatile u8*)0x3005)
#else
static signed char activation[32];
static u8 batchCount;
static unsigned packedAddress,projectedFocus;
static int imageAdjustment(token t);
static int recurrentDot(token t){
 int sum=0,i;
 unsigned long offset=projectedFocus && projectedFocus==t?114UL*32768+12288:119UL*32768+32UL*t;
 for(i=0;i<32;i++)sum+=activation[i]*(signed char)world[offset+i];
 return sum+imageAdjustment(t);
}
#define recurrentScore(index,t) recurrentDot(t)
#endif

#include "routes.inc"
static u8 memoryRoute;
static u8 route(void){
 int scores[3];
 u8 i,j,best=0;
 for(i=0;i<3;i++){
  scores[i]=0;
  for(j=0;j<len;j++)scores[i]+=routes[i][features[j]&511];
  if(scores[i]>scores[best])best=i;
 }
 return best+1;
}
static u8 carryFocus;
static token deepFocus[3];
static u8 unknownImage;
static void attend(void){
 unsigned h=0,w;
 u8 i;
 for(i=0;wordBuf[i];i++)h=(31*h+wordBuf[i])&8191;
 if(i<3)return;
 for(;;){
  bank=248;
  w=farRead(h*2)+256u*farRead(h*2+1);
  if(!w){
   if(strlen(wordBuf)>=4){
    h=0;
    for(i=0;i<4;i++)h=(h*31+wordBuf[i])%1792;
    bank=247;unknownImage=farRead(22620+h);
   }
   return;
  }
  bank=226+(w>>10);
  address=(w&1023)*24;
  for(i=0;wordBuf[i] && wordBuf[i]==farRead(address+i);i++);
  if((!wordBuf[i] || (wordBuf[i]=='S' && !wordBuf[i+1])) && !farRead(address+i)){
   unknownImage=0;
   deepFocus[2]=deepFocus[1];deepFocus[1]=deepFocus[0];deepFocus[0]=w;
   return;
  }
  h=(h+1)&8191;
 }
}

static void encodePrompt(void){
 unsigned first=32,second=32,feature;
 u8 ch,j,i;
 unknownImage=0;
 carryFocus=recurrentOnly && chatting && (has("IT") || has("THEM"));
 if(!carryFocus)memset(deepFocus,0,sizeof(deepFocus));
 memset(stance,0,sizeof(stance));

 for(j=0;j<len;j++){
  ch=letter(line[j])?line[j]:32;
  feature=((first*31+second)*31+ch)&8191;
  if(recurrentOnly){
   features[j]=ch==32?feature|0x8000u:feature;
  }else{
   bank=236;
   address=24576+(feature&2047)*4;
   for(i=0;i<4;i++){
    int value=(signed char)farRead(address+i);
    stance[i]+=value;
   }
  }
  first=second;
  second=ch;
 }

}

/* Keep the ordinary cue unless there is a clear margin over every alternative. */
static u8 refineCue(u8 c){
 u8 i,best=0;
 if(recurrentOnly || mode!=2 || !((c>=1 && c<=6) || c==13 || c==14 || c==79 || c==82 || !c))return c;
 for(i=1;i<4;i++)if(stance[i]>stance[best])best=i;
 for(i=0;i<4;i++)if(i!=best && stance[i]+24>stance[best])return c;
 if(!c && best!=2)return c;
 if(best==1)return 82; /* missing someone */
 if(best==2)return 14; /* someone misses the speaker */
 if(best==3)return CHAT_MORE; /* ask the speaker to elaborate */
 return c;
}

#ifdef __CC65__
#define gruState ((volatile int*)0x3660)
#else
static int gruState[32];
static int gateValue(int n,int offset){
 unsigned long a=117UL*32768+offset+2*((n<-128?-128:n>127?127:n)&255);
 return (short)(world[a]+256*world[a+1]);
}
static token lastInput;
static void readAttention(void);
static void advanceState(token prev){
 int x[48],g[64],i,j;
 unsigned long a=117UL*32768;
 for(j=0;j<16;j++)x[j]=(signed char)world[115UL*32768+16*prev+j];
 for(j=0;j<32;j++)x[16+j]=gruState[j];
 for(i=0;i<96;i++){
  int u=0,h=0;
  for(j=0;j<48;j++,a+=2){
   int w=(short)(world[a]+256*world[a+1]);
   if(j<16)u+=x[j]*w;else h+=x[j]*w;
  }
  if(i<64)g[i]=gateValue((u+h)>>8,9216);
  else{
   int k=i-64,n=gateValue((u>>8)+(((h>>8)*g[k]+16)>>5),9728);
   activation[k]=gruState[k]=n+((g[32+k]*(gruState[k]-n)+16)>>5);
  }
 }
 lastInput=prev;readAttention();
}
#endif
#ifdef __CC65__
#pragma code-name(push,"EXTENDED")
#endif
#include "recall.h"
#ifdef __CC65__
#pragma code-name(pop)
#endif
#ifdef __CC65__
static void seedDeep(void){
 *(volatile u8*)0x3007=len;
 *(volatile u8*)0x3042=chatting && lastCue!=CHAT_KEEPER?memoryRoute:0;
 *(volatile token*)0x3040=deepFocus[0];
 *(volatile u8*)0x3043=factual;
}
#else
#include "listener.h"
#endif
static u8 prepareBatch(token prev){
#ifdef __CC65__
 *(volatile u8*)0x3004=expanded;
 *(volatile u8*)0x3006=decoder;
 return scoreBatch(prev);
#else
 unsigned a=prev*3;
 bank=expanded?248:229;
 if(expanded)a+=20480;
 packedAddress=pairAt(a);
 bank=(farRead(a+2)-192)*2+128+(packedAddress>>15);
 packedAddress&=32767;
 batchCount=farRead(packedAddress+expanded);
 if(decoder)adaptCandidates(prev);
 return 1;
#endif
}

#ifdef __CC65__
extern const u8 jitter[256];
#define sampleNoise() jitter[dice()]
#else
#define sampleNoise() ((unsigned)dice()/3)
#endif
/* A compact trace of adjacent tokens. Collisions only soften a score. */
static u8 recent[64];
static token sequence[28];
static u8 countDeep;
/* Cache sequence positions, so even 27 matching followers fit in WRAM. */
static u8 followers[27], followerCount;
#ifdef __CC65__
#pragma code-name(push, "EXTENDED")
#endif
/* Deep-only clause residual. No compulsory punctuation or stop tokens. */
static u8 clause;
static void clauseStep(void){
 token a=context[0], b=context[1], c=context[2];
 clause=0;
 if(!countDeep)clause=7; /* opening */
 else if(a==14 && b==17 && c==72 && context[3]==8)clause=8; /* how would you feel */
 else if(b==250 && a==45)clause=2; /* wonder what */
 else if(c==45 && context[3]==250 && (b==25 || b==31 || b==141 || b==10))clause=1;
 else if((a==84 || a==281 || a==114) && countDeep>2 && sequence[1]==250)clause=3;
 else if((c==142 || c==87) && (b==25 || b==31 || b==141 || b==10))clause=6;
 else if(countDeep>=5 && a==131){
  if(sequence[1]==250)clause=5;
  else if(sequence[0]==45 || sequence[0]==8)clause=4;
 }
}
static int cadence(token t){
 u8 old=bank,id;
 int score;
 bank=229;
 id=farRead(26624+(t>>1));
 if(t&1)id>>=4;
 score=(signed char)farRead(28672+16u*clause+(id&15));
 bank=old;
 return score*8;
}
static void collectFollowers(void){
 u8 j;
 clauseStep();
 followerCount=0;
 for(j=1;j<countDeep;j++){
  if(sequence[j-1]==context[0])followers[followerCount++]=j;
 }
}
#ifdef __CC65__
#pragma code-name(pop)
#endif
static void beginReply(void){
 u8 i;
 for(i=0;i<64;i++)recent[i]=chatting?recent[i]>>1:0;
 for(i=1;i<countDeep && chatting;i++)recent[(sequence[i-1]*7+sequence[i])&63]=112;
 countDeep=0;
}
static unsigned dreamScore(u8 index,token t){
 unsigned v=((unsigned)recurrentScore(index,t)+32768u)>>1;
 u8 old=bank,j;
 if(!t && (context[0]==3 || context[0]==4))return 30000;
 if(clause)v+=cadence(t);
 if(t>5){
  int prior;
  bank=248;
  prior=(signed char)farRead(16384+t);
  bank=old;
  v+=prior;
  v-=recent[(context[0]*7+t)&63];
  if(t==deepFocus[0] || t==deepFocus[1] || t==deepFocus[2]){
   for(j=0;j<countDeep && sequence[j]!=t;j++);
   if(j==countDeep)v+=factual?940:carryFocus?600:405;
  }
  for(j=0;j<followerCount;j++){
   if(sequence[followers[j]]==t){v-=480;break;}
  }
  if(t==context[0])v-=230;
  if(t==context[1] || t==context[2] || t==context[3])v-=90;
 }
 return v;
}
#define candidateScore(i,t) (decoder ? dreamScore(i,t) : scoreAt(i,t))

static void readPiece(token word){
 bank=229;
 address=16384+(word-3072)*10;
 extract(wordBuf,9);
}
#ifdef __CC65__
#pragma code-name(pop)
#endif
