#pragma bank 255
#include <gbdk/platform.h>
#include <string.h>
#include "riot_art.h"
#include "riot_story.h"

extern void rr_story_font(void) BANKED;
enum { BLUE=5, PINK=6, GOLD=7, WHITE=15 };
static const char rivals[][6]={"BRICK","ROXY","JET","LUNA","KODI","ONYX","SOL","TITAN"};
// Three lines per thought, each at most twenty cells on the LCD.
struct cue { const char *first,*second,*third; };
static const struct cue opponent[8][2]={
    {{"BRICK PLANTS HIS","FEET? HOLD DOWN FOR","THE PILE DRIVER."},
     {"PILE DRIVER? GUARD.","SLIP BRICK'S OTHER","PUNCHES TO BUILD UP."}},
    {{"ROXY PUNCHES IN","PAIRS. SLIP LEFT,","THEN RIGHT."},
     {"ROXY'S FIRST BEAT","IS BAIT. LEFT, RIGHT","THEN HIT BACK."}},
    {{"JET STREAM COMES","TWICE. STAY RIGHT","FOR BOTH SHOTS."},
     {"DON'T CHASE JET.","HOLD RIGHT THROUGH","BOTH STREAM HITS."}},
    {{"LUNA HANGS IN THE","AIR. HOLD LEFT TILL","MOON ARC LANDS."},
     {"LUNA MAKES YOU","WAIT. KEEP LEANING","LEFT FOR MOON ARC."}},
    {{"KODI'S ICE BREAKER","STARTS LEFT. SLIP,","THEN HOLD DOWN."},
     {"SLIP LEFT ON KODI'S","FIRST SWING. GUARD","THE SECOND ONE."}},
    {{"ONYX TAKES THREE","STEPS. SLIP RIGHT,","LEFT, THEN RIGHT."},
     {"STAY WITH ONYX!","RIGHT, LEFT, RIGHT.","THEN THROW A JAB."}},
    {{"SOL'S FLARE STARTS","HIGH. GUARD FIRST,","THEN SLIP RIGHT."},
     {"SUN FLARE? DOWN,","THEN RIGHT. MAKE","SOL MISS BOTH."}},
    {{"TITAN'S KING CRUSH","GOES GUARD, LEFT,","RIGHT, GUARD."},
     {"TITAN'S LAST HIT!","DOWN, LEFT, RIGHT,","THEN DOWN AGAIN."}}
};

// Reward reading the signature with the next step in the counter.
static const struct cue punish[8]={
    {"BRICK IS SLOW.","AFTER PILE DRIVER,","FIT IN A THEN B."},
    {"WHEN ROXY MISSES","THAT SECOND BEAT,","JAB THEN CROSS!"},
    {"JET HAS TO LAND.","CATCH HIM AFTER THE","SECOND RIGHT SLIP."},
    {"LUNA HANGS THERE.","AFTER MOON ARC,","LEAD WITH THE JAB."},
    {"KODI HITS HARD.","GUARD THAT LAST HIT","THEN COME OUT FAST."},
    {"ONYX IS QUICK.","AFTER STEP THREE,","JAB RIGHT AWAY."},
    {"WHEN SUN FLARE","MISSES, BEAT SOL","TO THE NEXT PUNCH."},
    {"TITAN COVERS FAST.","JAB AS SOON AS KING","CRUSH ENDS."}
};
enum { RATTLED, CHASE, CLOSE, FINISH, FLOORED, HURT, SPECIAL, SHELL, EARLY,
       MISS, FULL, LINK, CLEAN, LEAD, BEHIND, EVEN, QUIET, TRADE, KNOCKOUT_NEEDED };
