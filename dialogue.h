/* Track the previous subject independently of the active boat comparison. */
static u8 depth,earlier;
static void deepen(u8 t){
 if(depth==2){bank=255;address=24576+128u*t;extract(answer,125);say(answer);return;}
 if(t==FEAR && *name){join("ARE YOU STILL THERE, ",name,"?");return;}
 if(t==HOME && *like){join("TELL ME MORE ABOUT ",like," WHEN THEY'RE SAFE.");return;}
 if(t==LIGHT||t==SOUND||t==FLEET){selected=0;candidates();return;}
 say("THAT'S ALL I HAVE ON THAT. ASK ABOUT THE KEEPER, OR SAY BACK TO CHANGE SUBJECTS.");
}
