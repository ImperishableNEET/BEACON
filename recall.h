/* Eight turns, each with a player value, an image and an event key.
   Query scores are learned. Age breaks ties between repeated events. */
#include "recall.inc"
static token said[8],imagined[8],readToken;
static u8 eventKey[8],writeAt,action;
static int strength;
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
 writeAt=0;
}
static void queryRecall(void){
 int logits[12],best=0,v;
 u8 i,j,k;
 token w=0;
 if(!chatting || lastCue==CHAT_KEEPER)resetRecall();
 for(i=0;i<12;i++)logits[i]=biasRecall[i];
 for(i=0;i<len;i++){
  const signed char *row=keyRecall[features[i]&511];
  for(j=0;j<12;j++)logits[j]+=row[j];
 }
 action=0;
 for(i=1;i<12;i++)if(logits[i]>logits[action])action=i;
 readToken=0;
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
 if(action>=5 && action<=10){
  for(i=0;i<8;i++){
   k=(writeAt+7-i)&7;
   v=logits[action]-logits[0]-4*i;
   if(v<=best)continue;
   if(said[k] && (action==10 || (eventKey[k] && action==eventKey[k]+4))){
    best=v;
    readToken=said[k];
   }else if(imagined[k] && (action==9 || (action==10 && !said[k]))){
    best=v;
    readToken=imagined[k];
   }
  }
 }
 if(!readToken && action>=5 && action<9 && has("IT")){
  k=(writeAt+7)&7;
  if(!said[k]){
   readToken=imagined[k];
   best=logits[action]-logits[0];
  }
 }
 if(best<14)readToken=0;
 strength=best>100?100:best;
 said[writeAt]=(action<=4 && !carryFocus)?w:0;
 eventKey[writeAt]=action<=4?action:0;
 if(readToken)deepFocus[0]=readToken;
 bank=249+(readToken>>10);
 for(i=0;i<32;i++){
  int weight=readToken?(signed char)farRead((readToken&1023)*32+i):0;
  residual[i]=(weight*strength)>>8;
 }
}