static const struct cue plan[]={
    {"TAKE A BREATH, ACE.","TWICE ON THE MAT.","LET THEM LEAD."},
    {"WE'RE BEHIND, ACE.","A KNOCKDOWN COULD","TURN THIS AROUND."},
    {"ALL EVEN. ONE GOOD","COUNTER CAN WIN IT.","A JAB, THEN B!"},
    {"YOU DROPPED 'EM!","BANK THAT RUSH FOR","THE NEXT KNOCKDOWN."},
    {"YOU GOT BACK UP.","NOW KEEP YOUR HEAD","MOVING. FOLLOW ME."},
    {"EYES ON ME, ACE.","YOU'RE HURT. SLIP","BEFORE YOU SWING."},
    {"THAT BIG MOVE GOT","THROUGH. WATCH THE","WHOLE SEQUENCE."},
    {"THE GUARD STILL LETS","A LITTLE THROUGH.","SLIP ON THE ARROWS."},
    {"YOU'RE HITTING","GLOVES. WAIT FOR","OPEN TO HIT BACK."},
    {"NICE FOOTWORK!","NOW JAB WITH A WHEN","YOU SEE OPEN."},
    {"RUSH IS FULL, ACE!","UP AND A CAN STOP","A WINDUP COLD."},
    {"GOOD COUNTERS. NOW","TAP A THEN B FOR","A HARDER CROSS."},
    {"THAT ONE-TWO!","THEY FELT IT. SAVE","IT FOR THE OPENING."},
    {"WE'RE AHEAD. KEEP","THAT LEAD. ONE JAB","AND MOVE, ACE."},
    {"WE LOST THAT ONE.","KEEP COOL. SCORE","OFF THE NEXT MISS."},
    {"NECK AND NECK.","A CLEAN SLIP BUILDS","YOUR RUSH METER."},
    {"NO CLEAN HITS YET.","LET THEM MISS, THEN","SNEAK IN A JAB."},
    {"GOOD ROUND, ACE.","HANDS UP. MAKE THEM","COME TO YOU."},
    {"WE NEED A BIG LAST","ROUND. GO AFTER A","KNOCKDOWN!"}
};
static uint8_t read_round(void) {
    uint8_t a=card.points[PLAYER],b=card.points[RIVAL];
    if(card.falls[PLAYER]>=2)return RATTLED;
    if(card.round==2 && b>=a+2)return KNOCKOUT_NEEDED;
    if(card.round==2 && b>a)return CHASE;
    if(card.falls[RIVAL] && card.total[RIVAL]==1 && match.rush<4)return FINISH;
    if(card.falls[PLAYER])return FLOORED;
    if(match.hp<=40)return HURT;
    if(card.round==2 && a==b)return CLOSE;
    if(notes.signature_hits>=2 && notes.chips<3)return SPECIAL;
    if(notes.chips>=3)return SHELL;
    if(notes.shots_blocked>=3 && notes.shots_blocked>notes.counters)return EARLY;
    if(!notes.counters && notes.slips>=3 && !card.damage[PLAYER])return MISS;
    if(card.round==2 && a>b && match.hp>64)return LEAD;
    if(match.rush==4)return FULL;
    if(notes.counters>=2 && !notes.combos)return LINK;
    if(notes.combos && a>=b)return CLEAN;
    if(!card.damage[PLAYER] && !card.damage[RIVAL])return QUIET;
    if(a>b)return card.round==2?LEAD:TRADE;
    if(a<b)return BEHIND;
    return EVEN;
}
static uint8_t glyph(char c){
    if(c==' ')return 64;
    if(c>='A' && c<='Z')return 75+c-'A';
    if(c>='0' && c<='9')return 65+c-'0';
    const char *s=".!?',-+";
    for(uint8_t i=0;i<7;i++)if(s[i]==c)return 121+i;
    return 64;
}
static void put(uint8_t x,uint8_t y,const char *s,uint8_t ramp){
    uint8_t *d=(uint8_t *)(0x9800u+((uint16_t)y<<5)+x);
    for(;x<20 && *s;++x){
        set_vram_byte(d,glyph(*s++));
        VBK_REG=1;set_vram_byte(d++,ramp);VBK_REG=0;
    }
}
static void center(uint8_t row,const char *s,uint8_t ramp){
    uint8_t n=strlen(s);
    put(n<20?(20-n)>>1:0,row,s,ramp);
}
static void number(uint8_t x,uint8_t y,uint8_t n,uint8_t c){
    char v[4];
    v[0]=n>=100?'1':' ';
    v[1]=n>=10?'0'+(n/10)%10:' ';
    v[2]='0'+n%10;v[3]=0;
    put(x,y,v+(n<100),c);
}
static void say(uint8_t y,const struct cue *t,uint8_t color) {
    center(y,t->first,color);
    center(y+1,t->second,color);
    center(y+2,t->third,color);
}
void jo_talk(void) BANKED {
    uint8_t pick=read_round();
    uint8_t worry=card.falls[PLAYER] || match.hp<=40 || card.points[0]<card.points[1];
    uint8_t smile=card.falls[RIVAL] || card.points[0]>card.points[1];
    uint8_t answer=card.round==2;
    show_coach(worry?1:smile?2:0);
    rr_story_font();
    put(0,9,"ACE",BLUE);
    number(4,9,card.points[0],BLUE);
    put(8,9,answer?"R2":"R1",GOLD);
    put(12,9,rivals[match.bout],PINK);
    number(18,9,card.points[1],PINK);
    say(10,plan+pick,WHITE);
    if(!notes.signature_hits && notes.slips>=4 && notes.counters)
        say(14,punish+match.bout,BLUE);
    else say(14,&opponent[match.bout][answer],BLUE);
    center(17,"A NEXT    B SCORES",GOLD);
}

// VRAM below the bout portrait also holds the post-fight prompts.
static void reset_panel(uint8_t first){
    rr_story_font();
    for(uint8_t y=first;y<18;y++)put(0,y,"                    ",WHITE);
}
void save_panel(uint8_t confirm) BANKED {
    reset_panel(12);
    if(confirm){
        center(12,"NEW STORY?",PINK);
        center(14,"ERASE THIS RUN?",WHITE);
        center(16,"A ERASE   B KEEP",GOLD);
    }else{
        if(saved_wins==8){
            center(12,"HARBOR CHAMPION",GOLD);
            center(13,match.skip_story?"CIRCUIT COMPLETE":"HOMECOMING",WHITE);
        }else{
            put(1,12,rivals[match.bout],PINK);
            put(9,12,"NEXT BOUT",GOLD);
            center(13,"ROUND 1",WHITE);
        }
        center(15,"A CONTINUE  B BACK",WHITE);
        center(17,"SELECT  NEW STORY",GOLD);
    }
}
void story_verdict(void) BANKED {
    // The result posters use the arena palette, unlike the corner portraits.
    enum { CYAN_INK=9, RED_INK=2, YELLOW_INK=3, WHITE_INK=14 };
    reset_panel(13);
    if(save_error)center(14,"CARTRIDGE ERROR",RED_INK);
    else if(match.winner)center(14,"STORY SAVED",CYAN_INK);
    else center(14,"RUN OVER",RED_INK);
    if(!match.winner)put(1,16,"A NEW RUN",WHITE_INK);
    else put(1,16,match.bout==7?"A FINISH":"A NEXT",WHITE_INK);
    put(12,16,"B TITLE",YELLOW_INK);
}
