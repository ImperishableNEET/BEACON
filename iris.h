/* Constrained neural decoding. The host test implements the same fixed-point operations. */
#ifdef __CC65__
extern u8 hidden[32];
extern u8 __fastcall__ readModel(unsigned address);
extern void __fastcall__ feed(u8 token);
extern unsigned __fastcall__ rank(u8 token);
#else
static u8 hidden[32],model[32768];
static u8 readModel(unsigned a){assert(a<32768);return model[a];}
static void feed(u8 t){int j;for(j=0;j<32;j++)hidden[j]=(7*hidden[j]+model[32*t+j]+4)/8;}
static unsigned rank(u8 t){unsigned r=0,j;for(j=0;j<32;j++)r+=hidden[j]*model[8192+32*t+j];return r;}
#endif
static u8 mood, lastPattern=255;
static unsigned short rng;
static u8 dice(void){
 rng^=rng<<7;rng^=rng>>9;rng^=rng<<8;
 return (u8)rng;
}
static void compose(u8 theme){
 u8 j,k,n,w,chosen,pattern,ch,used=0;
 unsigned ptr,best,value,addr;
 if(!rng)rng=0x4b21;
 pattern=dice()&15;
 if(pattern==lastPattern)pattern=(pattern+1)&15;
 lastPattern=pattern;mood=theme;
 memset(hidden,0,32);feed(theme);feed(theme);feed(theme);
 ptr=20480+128u*pattern;
 while((n=readModel(ptr++))!=0){
  best=0;chosen=0;
  for(j=0;j<n;j++){
   w=readModel(ptr++);
   if(n==1){chosen=w;break;}
   value=rank(w)+2*(unsigned)dice();
   if(!chosen || value>best){best=value;chosen=w;}
  }
  feed(chosen);
  if(n>1)feed(theme);
  addr=16384+16u*chosen;
  if(used && readModel(addr)!='.')answer[used++]=' ';
  for(k=0;k<15 && (ch=readModel(addr+k))!=0;k++)answer[used++]=ch;
 }
 answer[used]=0;say(answer);
}
/* Match an explicit subject, or inherit the conversational subject. */
static u8 subject(void){
 if(has("LONELY")||has("ALONE")||has("SAD")||has("SILENCE")||has("WIND")||has("LOSS"))return 1;
 if(has("HOPE")||has("HAPPY")||has("FUTURE")||has("SUN")||has("DAWN")||has("JOY"))return 2;
 if(has("DREAM")||has("DREAMS")||has("MOON")||has("MUSIC")||has("SLEEP"))return 3;
 if(has("RAIN")||has("STORM")||has("THUNDER")||has("WEATHER"))return 4;
 if(has("FRIEND")||has("LOVE")||has("FRIENDS")||has("KINDNESS")||has("TIDE"))return 5;
 if(has("NIGHT")||has("DARK")||has("SEA")||has("OCEAN")||has("STARS"))return 6;
 return 0;
}
static u8 poetic(void){
 u8 t=0;
 if(has("POEM")||has("POETRY")||has("VERSE")||has("WRITE")||has("IMAGINE")||has("THOUGHT")||has("INSPIRE")||has("DAYDREAM")){
  t=subject();
  if(!t && has("FAVORITE")){
   if(same(like,"RAIN"))t=4;
   if(same(like,"MUSIC"))t=3;
   if(same(like,"THE SEA"))t=6;
  }
  if(!t)t=mood?mood:1+seed%6;
 }else if(mood && (has("ANOTHER")||has("GO ON")||has("MORE")||has("INSTEAD")||has("ABOUT")||has("NOW"))){
  t=subject();if(!t)t=mood;
 }else if(has("THINK ABOUT")||has("FEEL ABOUT")||has("DESCRIBE")||has("REMIND YOU"))t=subject();
 else if(has("I AM ALONE")||has("I'M LONELY")||has("I FEEL LONELY"))t=1;
 else if(has("CHEER ME UP")||has("I NEED HOPE"))t=2;
 else if(has("TELL ME SOMETHING")||has("SURPRISE ME"))t=1+seed%6;
 if(!t){mood=0;return 0;}
 compose(t);return 1;
}
