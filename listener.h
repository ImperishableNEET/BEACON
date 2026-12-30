/* Host reference for listener.s. All matrix products use the exported integers. */
static int slots[4][8];
static int promptSum[32], dreamMemory[32];
static int listenerWeight(unsigned offset){
 const u8 *p=world+114UL*32768+offset;
 return (short)(p[0]+256*p[1]);
}
static void seedDeep(void){
 int state[8]={0},pool[8]={0},next[8],chunk[8];
 int i,j,k,t,group=0;
 memset(slots,0,sizeof(slots));
 memset(promptSum,0,sizeof(promptSum));
 if(!chatting || lastCue==CHAT_KEEPER)memset(dreamMemory,0,sizeof(dreamMemory));
 else if(memoryRoute!=2)for(i=0;i<8;i++){
  int sum=0;
  for(j=0;j<32;j++)sum+=gruState[j]*listenerWeight(2*(i*32+j));
  state[i]=gateValue(sum>>8,9728);
 }
 for(t=0;t<len;){
  int gate;
  memset(chunk,0,sizeof(chunk));
  for(k=0;t<len;k++,t++){
   unsigned f=features[t]&8191;
   const u8 *row=world+107UL*32768+20UL*f;
   for(i=0;i<32;i++){
    int pos=i*5/8;
    int word=row[pos]+(pos<19?256*row[pos+1]:0);
    promptSum[i]+=((word>>(i*5%8))&31)-16;
   }
   for(i=0;i<8;i++)chunk[i]+=(signed char)world[112UL*32768+8UL*f+i];
   if(group<3 && (k==8 || (k>=4 && (features[t]&0x8000)))){t++;break;}
  }
  for(i=0;i<8;i++){
   int sum=chunk[i]*32;
   for(j=0;j<8;j++)sum+=state[j]*listenerWeight(512+2*(8*i+j));
   next[i]=gateValue(sum>>8,9728);
  }
  gate=gateValue(next[7],9216);
  for(i=0;i<8;i++){
   state[i]=next[i];
   slots[group][i]=next[i];
   pool[i]+=(state[i]*gate)>>5;
  }
  group++;
 }
 for(i=0;i<32;i++){
  int sum=0,q=promptSum[i],m=dreamMemory[i],v;
  for(j=0;j<8;j++)sum+=pool[j]*listenerWeight(640+2*(8*i+j));
  q=q<-32?-32:q>32?32:q;
  v=(residual[i]>>3)+q+(m>>(memoryRoute>=2?2:1))+(sum>>6);
  gruState[i]=v<-32?-32:v>32?32:v;
  dreamMemory[i]=(q+m)>>1;
 }
}
/* One gated read per segment, conditioned on the current decoder state. */
static void readAttention(void){
 int pool[8]={0},i,j,k;
 for(k=0;k<4;k++){
  int dot=0,gate;
  for(j=0;j<8;j++)dot+=gruState[j]*slots[k][j];
  gate=gateValue(dot>>8,9216);
  for(j=0;j<8;j++)pool[j]+=gate*slots[k][j];
 }
 for(i=0;i<32;i++){
  int sum=0,v;
  for(j=0;j<8;j++)sum+=(pool[j]>>5)*listenerWeight(1280+2*(8*i+j));
  v=gruState[i]+(sum>>8);
  v=(v<-32?-32:v>32?32:v)+(world[114UL*32768+8192+lastInput]?residual[i]*3:0);
  activation[i]=v;
 }
}
static void adaptCandidates(token prev){
 unsigned i;
 projectedFocus=0;
 if(!deepFocus[0] || (!readToken && !world[114UL*32768+4096+deepFocus[0]]) ||
    !world[114UL*32768+8192+prev])return;
 for(i=0;i<batchCount;i++)if(pairAt(packedAddress+2+2*i)==deepFocus[0])return;
 if(batchCount<127)batchCount++;
 projectedFocus=deepFocus[0];
}
