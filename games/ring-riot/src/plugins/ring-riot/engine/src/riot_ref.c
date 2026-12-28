#pragma bank 255
#include <gbdk/platform.h>
#include "riot_rules.h"
#include "riot_video.h"
#include "riot_art.h"
#include "riot_audio.h"
#include "riot_ref.h"
#include "riot_story.h"

enum { READY, BOX, RAISE, CHOP, POINT, STOP, OUT, BELL };
enum { BLUE=5, RED, AMBER };
static uint8_t arena,mat,official_page,last_pose,shown_count,shown_work,cameo;
struct ref_clock official;

// Draw both map pages so the count and prompts survive a pose swap.
static void tile(uint8_t x,uint8_t y,uint8_t id,uint8_t color) {
    uint8_t *d=(uint8_t *)0x9800+((uint16_t)y<<5)+x;
    set_vram_byte(d,id);set_vram_byte(d+1024,id);
    VBK_REG=1;
    set_vram_byte(d,color);set_vram_byte(d+1024,color);
    VBK_REG=0;
}
static void line(uint8_t y,const char *msg,uint8_t color){
    uint8_t n=0;
    while(msg[n])++n;
    uint8_t offset=(20-n)>>1;
    for(uint8_t i=0;i<20;i++){
        uint8_t c=(i<offset||i>=offset+n)?' ':msg[i-offset];
        tile(i,y,rt[c==' '?16:c<='9'?17+c-'0':27+c-'A'],color);
    }
}
static void digits(uint8_t index,uint8_t white){
    rr_number(index);
    for(uint8_t i=0;i<12;i++) {
        uint8_t y=5+(i>>2),color=8|(white?BLUE:index>=8?RED:AMBER);
        tile(i&3,y,116+i,color);
        tile(16+(i&3),y,116+i,color);
    }
}
static void show_pose(uint8_t pose) {
    if(pose==last_pose)return;
    last_pose=pose;
    official_page^=1;
    load_official(arena,pose+mat,official_page);
}
static void ace_on_mat(uint8_t index) {
    if(cameo==index)return;
    cameo=index;
    load_hero(41+index,index&1,2);
    DISABLE_OAM_DMA;
    for(uint8_t i=0;i<40;i++)if(shadow_OAM[i].y)shadow_OAM[i].y-=25;
    ENABLE_OAM_DMA;
    if(!rr_loading)SHOW_SPRITES;
}
static void meter(void){
    if(shown_work==card.effort)return;
    shown_work=card.effort;
    uint8_t fill=((uint16_t)card.effort*128u)/card.target;
    for(uint8_t j=0;j<16;j++){
        tile(2+j,17,rt[RT_HP+(fill>=8?8:fill)],fill>=8?BLUE:AMBER);
        fill=fill>8?fill-8:0;
    }
    if(card.effort && card.effort<card.target)rr_sfx(FX_TAP);
}
static void draw_count(void) {
    uint8_t v=card.count;
    if(shown_count!=v){
        shown_count=v;
        digits(v,0);
        if(v)rr_sfx(v>=8?FX_LAST:FX_COUNT);
    }
    if(!card.fallen)meter();
    uint8_t pose=official.beat<11?POINT:official.beat<31?CHOP:RAISE;
    show_pose(pose);
    if(!card.fallen){
        uint8_t level=((uint16_t)card.effort*4u)/card.target;
        // Come up on one glove, then bring the shoulders up as Ace recovers.
        static const uint8_t struggle[]={6,4,3,2,1};
        ace_on_mat(struggle[level]);
    }
}
static void stop_call(void){
    line(0,card.outcome==TKO?"TKO":"KNOCKOUT",RED);
    line(15,card.outcome==TKO?"THREE KNOCKDOWNS":"TEN AND OUT",AMBER);
    line(16,card.fallen?"ACE WINS":"ACE IS OUT",card.fallen?BLUE:RED);
    line(17,"",RED);
    if(card.outcome==KO)digits(10,0);
    if(!card.fallen)ace_on_mat(6);
    show_pose(official.time<18?STOP:OUT);
}
void ref_enter(uint8_t event,uint8_t stage,uint8_t resume) BANKED {
    arena=stage;
    if(!resume){
        official.event=event;official.time=0;
        official.beat=30;
    }
    mat=card.fallen && (official.event==TEN_COUNT||official.event==WAKE_UP||official.event==WAVE_OFF)?8:0;
    official_page=1;
    shown_work=shown_count=last_pose=cameo=255;
    rr_music(SONG_SILENT);
    // Clear both lower score panels before presenting the referee.
    for(uint8_t y=15;y<=17;y++)line(y,"",AMBER);
    if(official.event==ROUND_OPEN){
        line(0,card.round==1?"ROUND 1 OF 3":card.round==2?"ROUND 2 OF 3":"FINAL ROUND",AMBER);
        line(16,"READY",BLUE);
        show_pose(READY);
        rr_sfx(FX_BELL);
    }else if(official.event==ROUND_CLOSE){
        line(0,"AT THE BELL",AMBER);
        line(16,card.round==3?"TO THE JUDGES":"BACK TO YOUR CORNER",BLUE);
        rr_sfx(FX_BELL);
        show_pose(BELL);
    }else if(official.event==TEN_COUNT){
        line(0,card.fallen?"RIVAL DOWN":"ACE DOWN",RED);
        line(15,card.fallen?"NEUTRAL CORNER":"MASH A AND B",AMBER);
        if(card.fallen)line(17,"WAIT FOR THE REF",BLUE);
        line(16,card.fallen?"":"GET UP",BLUE);
        draw_count();
    }else if(official.event==WAVE_OFF){
        stop_call();rr_sfx(FX_STOP);
    }else {
        show_pose(BOX);
        line(0,card.fallen?"RIVAL BEATS COUNT":"ACE BEATS THE COUNT",BLUE);
        line(16,"FIGHT ON",AMBER);digits(card.count,1);
        if(!card.fallen)ace_on_mat(1);
    }
}
uint8_t ref_step(uint8_t delta,uint8_t pressed) BANKED {
    if(official_page)LCDC_REG|=LCDCF_BG9C00;
    else LCDC_REG&=~LCDCF_BG9C00;
    official.time+=delta;
    switch(official.event){
    case ROUND_OPEN:
        if(official.time>=31 && last_pose!=BOX){
            show_pose(BOX);line(16,"BOX",AMBER);rr_sfx(FX_WARN);
        }
        if(official.time>=54 || (pressed&(J_A|J_B)))return REF_BOX;
        break;
    case TEN_COUNT:{
        uint8_t result=rules_count(delta,pressed);
        if(shown_count!=card.count)official.beat=0;
        else official.beat+=delta;
        if(result==2){
            official.time=0;official.event=WAVE_OFF;
            stop_call();rr_sfx(FX_STOP);
        }else if(result==1){
            official.time=0;official.event=WAKE_UP;
            if(!card.fallen){meter();ace_on_mat(1);}
            digits(card.count,1);
            line(0,card.fallen?"RIVAL BEATS COUNT":"ACE BEATS THE COUNT",BLUE);
            line(15,"",AMBER);line(16,"FIGHT ON",AMBER);line(17,"",AMBER);
            rr_sfx(FX_RISE);
            show_pose(BOX);
        }else draw_count();
        break;
    }
    case WAKE_UP: if(official.time>=38)return REF_RISE;break;
    case WAVE_OFF:
        if(official.time>=18)show_pose(OUT);
        if(official.time>=77)return REF_STOP;
        break;
    case ROUND_CLOSE:if(official.time>=55)return REF_SCORE;break;
    }
    return REF_WAIT;
}
