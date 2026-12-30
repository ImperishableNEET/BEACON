/* Twelve player statements plus the current question and last image.
   Keep exact wording so that speaker, negation and word order survive. */
#ifdef __CC65__
#pragma bss-name(push,"EPISODES")
#endif
static char episodes[12][29],missing[29],detailText[29],imageText[57];
static u8 cursor,waitingDetail,episodeCount;
#ifdef __CC65__
#pragma bss-name(pop)
#endif

#ifdef __CC65__
#pragma bss-name(push,"EVENTS")
#endif
static char objects[3][29];
static u8 latest,owned[3];
#define objectName objects[latest]
#ifdef __CC65__
#pragma bss-name(pop)
#endif
static void clearThreads(void){
 memset(episodes,0,sizeof episodes);
 cursor=episodeCount=waitingDetail=0;
 memset(objects,0,sizeof objects);
 memset(owned,0,sizeof owned);
 latest=0;
 *missing=*detailText=*imageText=0;
}
static void storeStatement(void){
 strcpy(episodes[cursor],line);
 cursor=(cursor+1)%12;
 if(episodeCount<12)episodeCount++;
}
static u8 recallStatement(char *key){
 u8 i;
 for(i=0;i<episodeCount;i++){
  char *s=episodes[(cursor+11-i)%12];
  char *match=strstr(s,key);
  if(match && (match==s || !letter(match[-1])) && !letter(match[strlen(key)])){
   join("YOU SAID\037",s,".");
   return 1;
  }
 }
 say("I CAN'T FIND THAT IN OUR CONVERSATION.");
 return 1;
}
/* Resolve simple actor/action questions against the newest matching
   statement. Quote the original words to preserve tense and perspective. */
static u8 whoDid(void){
 u8 i;
 char *s,*verb;
 const char *key=line+4;
 if(strncmp(line,"WHO ",4) || !*key)return 0;
 for(i=0;i<episodeCount;i++){
  s=episodes[(cursor+11-i)%12];
  if(strncmp(s,"THE ",4) && strncmp(s,"MY ",3))continue;
  verb=strchr(s+4,' ');
  if(verb && same(verb+1,key)){
   join("YOU SAID\037",s,".");
   return 1;
  }
 }
 return 0;
}
static void keepImage(void){
 u8 i,n=0;
 char c;
 if(!recurrentOnly || lastCue==CHAT_KEEPER)return;
 for(i=0;i<192 && n<56;i++){
  c=screen[256+i];
  if(c==' ' && (!n || imageText[n-1]==' '))continue;
  imageText[n++]=c;
  if(c=='.'||c=='?')break;
 }
 imageText[n]=0;
}
/* A determiner anchors a noun phrase. Keep the player's wording in
   history, and strip common time/place adjuncts only from the log. */
static u8 noteEvent(u8 i,char *p){
 static const char *const tails[]={" LAST NIGHT"," TODAY"," YESTERDAY"," THIS MORNING"," IN "," AT "," ON "," NEAR "," BY "," UNDER "," WITH "," AND "};
 u8 j,mine=!strncmp(p,"MY ",3);
 char *end;
 const char *article="THE ";
 if(i==1 && (has("RED") || has("BLUE")) && (has("LAMP") || has("LIGHT") || has("FLASH")))return 0;
 if(!strncmp(p,"A ",2)){article="A ";p+=2;}
 else if(!strncmp(p,"AN ",3)){article="AN ";p+=3;}
 else if(mine){article="YOUR ";p+=3;}
 else if(!strncmp(p,"THE ",4))p+=4;
 else{
  /* Bare nouns such as KEYS are useful. Skip pronouns and clauses. */
  if(i==1 && has("YOU") && !recurrentOnly && !strchr(p,' ')){
   say("YOU SAW ME? I ONLY KNOW HOW I LOOK FROM INSIDE.");
   return 1;
  }
  if(strchr(p,' ') || has("OUT") || has("YOU") || has("IT") ||
     has("HIM") || has("HER") || has("THEM") || has("MYSELF") ||
     has("RED") || has("BLUE") || has("A") || has("AN") ||
     has("MY") || has("THE") || has("THAT"))return 0;
  article="";
 }
 detail(p,answer,28);
 for(j=0;j<sizeof(tails)/sizeof(tails[0]);j++){
  end=strstr(answer,tails[j]);
  if(end)*end=0;
 }
 if(!*answer)return 0;
 latest=i;
 owned[i]=mine;
 strcpy(objectName,answer);
 if(recurrentOnly)return 0;
 if(i==2){
  join(mine?"YOU LOST YOUR ":"YOU LOST THE ",objectName,". I'M LISTENING.");
 }else{
  join(article,objectName,". I'LL PUT IT IN THE LOG.");
 }
 return 1;
}
/* One last object per verb. Keep the generated Deep reply when it
   names the remembered object as a whole word. */
