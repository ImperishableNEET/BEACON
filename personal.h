/* Remember the player's current concern independently of case and dictionary state. */
static char aim[29],reasonWhy[29];
static u8 concern;
static u8 listen(void){
 char *p;
 if(has("FORGET ME")||has("FORGET EVERYTHING")){
  concern=0;*aim=*reasonWhy=0;return 0;
 }
 if((p=find("I WANT TO"))||(p=find("I WISH I COULD"))||(p=find("MY GOAL IS TO"))){
  if(!*p)return 0;
  strcpy(aim,p);*reasonWhy=0;concern=1;
  join("YOU WANT TO ",aim,". WHAT WOULD THAT CHANGE FOR YOU?");return 1;
 }
 if(has("MY GOAL")||has("WHAT DO I WANT")){
  if(!*aim)say("TELL ME WHAT YOU WANT TO DO.");
  else{
   answer[0]=0;add("YOU WANT TO ");add(aim);
   if(*reasonWhy){add(".\037YOUR REASON WAS\037");add(reasonWhy);}
   say(answer);concern=1;
  }
  return 1;
 }
 if(concern && (p=find("BECAUSE")) && *p){
  strcpy(reasonWhy,p);
  join("SO IF YOU COULD ",aim,", WOULD THAT BE ENOUGH OR IS THERE MORE TO IT?");concern=2;return 1;
 }
 if(concern && (has("HOW")||has("MORE")||has("YES")||has("NO")) && len<7){
  join("TO ",aim,", WHAT WOULD YOU NEED THAT YOU DON'T HAVE YET?");concern=0;return 1;
 }
 concern=0;
 if((p=find("SHOULD I"))&&*p){
  join("IF YOU DID ",p," WHAT WOULD YOU GAIN? WHAT WOULD BE HARD TO UNDO?");return 1;
 }
 if((p=find("I THINK"))&&*p){
  join("YOU SAID\037 ",p,"\037WHAT LED YOU TO THAT VIEW?");return 1;
 }
 if((p=find("I MISS"))&&*p){
  join("WHAT DO YOU MISS MOST ABOUT ",p,"?");return 1;
 }
 if((p=find("I HAVE A"))&&*p){
  join("TELL ME SOMETHING ABOUT YOUR ",p,".");return 1;
 }
 if(has("HOW DO YOU WORK")||has("HOW DO YOU THINK")){
  say("I LOOK UP WORDS AND TRACK OUR CONVERSATION. FOR POEMS I PREDICT WORDS WITH A SMALL NEURAL NETWORK.");return 1;
 }
 if(has("WHAT CAN YOU DO")){
  say("TRY THESE\037WHAT IS GRAVITY\037MORE\037TEACH JO IS MY FRIEND\037POEM ABOUT NIGHT\03717*23");return 1;
 }
 return 0;
}
