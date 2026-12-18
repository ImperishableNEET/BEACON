#include <stdlib.h>
/* Each bank has 256 offset buckets. Verify the full key after hashing. */
#ifdef __CC65__
#define bank (*(volatile u8*)0x1e)
extern u8 __fastcall__ farRead(unsigned addr);
#else
static u8 bank,world[126*32768];
static u8 farRead(unsigned a){assert(a<32768 && bank>=130);return world[(bank-130)*32768UL+a];}
#endif
static char previous[30];
static char subjectKey[30],related[111],lookup[30],definition[112];
static char learned[8][29],meaning[8][29];
static u8 slot,engaged,custom,asked;
static unsigned address;
static void extract(char *s,u8 n){
 u8 c;
 while((c=farRead(address++))!=0)if(n){*s++=c;--n;}
 *s=0;
}
static u8 retrieve(char *s){
 unsigned short h=0,a;
 u8 i,n;
 if(!*s)return 0;
 for(i=0;i<8;i++)if(same(s,learned[i])){
  strcpy(definition,meaning[i]);related[0]=0;custom=2;return 1;
 }
 for(i=0;s[i];i++)h=(h<<5)-h+s[i];
 bank=130+((u8)h)%35;
 a=(h>>8)*2;
 address=farRead(a)+256u*farRead(a+1);
 while((n=farRead(address))!=0){
  for(i=0;s[i] && farRead(address+1+i)==s[i];i++);
  if(!s[i]&&!farRead(address+1+i)){
   address+=i+2;
   extract(definition,110);extract(related,109);
   custom=related[0]==1;return 1;
  }
  address+=n;
 }
 return 0;
}
static void present(char *s){
 if(*subjectKey && !same(subjectKey,s))strcpy(previous,subjectKey);
 strcpy(subjectKey,s);engaged=1;asked=0;
 if(custom==1)say(definition);
 else if(custom==2){
  answer[0]=0;add("YOU TOLD ME\037");add(subjectKey);add(" IS ");add(definition);say(answer);
 }
 else join(subjectKey,"\037 ",definition);

}
static u8 searchTerm(char *s){
 u8 n;
 if(!*s)return 0;
 if(s!=lookup)strcpy(lookup,s);n=strlen(lookup);
 while(n && (lookup[n-1]=='?'||lookup[n-1]=='.'||lookup[n-1]=='!'||lookup[n-1]==' '))lookup[--n]=0;
 if(n<2)return 0;
 if(retrieve(lookup)){present(lookup);return 1;}
 if(n>3 && lookup[n-1]=='S'){
  lookup[n-1]=0;
  if(retrieve(lookup)){present(lookup);return 1;}
 }
 return 0;
}
static u8 learn(void){
 char *p,*q;u8 n;
 if(has("FORGET ME")||has("FORGET EVERYTHING")){
  memset(learned,0,sizeof learned);memset(meaning,0,sizeof meaning);
  *previous=*subjectKey=0;engaged=0;return 0;
 }
 p=find("TEACH");
 if(!p)return 0;
 q=strstr(p," IS ");
 if(!q||!q[4]){say("TRY TEACH MIRA IS MY CAT.");return 1;}
 n=q-p;memcpy(lookup,p,n);lookup[n]=0;
 for(n=0;n<8;n++)if(same(learned[n],lookup))break;
 if(n==8){n=slot;slot=(slot+1)&7;}
 strcpy(learned[n],lookup);strcpy(meaning[n],q+4);
 searchTerm(lookup);return 1;
}
static u8 explore(void){
 char *p;
 if(*previous && (same(line,"BACK")||same(line,"PREVIOUS TOPIC")) && engaged)return searchTerm(previous);
 if(engaged && (same(line,"WHAT IS IT")||same(line,"WHAT IS THAT")||same(line,"IT?")))return searchTerm(subjectKey);
 if(engaged && (same(line,"WHY")||same(line,"WHY?")||has("MORE")||has("GO ON")||has("RELATED"))){
  if(custom==1 && !asked){say(related+1);asked=1;return 1;}
  if(!custom && *related && searchTerm(related))return 1;
  if(custom==2){
   p=definition;
   if(!strncmp(p,"MY ",3))p+=3;
   if(strlen(p)<29 && searchTerm(p))return 1;
  }
  join("WHAT INTERESTS YOU ABOUT ",subjectKey,"?");return 1;
 }
 engaged=0;
 if((p=find("WHAT ABOUT"))||(p=find("HAVE YOU HEARD OF"))||(p=find("DEFINE"))||(p=find("TELL ME ABOUT"))||(p=find("LET'S TALK ABOUT"))||
    (p=find("WHAT IS"))||(p=find("WHAT ARE"))||(p=find("WHO IS"))||
    (p=find("DO YOU KNOW"))||(p=find("THINK OF"))||(p=find("TALK ABOUT"))||
    (p=find("EXPLAIN"))||(p=find("I FEEL"))||(p=find("I AM"))){
  if( p[0]=='A' && p[1]==' ')p+=2;
  if(!strncmp(p,"THE ",4))p+=4;
  if(searchTerm(p))return 1;
  if(has("DEFINE")||has("WHAT IS")||has("WHO IS")||has("TELL ME ABOUT")){
   join("I DON'T KNOW ENOUGH ABOUT ",p,". CAN YOU TEACH ME?");return 1;
  }
  return 0;
 }
 if((p=find("IS")) && p==line+3 && strlen(p)>3){
  char *q=strstr(p," A ");
  if(q && q[3]){
   memcpy(lookup,p,q-p);lookup[q-p]=0;
   if(retrieve(lookup)){
    present(lookup);
    if(!custom){
     strcpy(lookup,q+3);
     if(lookup[strlen(lookup)-1]=='?')lookup[strlen(lookup)-1]=0;
     if(*lookup && (same(lookup,related)||strstr(definition,lookup)))
      join("THE WORDS ARE LINKED.\037",subjectKey,". ASK MORE.");
    }
    return 1;
   }
  }
 }
 if(has("SKY")&&has("BLUE"))return searchTerm("SKY BLUE");
 return 0;
}
static u8 arithmetic(void){
 unsigned a=0,b=0,v;char *p=line,op;u8 neg=0;
 if(*p<'0'||*p>'9')return 0;
 while(*p>='0'&&*p<='9'){if(a>99)return 0;a=a*10+*p++-'0';}
 while(*p==' ')++p;
 if(!*p||!strchr("+-*/",*p))return 0;
 op=*p++;while(*p==' ')++p;
 if(*p<'0'||*p>'9')return 0;
 while(*p>='0'&&*p<='9'){if(b>99)return 0;b=b*10+*p++-'0';}
 while(*p==' ')++p;
 if(*p=='?'||*p=='=')++p;
 while(*p==' ')++p;
 if(*p)return 0;
 if(op=='+')v=a+b;
 else if(op=='-'){neg=a<b;v=neg?b-a:a-b;}
 else if(op=='*'){
  if(b && a>65535u/b){say("PRODUCT EXCEEDS 65535.");return 1;}
  v=a*b;
 }else{
  if(!b){say("DIVISION BY ZERO IS UNDEFINED.");return 1;}
  v=a/b;
 }
 strcpy(answer,neg?"= -":"= ");utoa(v,answer+strlen(answer),10);
 if(op=='/' && a%b){add(" REMAINDER ");utoa(a%b,answer+strlen(answer),10);}
 say(answer);return 1;
}
