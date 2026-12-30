/* Eight turns, each with a player value, an image and an event key.
   Query scores are learned. Age breaks ties between repeated events. */
#include "recall.inc"
static token said[8],imagined[8],readToken;
static u8 eventKey[8],writeAt,action;
static int strength;
/* Recurrent turn layer. Eight signed channels pool the final decoder
   state; the learned continuation margin gates a diagonal recurrence. */
static signed char trace[8][8];
static u8 source,active;
static int mix;
static void finishThought(void){
 u8 j;
 for(j=0;j<8;j++){
  int v=(gruState[j]+gruState[j+8]+gruState[j+16]+gruState[j+24])>>2;
  trace[writeAt][j]=v+(((trace[source][j]-v)*mix)>>5);
 }
 if(readToken && source!=writeAt){
  active=source;
  /* Keep a running summary as the conversation develops. */
  memcpy(trace[source],trace[writeAt],8);
 }
 else active=writeAt;
}
#ifdef __CC65__
#define residual ((volatile int*)0x30a0)
#else
static int residual[32];
#endif
static u8 concrete(token w){
 if(!w || w>=3072)return 0;
 bank=244;
 return farRead(4096+w);
}
static void resetRecall(void){
 memset(said,0,sizeof said);
 memset(imagined,0,sizeof imagined);
 memset(eventKey,0,sizeof eventKey);
 writeAt=active=0;
 memset(trace,0,sizeof trace);
}
static void queryRecall(void){
 int logits[13],best=0,v;
 u8 i,j,k;
 token w=0;
 if(!chatting || lastCue==CHAT_KEEPER)resetRecall();
 for(i=0;i<13;i++)logits[i]=biasRecall[i];
 for(i=0;i<len;i++){
  const signed char *row=keyRecall[features[i]&511];
  for(j=0;j<13;j++)logits[j]+=row[j];
 }
 action=0;
 for(i=1;i<13;i++)if(logits[i]>logits[action])action=i;
 readToken=0;
 source=active;
 mix=0;
 for(i=0;i<3;i++)if(concrete(deepFocus[i])){w=deepFocus[i];break;}
 if(!w && ((action>=1 && action<=4) || action==11))w=deepFocus[0];
 if(action==11 && w){
  for(i=0;i<8;i++){
   k=(writeAt+7-i)&7;
   if(said[k]){action=eventKey[k];said[k]=w;break;}
  }
 }
 /* A new explicit subject should not inherit the previous pointer. */
 if(action==10 && !(has("IT") || has("THEM") || has("THAT") || has("THEY")))action=0;
 if(action==12 && chatting && (said[active] || len<=12)){
  best=logits[12]-logits[0];
  readToken=said[active]?said[active]:imagined[active];
 }else if(action>=5 && action<=10){
  for(i=0;i<8;i++){
   k=(writeAt+7-i)&7;
   /* Score each stored key against the null and competing events. */
   v=logits[action]-logits[0]-2*i;
   if(action>=5 && action<=8 && eventKey[k] && eventKey[k]<=4)
    v=logits[4+eventKey[k]]-logits[0]-2*i;
   if(action==10 && k==active)v+=24;
   if(v<=best)continue;
   if(said[k] && (action==10 || (eventKey[k] && eventKey[k]<=4 && action<=8 && logits[4+eventKey[k]]+12>=logits[action]))){
    best=v;source=k;
    readToken=said[k];
   }else if(imagined[k] && (action==9 || (action==10 && !said[k]))){
    best=v;source=k;
    readToken=imagined[k];
   }
  }
 }
 if(!readToken && action>=5 && action<9 && has("IT")){
  k=(writeAt+7)&7;
  if(!said[k]){
   source=k;readToken=imagined[k];
   best=logits[action]-logits[0];
  }
 }
 /* Weak image queries frequently mean a fresh topic. */
 if(action==9 && best<60 && !has("WHAT"))best=0;
 if(best<5)readToken=0;
 else mix=best>96?24:best>>2;
 strength=best>100?100:best;
 said[writeAt]=(action<=4 && !carryFocus)?w:0;
 eventKey[writeAt]=action<=4?action:0;
 if(readToken)deepFocus[0]=readToken;
 bank=249+(readToken>>10);
 for(i=0;i<32;i++){
  int weight=readToken?(signed char)farRead((readToken&1023)*32+i):0;
  residual[i]=((weight*strength)>>8)+((trace[source][i&7]*mix)>>7);
 }
}
