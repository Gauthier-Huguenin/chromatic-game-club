#pragma bank 255
#include <gbdk/platform.h>
#include <string.h>
#include "riot_rules.h"

struct scorecard card;
void rules_init(void) BANKED {
    memset(&card,0,sizeof(card));
    card.round=1;
}

void rules_new_round(void) BANKED {
    card.falls[0]=card.falls[1]=0;
    card.damage[0]=card.damage[1]=0;
    ++card.round;
}

static uint8_t compare(uint16_t a,uint16_t b) {
    return a==b?2:(a>b?PLAYER:RIVAL);
}
void rules_bell(void) BANKED {
    uint8_t i=card.round-1;
    // A knockdown outweighs damage. Equal rounds score 10-10.
    uint8_t best=compare(card.falls[RIVAL],card.falls[PLAYER]);
    uint8_t gap=0;
    if(best==2)best=compare(card.damage[PLAYER],card.damage[RIVAL]);
    else gap=card.falls[best^1]-card.falls[best];
    card.score[0][i]=card.score[1][i]=10;
    if(best<2)card.score[best^1][i]=9-gap;
    for(uint8_t p=0;p<2;p++){
        card.points[p]+=card.score[p][i];
        card.damage_all[p]+=card.damage[p];
    }
    if(card.round<ROUND_LIMIT)return;
    best=compare(card.points[0],card.points[1]);
    if(best==2)best=compare(card.total[RIVAL],card.total[PLAYER]);
    if(best==2)best=compare(card.damage_all[PLAYER],card.damage_all[RIVAL]);
    card.outcome=best==2?DRAW:POINTS;
    card.ahead=best;
}

void rules_fall(uint8_t fighter,uint8_t rival,uint8_t gold) BANKED {
    uint8_t n=++card.total[fighter];
    ++card.falls[fighter];
    card.fallen=fighter;
    card.count=card.effort=0;
    card.count_time=0;
    if(card.falls[fighter]>=3) {
        card.outcome=TKO;card.ahead=fighter^1;
        return;
    }
    // Ten real seconds. A button held from the last exchange earns nothing.
    card.target=n==1?12:n==2?18:22;
    card.stand_at=n==1?(4+rival%3):n==2&&!gold?(7+rival%3):11;
}
uint8_t rules_count(uint8_t delta,uint8_t edges) BANKED {
    card.count_time+=delta;
    if(card.count_time>=600u) {
        card.count=10;card.outcome=KO;card.ahead=card.fallen^1;
        return 2;
    }
    while(card.count_time>=((uint16_t)(card.count+1)*60u))++card.count;
    if(card.fallen==PLAYER){
        if((edges&J_A) && card.effort<card.target)++card.effort;
        if((edges&J_B) && card.effort<card.target)++card.effort;
        return card.effort==card.target && card.count>=2;
    }
    return card.count>=card.stand_at;
}

// At the break the portrait fills the upper 80 lines. The remaining area
// uses the free portion of VRAM bank zero for an independent scoreboard.
extern void rr_panel_font(void) BANKED;
static const char opponents[][6]={"BRICK","ROXY","JET","LUNA","KODI","ONYX","SOL","TITAN"};
static void print_at(uint8_t x,uint8_t y,const char *msg,uint8_t color){
    uint8_t *dst=(uint8_t *)0x9800+((uint16_t)y<<5)+x;
    while(*msg){
        uint8_t c=*msg++;
        set_vram_byte(dst,c==' '?64:c<='9'?65+c-'0':75+c-'A');
        VBK_REG=1;
        set_vram_byte(dst++,color);
        VBK_REG=0;
    }
}
static void value(uint8_t x,uint8_t y,uint8_t n,uint8_t color){
    char pair[3];
    pair[0]=n<10?' ':'0'+n/10;
    pair[1]='0'+n%10;
    pair[2]=0;
    print_at(x,y,pair,color);
}
void score_panel(uint8_t bout) BANKED {
    rr_panel_font();
    // The drawn heading includes all three rounds and a total column.
    for(uint8_t i=0;i<20;i++){
        uint8_t *d=(uint8_t *)0x9940+i;
        set_vram_byte(d,101+i);
        VBK_REG=1;set_vram_byte(d,7);VBK_REG=0;
    }
    print_at(1,12,"ACE",5); print_at(1,13,opponents[bout],6);
    for(uint8_t p=0;p<2;p++){
        for(uint8_t i=0;i<card.round;i++)value(8+3*i,12+p,card.score[p][i],5+p);
        value(18,12+p,card.points[p],5+p);
    }
    if(card.outcome==DRAW) print_at(5,15,"BOUT DRAWN",7);
    else if(card.outcome==POINTS){
        if(!card.ahead)print_at(3,15,"ACE ON POINTS",5);
        else {print_at(2,15,opponents[bout],6);print_at(8,15,"ON POINTS",6);}
    }else{
        print_at(1,15,"BOTH RESTORE 32 HP",7);
    }
    if(card.outcome) print_at(5,17,"A CONTINUE",7);
    else {
        print_at(3,17,"A NEXT   B JO",5);
    }
}
