/* Volatile personal memory is independent of the watch. */
static char dislike[16], reason[21];
static u8 awaiting, personal;
static u8 same(const char *a,const char *b){
 while(*a && *a==*b){++a;++b;}
 return *a==*b;
}
static void detail(char *p,char *dst,u8 limit){
 u8 n=0;
 while(*p && n<limit && *p!='?' && *p!=',' && *p!='.')dst[n++]=*p++;
 while(n && dst[n-1]==' ')--n;
 dst[n]=0;
}
static void recall(void){
 answer[0]=0;
 if(*name){add("YOU ARE ");add(name);add(".\037");}
 if(*like){add("YOU LIKE ");add(like);add(".\037");}
 if(*reason){add("BECAUSE ");add(reason);add(". ");}
 if(*dislike){if(*reason)add("\037");add("YOU DISLIKE ");add(dislike);add(".");}
 say(*answer?answer:"I DON'T KNOW YOU YET. TRY CALL ME JO.");
}
static u8 memory(void){
 char *p;u8 was=awaiting,prior=personal;
 awaiting=0;personal=1;
 if(has("FORGET ME")||has("FORGET EVERYTHING")){
  *name=*like=*reason=*dislike=0;say("I CLEARED YOUR DETAILS. I LEAVE A LIGHT WHERE YOUR VOICE WAS.");return 1;
 }
 if(has("FORGET MY NAME")){*name=0;say("NAME CLEARED, OPERATOR.");return 1;}
 if(has("DON'T CALL ME")||has("DONT CALL ME")||has("DO NOT CALL ME")){
  say("WHAT SHOULD I CALL YOU? TRY MY NAME IS ...");return 1;
 }
 if((p=find("MY NAME IS")) || (p=find("CALL ME"))){
  if(*p){detail(p,name,12);join("COPY THAT, ",name,ended?".":". I'M IRIS. CAN YOU HELP ME FIND A BOAT?");return 1;}
 }
 if(has("MY NAME")||has("WHO AM I")){
  if(*name)join("YOU'RE ",name,", MY VOICE ON THE SHORE.");
  else say("YOU NEVER SIGNED IN. TRY MY NAME IS ...");
  return 1;
 }
 if(has("WHAT DO I LIKE")||has("REMEMBER")||has("ABOUT ME")||has("WHAT DO I DISLIKE")||has("WHY DO I LIKE")||(prior && has("WHY") && len<=4)){
  recall();return 1;
 }
 if((p=find("I DON'T LIKE"))||(p=find("I DONT LIKE"))||(p=find("I DO NOT LIKE"))||
    (p=find("I DISLIKE"))||(p=find("I HATE"))){
  if(*p){
   detail(p,dislike,15);
   if(same(dislike,like))*like=*reason=0;
   join("I'LL REMEMBER. YOU DISLIKE ",dislike,".");return 1;
  }
 }
 if((p=find("I LIKE"))||(p=find("I LOVE"))||(p=find("I PREFER"))){
  if(*p){
   detail(p,like,15);*reason=0;
   if(same(dislike,like))*dislike=0;
   awaiting=1;join("WHAT IS IT ABOUT ",like," THAT YOU LIKE?");return 1;
  }
 }
 if(*like && ((p=find("BECAUSE")) || (was && (p=find("IT IS"))) || (was && (p=find("IT'S"))))){
  if(*p){detail(p,reason,19);join("SO YOU LIKE ",like,". I'LL REMEMBER WHY.");return 1;}
 }
 personal=0;return 0;
}
