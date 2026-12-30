/* Eight turns, each with a player value, an image and an event key.
   Query scores are learned. Age breaks ties between repeated events. */
#include "recall.inc"
static token said[8],imagined[8],readToken;
static u8 eventKey[8],writeAt,action;
/* Signed Q5 turn GRU. All 40-term sums bounded by 40*32*14. */
static signed char trace[8][8];
static u8 source,active,factual;
#ifndef __CC65__
static const signed char afterWeights[]={
#include "after.inc"
};
#define param(i) afterWeights[i]
#else
#define param(i) ((signed char)farRead(31552u+(i)))
#endif
static int bound(int x,int limit){
 return x>limit?limit:x< -limit?-limit:x;
}
static int project(int *x,unsigned offset,u8 n){
 int s=0;
 u8 j;
 bank=247;
 for(j=0;j<n;j++){
  /* cc65 needs an explicit signed widening before multiplication. */
  int a=param(offset+j);
  s+=x[j]*a;
 }
 return s;
}
static void finishThought(void){
 int x[40],z[8],r[8],h[8];
 u8 j;
 token w=said[writeAt]?said[writeAt]:imagined[writeAt];
 /* Naming the fact leaves its first association available for the next turn. */
 if(factual){
  active=source;
  if(source!=writeAt)memcpy(trace[writeAt],trace[source],8);
  memset(deepFocus,0,sizeof deepFocus);
  return;
 }
 if(readToken)w=0;
 bank=249+(w>>10);
 for(j=0;j<32;j++){
  int e=w?(signed char)farRead((w&1023)*32+j):0;
  x[j]=bound(e*3+(gruState[j]>>4),32);
 }
 for(j=0;j<8;j++)x[32+j]=h[j]=readToken?trace[source][j]:0;
 for(j=0;j<8;j++){
  r[j]=16+bound(project(x,40*j,40)>>6,16);
  z[j]=16+bound(project(x,320+40*j,40)>>6,16);
 }
 for(j=0;j<8;j++)x[32+j]=(h[j]*r[j])>>5;
 active=readToken?source:writeAt;
 for(j=0;j<8;j++){
  int n=bound(project(x,640+40*j,40)>>5,32);
  trace[active][j]=trace[writeAt][j]=n+(((h[j]-n)*z[j])>>5);
 }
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
/* Stable subject key plus the evolving trace. A second recent key
   participates only when the two learned vectors agree. */
static u8 fallback[8];
static void subjectVector(u8 k,int *out){
 token t=fallback[k]?3072+fallback[k]:said[k]?said[k]:imagined[k];
 u8 j,a;
 bank=247;
 for(j=0;j<8;j+=2){
  a=t?farRead(10240+4*t+j/2):0;
  out[j]=((int)((a&15)^8)-8)*4;
  out[j+1]=((int)((a>>4)^8)-8)*4;
 }
}
static void combine(int *out){
 int anchor[8],other[8],score,top=0;
 u8 i,j,k,second=0;
 subjectVector(source,anchor);
 for(i=0;i<8;i++){
  k=(writeAt+7-i)&7;
  if(k==source || !said[k] || said[k]==readToken)continue;
  subjectVector(k,other);
  score=0;
  for(j=0;j<8;j++)score+=anchor[j]*other[j];
  score-=i*64;
  if(score>top){top=score;second=k;}
 }
 if(top>1536)subjectVector(second,other);
 for(j=0;j<8;j++){
  int a=anchor[j];
  if(top>1536)a=(3*a+other[j])>>2;
  /* Let the first association develop, then restore subject weight. */
  out[j]=((source+1)&7)==writeAt?(3*trace[source][j]+a)>>2:(trace[source][j]+3*a)>>2;
 }
}
static void resetRecall(void){
 memset(fallback,0,sizeof fallback);
 memset(said,0,sizeof said);
 memset(imagined,0,sizeof imagined);
 memset(eventKey,0,sizeof eventKey);
 writeAt=active=0;
 memset(trace,0,sizeof trace);
}
/* SA-1 direct page $60..$71. Subtract recent images from the subject. */
#ifdef __CC65__
#define imageQuery ((volatile int*)0x3060)
#else
static int imageQuery[9];
static int imageAdjustment(token t){
 static const int curve[128]={
#include "resonance.inc"
 };
 int i,s=0;
 if(!imageQuery[8] || t<6 || t>=3072 || t==imageQuery[8] ||
    !world[114UL*32768+8192+lastInput])return 0;
 for(i=0;i<8;i++){
  int packed=world[117UL*32768+10240+4*t+i/2];
  int val=(i&1)?packed>>4:packed&15;
  s+=imageQuery[i]*((val^8)-8);
 }
 s=(s>>4)+32;
 return curve[s<0?0:s>127?127:s];
}
#endif
static void imageKey(void){
 int j;
 token w=readToken;
 imageQuery[8]=readToken && !factual?w:0;
 if(!imageQuery[8])return;
 bank=247;
 for(j=0;j<8;j++)imageQuery[j]=0;
 for(j=0;j<3;j++){
  u8 i;
  if(j)w=imagined[(writeAt-j)&7];
  if(!w || w>=3072 || (j && w==readToken))continue;
  for(i=0;i<8;i++){
   int a=farRead(10240+4*w+i/2);
   int v=(((i&1?a>>4:a&15)^8)-8);
   if(!j)imageQuery[i]=4*v;
   else imageQuery[i]-=j==1?v:v>>1;
  }
 }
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


 factual=readToken && action>=5 && action<=9;
 imageKey();
 if(readToken)memset(deepFocus,0,sizeof deepFocus);
 if(factual)deepFocus[0]=readToken;
 /* Read the oldest key before the ring reuses its slot. */
 if(readToken && !factual)combine(logits);
 fallback[writeAt]=action>=1 && action<=4?unknownImage:0;
 said[writeAt]=(action<=4 && !carryFocus)?w:0;
 eventKey[writeAt]=action<=4?action:0;
 for(i=0;i<32;i++)residual[i]=readToken && !factual?bound(project(logits,960+8*i,8)>>6,16):0;
}