static u8 eventReply(void){
 static const char *const past[]={"I FOUND","I SAW","I LOST"};
 static const char *const ask[]={"WHAT DID I FIND","WHAT DID I SEE","WHAT DID I LOSE"};
 u8 i;
 char *p;
 for(i=0;i<3;i++){
  p=find(past[i]);
  if(p && *p && !strncmp(line,past[i],strlen(past[i]))){
   return noteEvent(i,p);
  }
  p=find(ask[i]);
  if(p && !*p){
   p=objects[i];
   if(!*p && i==1 && !freeChat)return 0;
   if(!*p){say("I DON'T REMEMBER. WILL YOU TELL ME?");return 1;}
   if(recurrentOnly && chatting){
    chat();
    {
     char *hit=strstr(answer,p);
     if(hit && (hit==answer || !letter(hit[-1])) && !letter(hit[strlen(p)])){
      keepImage();
      return 1;
     }
    }
   }
   join(owned[i]?"YOU TOLD ME ABOUT YOUR ":"YOU TOLD ME ABOUT THE ",p,".");
   return 1;
  }
 }
 return 0;
}
static u8 threadReply(void){
 char *p;
 if(has("KEEPER") || (keeperReference && (has("HE")||has("HIM"))))return 0;
 if(whoDid())return 1;
 if(same(line,"WHAT DID YOU DREAM")||same(line,"WHAT DID YOU IMAGINE")){
  if(*imageText)join("ON THE DREAM CHANNEL I SAID\037",imageText,"");
  else say("I HAVEN'T DREAMED ON THIS WATCH.");
  return 1;
 }
 if((p=find("WHAT DID I SAY ABOUT")) && *p)return recallStatement(p);
 if((p=find("BACK TO")) && *p)return recallStatement(p);
 if(waitingDetail && (has("RESCUE")||has("SIGNAL")||has("I FOUND")||has("TALK ABOUT")))waitingDetail=0;
 if(eventReply())return 1;
 if(*objectName){
  if(same(line,"CAN YOU SEE IT") && !recurrentOnly){
   join("I CAN JUST MAKE OUT YOUR ",objectName,". WHERE DID YOU FIND IT?");
   return 1;
  }
  if((p=find("NO IT WAS AN")) || (p=find("NO IT WAS A")) || (p=find("NO I MEANT A")) ||
     (p=find("ACTUALLY IT WAS A")) || (p=find("I MEANT A"))){
   if(*p){
    if(recurrentOnly)resetRecall();
    detail(p,objectName,28);
    join("",objectName,". I HEARD YOU WRONG.");
    return 1;
   }
  }
  if(same(line,"WHAT WAS IT")||same(line,"WHAT WAS IT?")){
   join(owned[latest]?"YOU TOLD ME ABOUT YOUR ":"YOU TOLD ME ABOUT THE ",objectName,".");
   return 1;
  }
 }
 if((p=find("I MISS MY")) && *p){
  detail(p,missing,28);
  *detailText=0;
  waitingDetail=1;
  if(!recurrentOnly){
   join("WHAT DO YOU MISS MOST ABOUT YOUR ",missing,"?");
   return 1;
  }
  return 0;
 }
 if(waitingDetail==3 && (same(line,"FIRST")||same(line,"SECOND"))){
  waitingDetail=0;
  join("YOUR ",same(line,"FIRST")?missing:objectName,". I'M LISTENING.");
  return 1;
 }
 if(*missing && *objectName && same(line,"WHICH ONE")){
  waitingDetail=3;
  answer[0]=0;add("YOUR ");add(missing);add(" OR THE ");add(objectName);add("?");say(answer);
  return 1;
 }
 if(*missing && (same(line,"WHO DO I MISS")||same(line,"WHAT DO I MISS"))){
  join("YOUR ",missing,*detailText?". I REMEMBER WHAT YOU TOLD ME.":".");
  return 1;
 }
 if(*detailText && (same(line,"WHAT ABOUT THEM")||same(line,"WHAT DID I MISS"))){
  join("YOU SAID\037",detailText,".");
  return 1;
 }
 if(waitingDetail==1 && (has("HIS")||has("HER")||has("THEIR")) && !has("WHAT") && !has("WHY")){
  detail(line,detailText,28);
  waitingDetail=2;
  if(has("VOICE"))join("WHEN YOU THINK OF YOUR ",missing,", CAN YOU STILL HEAR IT?");
  else join("DOES THAT BRING YOUR ",missing," A LITTLE CLOSER?");
  return 1;
 }
 if(waitingDetail==2 && (same(line,"YES")||same(line,"NO")||same(line,"SOMETIMES"))){
  waitingDetail=0;
  if(same(line,"NO"))say("SOME NIGHTS I ONLY HEAR THE SEA. I'LL STAY HERE.");
  else join("I'LL KEEP THE CHANNEL QUIET FOR YOUR ",missing,".");
  return 1;
 }
 if(freeChat && (has("I LIKE")||has("I DISLIKE")||has("WHAT DO I LIKE")||
    has("WHY DO I LIKE")||has("WHAT DO I DISLIKE")||has("I DON'T LIKE")||
    (awaiting && has("BECAUSE"))))return memory();
 return 0;
}
