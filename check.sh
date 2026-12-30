#!/bin/bash
# Host-only diagnostics. Compile the actual response code with a mock screen.
set -eu
temp=$(mktemp -d)
trap 'rm -f "$temp/check.c" "$temp/check"; rmdir "$temp"' EXIT
{
 echo '#include <assert.h>'
 echo '#include <stdio.h>'
 echo '#define utoa(v,p,r) sprintf(p,"%u",(unsigned)(v))'
 echo '#include <stdlib.h>'
 echo '#include <string.h>'
 sed -e 's/^#define screen .*/static u8 screen[1024];/' \
     -e '/^static void say/,/^}/s/^}$/ assert(!*s);\n}/' game.c
 cat <<'C'
volatile unsigned pad;
void frame(void){}
static void ask(const char *q){
 assert(strlen(q)<=28);load(q);indexWords();exchange();
 assert(!ended);
}
int main(void){
 FILE *in=fopen("iris.bin","rb");assert(in && fread(model,1,sizeof model,in)==sizeof model);fclose(in);
 in=fopen("world.bin","rb");assert(in && fread(world,1,35*32768,in)==35*32768);fclose(in);
 in=fopen("chat.bin","rb");assert(in && fread(world+35*32768,1,91*32768,in)==91*32768);fclose(in);
 in=fopen("replies.txt","rb");assert(in);
 {char reply[129]; unsigned offset=97*32768UL+0x6000;
  while(fgets(reply,sizeof reply,in)){
   reply[strcspn(reply,"\r\n")]=0;strcpy((char*)world+offset,reply);offset+=128;
  }
 }fclose(in);
 unsigned b,f,k,j,h;
 char q[32];
 {unsigned count=0;
 for(k=0;k<35;k++)for(j=0;j<256;j++){
  const unsigned char *base=world+k*32768;
  unsigned a=base[j*2]+256*base[j*2+1];
  while(base[a]){
   char *key=(char*)base+a+1;
   assert(strlen(key)<29 && retrieve(key));
   assert(!strcmp(definition,key+strlen(key)+1));
   present(key);count++;a+=base[a];
  }
 }
 printf("%u indexed entries verified\n",count);
 }
 locked=1;
 if(getenv("PROBE")){char s[30];recurrentOnly=getenv("DEEP")!=NULL;while(fgets(s,sizeof s,stdin)){s[strcspn(s,"\n")]=0;load(s);indexWords();chat();printf("%s | %s\n",s,answer);}return 0;}
 for(h=0;h<4;h++)for(f=0;f<4;f++){
  target=h;flags=f;
  for(b=0;b<4;b++){
   sprintf(q,"IS IT %s",boats[b]);ask(q);ask("WHY");
   assert(focus==b && flags==f);
   for(k=0;k<4;k++)if(k!=b){
    sprintf(q,"%s OR %s",boats[b],boats[k]);ask(q);
    assert(focus==b && peer==k);ask("SECOND");ask("WHY");ask("FIRST");
    assert(flags==f);
   }
   sprintf(q,"DON'T RESCUE %s",boats[b]);ask(q);
   sprintf(q,"RESCUE %s?",boats[b]);ask(q);
   for(j=0;j<4;j++){
    sprintf(q,"WHAT IF %s",traits[b]);ask(q);
    sprintf(q,"AND NOT %s",traits[j]);ask(q);
    assert(flags==f && pool==(sets[b]&~sets[j]));ask("ACTUAL SOS");
   }
  }
 }
 ask("CALL ME ABCDEFGHIJKL");ask("I DISLIKE ABCDEFGHIJKLMNO");
 ask("I LIKE ABCDEFGHIJKLMNP");ask("BECAUSE ABCDEFGHIJKLMNOPQRS");ask("REMEMBER");
 for(k=1;k<=TIME;k++){depth=2;deepen(k);}
 for(k=0;k<26;k++){
  for(j=0;j<28;j++)q[j]=j%2?' ':65+k;
  q[28]=0;ask(q);
 }
 {u8 themes[]={2,4,3,6,5,1,1};rng=0;lastPattern=255;for(k=0;k<7;k++){compose(themes[k]);printf("TEXT %s\n",answer);}}
 for(k=1;k<=6;k++)for(j=0;j<100;j++){compose(k);assert(strlen(answer)<130);if(getenv("SAMPLES"))printf("SAMPLE %u %s\n",k,answer);}
 puts("All host checks passed");
}
C
} >"$temp/check.c"
gcc -no-pie -I. -O1 -g -fsanitize=address,undefined "$temp/check.c" -o "$temp/check"
"$temp/check"
