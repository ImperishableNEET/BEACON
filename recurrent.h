/* Signed byte embeddings, with ties rounded to even as in PyTorch. */
static signed char promptState[32], trace[16];
static int promptSum[32], stance[4];
static u8 recurrentOnly, decoder, expanded;
#ifdef __CC65__
#pragma code-name(push, "DECODER")
#define activation ((volatile signed char*)0x3600)
#define recurrentScore(index,t) (*(volatile int*)(0x3500u+(index)))
#define batchCount (*(volatile u8*)0x3005)
#else
static signed char activation[32];
static u8 batchCount;
static unsigned packedAddress;
static int recurrentDot(token t){
 int sum=0,i;
 for(i=0;i<32;i++)
  sum+=activation[i]*(signed char)world[(35+84)*32768UL+32UL*t+i];
 return sum;
}
#define recurrentScore(index,t) recurrentDot(t)
#endif

static void encodePrompt(void){
 unsigned first=32,second=32,feature;
 u8 ch,j,i;
 memset(stance,0,sizeof(stance));
 memset(promptSum,0,sizeof(promptSum));
 for(j=0;j<len;j++){
  ch=letter(line[j])?line[j]:32;
  feature=((first*31+second)*31+ch)&8191;
  if(recurrentOnly){
   bank=237+(feature>>10);
   address=(feature&1023)*32;
   for(i=0;i<32;i++){
    int value=(signed char)farRead(address+i);
    promptSum[i]+=value;
   }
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
 if(!recurrentOnly)return;
 for(i=0;i<32;i++){
  /* Offset by an even multiple of eight so all shifts are unsigned. */
  feature=512+promptSum[i];
  feature=(feature+3+((feature>>3)&1))>>3;
  promptState[i]=feature<40?-24:feature>88?24:(int)feature-64;
 }
 memset(trace,0,sizeof(trace));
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

static void advanceState(token prev){
 u8 i;
 int value;
 bank=245+(prev>>10);
 address=(prev&1023)*32;
 for(i=0;i<32;i++){
  value=(signed char)farRead(address+i);
  if(i>=16){
   value+=trace[i-16]+64;
   value=((value+((value>>1)&1))>>1)-32;
   trace[i-16]=value;
  }
  activation[i]=value+promptState[i];
 }
}

static u8 prepareBatch(token prev){
#ifdef __CC65__
 *(volatile u8*)0x3004=expanded;
 *(volatile u8*)0x3006=decoder;
 return scoreBatch(prev);
#else
 unsigned a=prev*3;
 bank=229;
 packedAddress=pairAt(a);
 bank=(farRead(a+2)-192)*2+128+(packedAddress>>15);
 packedAddress&=32767;
 batchCount=farRead(packedAddress+expanded);
 return 1;
#endif
}

#ifdef __CC65__
extern const u8 jitter[256];
#define sampleNoise() jitter[dice()]
#else
#define sampleNoise() ((unsigned)dice()/3)
#endif
#define candidateScore(i,t) (decoder ? 16384+recurrentScore(i,t) : scoreAt(i,t))

static void readPiece(token word){
 bank=229;
 address=16384+(word-3072)*10;
 extract(wordBuf,9);
}
#ifdef __CC65__
#pragma code-name(pop)
#endif
