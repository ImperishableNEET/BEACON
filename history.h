#include <string.h>
/* Three exchanges in WRAM. Save the rendered rows, including line breaks.
   Browsing does not overwrite the history or change game evidence. */
static u8 pages[3][192],head,count,offset;
static char questions[3][29];
static void eraseHistory(void){
 u8 i;
 for(i=0;i<3;i++){
  memset(pages[i],32,192);
  blank((u8*)questions[i],29);
 }
 head=count=offset=0;
}
static void exchange(void){
 u8 i,j;
 if((same(line,"REPEAT")||same(line,"OLDER")||same(line,"HISTORY")||
    same(line,"WHAT DID I SAY")||same(line,"WHAT DID I ASK"))){
  if(!count){say("NO MESSAGES STORED YET.");return;}
  if(same(line,"OLDER")){
   if(offset+1>=count){say("START OF LOG. SAY REPEAT FOR MY LATEST REPLY.");return;}
   ++offset;
  }else offset=0;
  if(same(line,"HISTORY")||same(line,"WHAT DID I SAY")||same(line,"WHAT DID I ASK")){
   answer[0]=0;add("YOU SAID, NEWEST FIRST\037");
   for(j=0;j<count;j++){add(questions[(head+2-j)%3]);add("\037");}
   say(answer);return;
  }
  j=(head+2-offset)%3;
  memcpy(at(8,0),pages[j],192);
  return;
 }
 if(has("FORGET ME")||has("FORGET EVERYTHING")||has("FORGET MY NAME")){
  eraseHistory();clearThreads();resetRecall();respond();return;
 }
 if(same(line,"WHAT DID YOU SAY") && count){
  memcpy(at(8,0),pages[(head+2)%3],192);
  return;
 }
 offset=0;
 for(i=0;i<=len;i++)questions[head][i]=line[i];
 if(!threadReply()){
  respond();
  if(recurrentOnly && chatting && !has("KEEPER"))keepImage();
 }
 if(!has("KEEPER") && !has("BACK TO") && !has("WHAT") && !has("WHO") && !has("WHY") &&
    !same(line,"DC") && !same(line,"NW") && !same(line,"FC"))storeStatement();
 memcpy(pages[head],at(8,0),192);
 head=(head+1)%3;if(count<3)++count;
}
