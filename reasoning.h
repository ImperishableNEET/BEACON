/* Boat numbers encode lamp and sound. Only revealed bits may rule a boat out. */
static u8 focus=4, peer=4, discussing;
static const char *color(u8 b){return b&1?"BLUE":"RED";}
static const char *noise(u8 b){return b&2?"HORN":"BELL";}
static u8 conflict(u8 b){return (target^b)&flags;}
static void signature(u8 b){
 add(boats[b]);add("  ");add(color(b));add("  ");add(noise(b));add("\037");
}
static void evidence(void){
 add("SOS    ");add(flags&1?color(target):(const char*)"----");add("  ");
 add(flags&2?noise(target):(const char*)"----");add("\037");
}
static void explain(u8 b){
 u8 diff=conflict(b);
 answer[0]=0;signature(b);evidence();
 if(diff)add(diff==3?"BOTH SIGNALS DISAGREE.":diff==1?"THE LAMP RULES IT OUT.":"THE SOUND RULES IT OUT.");
 else if(flags==3){add("BOTH MATCH. ONLY ");add(boats[b]);add(" FITS.");}
 else add(flags==1?"COLOR FITS. ASK WHAT I HEARD.":flags==2?"SOUND FITS. ASK WHAT I SAW.":"NO CLUES YET. ASK WHAT I SAW AND HEARD.");
 say(answer);
}
static void comparePair(void){
 u8 d=focus^peer;
 answer[0]=0;signature(focus);signature(peer);evidence();
 if(conflict(focus)&&conflict(peer))add("NEITHER FITS.");
 else if(conflict(focus)||conflict(peer)){
  add(boats[conflict(focus)?peer:focus]);add(" FITS OF THESE TWO.");
 }else add(d==1?"ASK ABOUT COLOR TO DECIDE.":d==2?"ASK ABOUT SOUND TO DECIDE.":"EITHER CLUE CAN SPLIT THEM.");
 say(answer);
}
static void candidates(void){
 u8 i;
 answer[0]=0;evidence();add("STILL POSSIBLE\037");
 focus=peer=4;discussing=1;
 for(i=0;i<4;i++)if(!conflict(i)){
  signature(i);
  if(flags){if(focus==4)focus=i;else peer=i;}
 }
 say(answer);
}
static void consider(u8 b){
 u8 j;char *first,*other;
 focus=b;peer=4;discussing=1;
 first=find(boats[b]);
 for(j=b+1;j<4;j++)if((other=find(boats[j]))!=0){
  if(peer!=4){candidates();return;}
  if(other<first){peer=b;focus=j;}else peer=j;
 }
 if(peer!=4)comparePair();else explain(b);
}

/* Constraints are sets over the four log entries. A scenario never writes flags. */
static u8 scenario, pool, selected;
static const char * const traits[]={"RED","BLUE","BELL","HORN"};
static const u8 sets[]={5,10,3,12};
static void listPool(void){
 u8 j;
 answer[0]=0;add("IN THAT SCENARIO\037");
 focus=peer=4;selected=0;
 for(j=0;j<4;j++)if(pool&(1<<j)){
  signature(j);
  if(focus==4)focus=j;else if(peer==4)peer=j;
 }
 if(!pool)add("NO BOAT FITS THAT LOG.");
 else if(flags==3 && !(pool&(1<<target)))add("ACTUAL SOS DIFFERS.");
 else add("LOG ONLY. SOS UNCHANGED.");
 say(answer);
}
/* Look immediately behind a trait, ignoring separators. */
static u8 negative(char *end,u8 n){
 char *p=end;
 while(p>line && !letter(p[-1]))--p;
 p-=n;
 while(p>line && !letter(p[-1]))--p;
 end=p;
 while(p>line && letter(p[-1]))--p;
 return (end-p==3 && p[0]=='N' && p[1]=='O' && p[2]=='T') ||
        (end-p==2 && p[0]=='N' && p[1]=='O') ||
        (end-p==7 && p[0]=='W' && p[1]=='I' && p[2]=='T' && p[3]=='H' && p[4]=='O' && p[5]=='U' && p[6]=='T');
}
static u8 filterLog(void){
 u8 j,m=15,a=0,v,neg=0,alternatives=has("OR");
 char *p;
 for(j=0;j<4;j++)if((p=find(traits[j]))!=0){
  v=sets[j];
  if(negative(p,j?4:3)){v^=15;neg=1;}
  m&=v;a|=v;
 }
 if(!a)return 0;
 if(alternatives)m=a;
 if(has("IF")||has("SUPPOSE")||has("ASSUME")||has("WHICH")||has("WITH")||
    has("HAS")||has("HAVE")||has("LOG")||has("BOATS")||has("LIST")||
    (scenario && (has("AND")||has("ALSO")||has("BUT")||neg))){
  if(scenario && (has("AND")||has("ALSO")||has("BUT")||neg) && !has("IF"))pool&=m;
  else pool=m;
  scenario=1;discussing=0;listPool();return 1;
 }
 if(!neg && !has("IS") && !has("WAS") && !has("RIGHT") && !has("DID"))return 0;
 scenario=discussing=0;
 if(has("RED")||has("BLUE"))flags|=1;
 if(has("HORN")||has("BELL"))flags|=2;
 answer[0]=0;add(m&(1<<target)?"THAT FITS MY RECORDING.\037":"THAT DOESN'T FIT.\037");
 evidence();add(flags==3?"ASK WHO IS LEFT.":flags==1?"ASK ABOUT SOUND.":"ASK ABOUT COLOR.");say(answer);return 1;
}
