/* One edit on a single unknown word. Never propose commands. */
static const char * const vocab[]={
 "FINCH","TERN","GULL","SWAN","LIGHT","SOUND","FLEET","STORM","DREAM",
 "FRIEND","MUSIC","RADIO","COLOR","CREW","BELL","HORN","SCARED","LONELY",
 "STORY","WEATHER","OCEAN","LIGHTHOUSE","SIGNAL",0};
static const char *pending;
static u8 nearWord(const char *word){
 u8 a=0,b,n=0;
 while(word[n])++n;
 if(len+1<n||n+1<len)return 0;
 while(a<len && line[a]==word[a])++a;
 if(a==len && n==len)return 0;
 b=a;
 if(len==n){
  if(a+1<len && line[a]==word[a+1] && line[a+1]==word[a]){a+=2;b+=2;}
  else {++a;++b;}
 }else if(len>n)++a;else ++b;
 while(a<len && line[a]==word[b]){++a;++b;}
 return a==len && b==n;
}
static u8 suggest(void){
 u8 i;
 if(len<4 || len>11)return 0;
 for(i=0;i<len;i++)if(!letter(line[i]))return 0;
 for(i=0;vocab[i];i++)if(nearWord(vocab[i])){
  if(pending){pending=0;return 0;}
  pending=vocab[i];
 }
 if(!pending)return 0;
 join("DID YOU MEAN ",pending,"? SAY YES OR TRY AGAIN.");return 1;
}
static void load(const char *s);
static u8 clarify(void){
 const char *p=pending;
 pending=0;
 if(!p)return 0;
 if(same(line,"NO")){say("COPY. TRY ANOTHER WORD.");return 1;}
 if(same(line,"YES")||same(line,"YES?")){
  load(p);indexWords();
 }
 return 0;
}
