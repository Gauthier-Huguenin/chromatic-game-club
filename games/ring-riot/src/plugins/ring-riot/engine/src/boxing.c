// Ring Riot. The GBVM launch scene calls this full-screen GBC mode once.
#pragma bank 255
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include "vm.h"
#include "interrupts.h"
#include "riot_video.h"
#include "riot_art.h"
#include "riot_audio.h"
#include "riot_rules.h"
#include "riot_ref.h"
#include "riot_story.h"
#include <string.h>

enum { IDLE, BOB, WIND_L, WIND_R, STRIKE_L, STRIKE_R, STAGGER, DOWNED, COVER,
       TELL, LOAD, LAUNCH, SMASH, FOLLOW, TAUNT, CHARGE, FOCUS, BURST, LIFT, DROP,
       SWAY_L, SWAY_R, BLINK, WIND_MID_L, WIND_MID_R, EXTEND_L, EXTEND_R,
       RETURN_L, RETURN_R, RECOIL, RECOVERED, HALF_COVER,
       ENTER0=32, FALL0=42, WIN0=51 };
enum { BASE, BOUNCE, JAB, CROSS, POWER, BLOCK, SLIP_L, SLIP_R, REEL, FALL,
       RUSH0, RUSH1, RUSH2, RUSH3, RUSH4, RUSH5, RUSH6, RUSH7, RUSH8, JAB_MID, CROSS_MID,
       ACE_LEFT, ACE_RIGHT, ACE_BREATHE, HALF_L, HALF_R, HALF_GUARD,
       JAB_START, CROSS_START, JAB_BACK, CROSS_BACK, ACE_RECOIL, ACE_RECOVER,
       ACE_ENTER=33, ACE_FALL=41, ACE_WIN=49 };
enum { MAX_HP=128, TIRED=96, BATTERED=48 };
static const uint8_t foe_loop[]={IDLE,SWAY_L,BOB,SWAY_R,IDLE,SWAY_R,BOB,SWAY_L};
static const uint8_t ace_loop[]={BASE,ACE_RIGHT,BOUNCE,ACE_LEFT,BASE,ACE_BREATHE,BOUNCE,ACE_LEFT};
static const uint8_t entry_holds[]={6,5,4,4,6,5,6,8,6,7,6,5,5,6,6};
static const uint8_t finish_holds[]={7,4,3,4,5,4,4,5,6,14,4,4,5,5,5,6,6,7,36};
enum { NEUTRAL, WINDUP, SWING, RECOVER };
enum { TITLE, GUIDE, INTRO, FIGHT, PAUSED, LOST, WON, CHAMP, SHOWCASE, PLOT, BREAK, OFFICIAL, RULES, CONTINUE_STORY, REPLACE, SCORES };
enum { COOL=5, HOT=6, GOLD=7 };
enum { RIGHT_SLIP, LEFT_SLIP, BRACE, DONE };
static const char names[][6]={"BRICK","ROXY","JET","LUNA","KODI","ONYX","SOL","TITAN"};
static const char signatures[][12]={
    "PILE DRIVER","HEART BEAT ","JET STREAM "," MOON ARC  ",
    "ICE BREAKER"," BOLT STEP "," SUN FLARE ","KING CRUSH "
};
// Basic windup lengths with the high bit selecting the side. Zero starts a signature.
static const uint8_t attacks[8][8]={
    {48,0,174,42,40,172,0,173},
    {165,0,33,162,0,155,32,30},
    {38,0,161,37,158,32,0,160},
    {168,0,34,174,0,29,39,160},
    {43,0,169,36,167,0,41,177},
    {32,0,159,166,28,155,0,33},
    {164,0,32,152,163,0,32,159},
    {159,0,32,154,0,29,155,25}
};
// Chained strikes never open a counter window before the last glove has passed.
static const uint8_t defences[][5]={
    {BRACE,DONE},
    {LEFT_SLIP,RIGHT_SLIP,DONE},
    {RIGHT_SLIP,RIGHT_SLIP,DONE},
    {LEFT_SLIP,DONE},
    {LEFT_SLIP,BRACE,DONE},
    {RIGHT_SLIP,LEFT_SLIP,RIGHT_SLIP,DONE},
    {BRACE,RIGHT_SLIP,DONE},
    {BRACE,LEFT_SLIP,RIGHT_SLIP,BRACE,DONE}
};
static const uint8_t signature_time[][4]={
    {64},{48,32},{35,23},{73},{52,32},{40,24,23},{51,25},{42,27,24,32}
};
static const uint8_t wait_time[]={52,43,38,35,42,32,30,28};
static const uint8_t power_hit[]={9,9,10,12,14,12,14,16};
static const uint8_t signature_hit[]={16,7,9,18,12,7,13,9};
static const uint8_t openings[]={49,45,42,42,40,39,38,36};
static const uint8_t armour[]={0,1,1,2,2,2,3,3};
// The entire nine-cel uppercut owns the clock. Damage lands on the gold contact frame.
static const uint8_t rush_time[]={5,5,6,3,3,8,5,4,4};
static const uint8_t rush_rival[]={IDLE,CHARGE,FOCUS,FOCUS,FOCUS,BURST,LIFT,DROP,STAGGER};
struct match_state match;
struct coach_notes notes;
static uint8_t state, tick, pressed, keys, exhibit, reel, ref_pause;
static volatile uint8_t sampled, rising, clock_tick;
static uint8_t last_tick, elapsed, step_back, foe_wear, hero_wear;
static uint8_t previous_foe, previous_hero, page, sprite_page;
static uint8_t last_hp, last_rival, last_rush, last_time, last_left, last_right, last_banner;
// Stage pages and hero pages are independent. Only expose complete cels at VBlank.
static uint8_t wear(uint8_t health){
    return health<=BATTERED?2:health<=TIRED;
}
static void foe_frame(uint8_t p) {
    uint8_t grade=(state==FIGHT && card.total[RIVAL])?2:wear(match.rival_hp);
    if(p==previous_foe && grade==foe_wear)return;
    previous_foe=p;foe_wear=grade;
    page^=1;
    load_foe(match.bout,p,page,grade);
}
static void hero_frame(uint8_t p) {
    static const uint8_t retreat[]={0,1,3,8,15,21,27,31,32,32,24,15,8,3};
    uint8_t offset=(match.endwait && match.winner && !match.timeout_result && match.cel<14)?retreat[match.cel]:0;
    uint8_t grade=card.total[PLAYER]?2:wear(match.hp);
    if(p!=previous_hero || grade!=hero_wear){
        previous_hero=p;hero_wear=grade;step_back=0;
        sprite_page^=1;
        load_hero(p,sprite_page,grade);
    }
    // Ace takes a step back so a falling opponent stays in view.
    if(offset!=step_back) {
        DISABLE_OAM_DMA;
        for(uint8_t i=0;i<40;i++)if(shadow_OAM[i].y)
            shadow_OAM[i].y+=offset-step_back;
        step_back=offset;
        ENABLE_OAM_DMA;
    }
}
static void flip(void) {
    if(page) LCDC_REG|=LCDCF_BG9C00;
    else LCDC_REG&=~LCDCF_BG9C00;
}
static void cell(uint8_t x,uint8_t y,uint8_t index,uint8_t attr){
    uint8_t *a=(uint8_t *)(0x9800u+((uint16_t)y<<5)+x);
    set_vram_byte(a,rt[index]);
    set_vram_byte(a+1024,rt[index]);
    VBK_REG=1;
    set_vram_byte(a,attr);
    set_vram_byte(a+1024,attr);
    VBK_REG=0;
}
static void label(uint8_t x,uint8_t y,const char *s,uint8_t c){
    while(*s) {
        cell(x++,y,*s==' '?RT_FONT:RT_FONT+11+*s-'A',c);
        ++s;
    }
}
static void bar(uint8_t x,uint8_t y,uint8_t amount,uint8_t count,uint8_t c,uint8_t reverse){
    for(uint8_t i=0;i<count;++i) {
        cell(reverse?x-i:x+i,y,RT_HP+(amount<8?amount:8),reverse?(c|32):c);
        amount=amount>8?amount-8:0;
    }
}
static void signal_panel(uint8_t right,uint8_t cue) {
    uint8_t x=right?16:0;
    uint8_t c=(cue==RT_BLOCK)?HOT:cue==RT_OPEN?COOL:GOLD;
    if(!cue){load_stage(match.bout,right+1);return;}
    for(uint8_t i=0;i<12;++i)cell(x+(i&3),5+(i>>2),cue+i,c);
}
static void centered(uint8_t y,const char *str,uint8_t color){
    uint8_t n=0;
    while(str[n])++n;
    label(0,y,"                    ",color);
    label((20-n)>>1,y,str,color);
}
static void hud(void){
    uint8_t l=0,r=0;
    uint8_t banner=match.entrance?(match.cel<10?3:4):match.endwait?(match.cel<10?(match.timeout_result?8:5):(match.winner?6:7)):
        match.rush_wait?2:(match.special && match.phase!=RECOVER)?1:0;
    if(match.standup)banner=9;
    if(banner!=last_banner){
        if(banner==0) {
            label(0,0,"ACE                 ",COOL);
            label(8,0,"TIME",GOLD);
            label(15,0,names[match.bout],HOT);
            for(uint8_t j=0;j<card.falls[PLAYER];j++)cell(4+j,0,(uint8_t)(RT_FLAIR+2u),COOL);
            for(uint8_t j=0;j<card.falls[RIVAL];j++)cell(13-j,0,(uint8_t)(RT_FLAIR+2u),HOT);
        } else if(banner==1)centered(0,signatures[match.bout],GOLD);
        else if(banner==2)centered(0,"GOLD RUSH",GOLD);
        else if(banner==3) {
            centered(0,names[match.bout],HOT);
            for(uint8_t i=0;i<3;i++) {
                cell(2+i,0,(uint8_t)(RT_FLAIR+2u),GOLD);
                cell(15+i,0,(uint8_t)(RT_FLAIR+2u),GOLD);
            }
        } else if(banner==4)centered(0,"ACE IS READY",COOL);
        else if(banner==5)centered(0,"KNOCKDOWN",GOLD);
        else if(banner==6)centered(0,"ACE WINS",COOL);
        else if(banner==7) {
            label(0,0,"                    ",GOLD);
            label(4,0,names[match.bout],HOT);label(11,0,"WINS",GOLD);
        } else if(banner==9)centered(0,"BACK UP",COOL);
        else centered(0,"TIME IS UP",GOLD);
        last_banner=banner;
    }
    // One pixel = 2 HP. Round up so the last hit point always shows.
    if(last_hp!=match.hp) {bar(0,1,(match.hp+1)>>1,8,COOL,0);last_hp=match.hp;}
    if(last_rival!=match.rival_hp) {bar(19,1,(match.rival_hp+1)>>1,8,HOT,1);last_rival=match.rival_hp;}
    if(last_rush!=match.rush) {
        if(match.rush==4) label(0,17,"FULL",GOLD);
        else bar(0,17,match.rush<<3,4,COOL,0);
        last_rush=match.rush;
    }
    if(last_time!=match.seconds) {
        cell(9,1,RT_FONT+1+(match.seconds/10),match.seconds<=10?HOT:GOLD);
        cell(10,1,RT_FONT+1+(match.seconds%10),match.seconds<=10?HOT:GOLD);
        last_time=match.seconds;
    }
    if(!match.endwait && !match.entrance && !match.standup) {
        if(match.rush_wait)l=r=match.rush_frame<5?RT_RUSH:RT_POW;
        else if(match.phase==WINDUP && match.defence==BRACE) l=r=RT_BLOCK;
        else if(match.phase==WINDUP) {if(match.defence==LEFT_SLIP) l=RT_LEFT; else r=RT_RIGHT;}
        else if(match.open) l=r=RT_OPEN;
        else if(match.guard) l=r=RT_BLOCK;
        else if(match.reaction && match.pose==STAGGER) l=r=RT_POW;
    }
    if(l!=last_left){signal_panel(0,l);last_left=l;}
    if(r!=last_right){signal_panel(1,r);last_right=r;}
}
static void blank(void){
    // Leave the LCD scanning during tile replacement. A dark palette
    // hides partial uploads without flashing the full screen white.
    rr_loading=1;
    HIDE_SPRITES;
    for(uint8_t i=0;i<32;i++)rr_screen_pal[i]=RGB(2,1,5);
    set_bkg_palette(0,8,rr_screen_pal);
    LCDC_REG=LCDCF_ON | LCDCF_BG8800 | LCDCF_BG9800 | LCDCF_OBJ16 | LCDCF_BGON;
    SCX_REG=SCY_REG=VBK_REG=0;
    for(uint8_t i=0;i<40;i++)shadow_OAM[i].y=0;
}
static void present(uint8_t sprites){
    vsync();
    rr_loading=0;
    set_bkg_palette(0,8,rr_screen_pal);
    if(sprites)SHOW_SPRITES;
    CRITICAL { rising=0;last_tick=clock_tick; }
}
static void menu(uint8_t screen) {
    blank();
    uint8_t from=state;
    state=screen;
    tick=0;
    switch(screen) {
    case TITLE:
        if(saved_wins)rr_continue();else rr_title();
        rr_music(SONG_TITLE);break;
    case CONTINUE_STORY:case REPLACE:
        if(saved_wins==8)rr_homepass();else load_card(match.bout,0);
        save_panel(screen==REPLACE);break;
    case GUIDE: rr_help(); break;
    case RULES: rr_rules();break;
    case PLOT: show_plot(match.chapter);rr_story(match.chapter);break;
    case BREAK:case SCORES:
        if(screen==SCORES || card.outcome){
            show_corner(card.total[PLAYER]?2:wear(match.hp));score_panel(match.bout);
        }else jo_talk();
        if(from!=SCORES && from!=BREAK)rr_music(SONG_CORNER);
        break;
    case INTRO: load_card(match.bout,exhibit); break;
    case PAUSED:
        if(exhibit)rr_pause();else rr_pause_story();
        rr_music(SONG_SILENT);break;
    case LOST: case WON:
        result_screen(card.outcome,match.winner);
        if(!exhibit && card.outcome!=DRAW)story_verdict();
        rr_music(match.winner?SONG_WIN:SONG_LOSE);break;
    default: rr_end2(); rr_music(SONG_WIN); break;
    }
    present(0);
}
static uint8_t foe_pose(void){
    if(match.standup && card.fallen) {
        static const uint8_t rise[]={FALL0+8,FALL0+6,FALL0+4,FALL0+2,RECOIL,RECOVERED,HALF_COVER,IDLE};
        return rise[match.cel];
    }
    if(match.entrance)return match.cel<10?ENTER0+match.cel:foe_loop[(match.rhythm>>3)&7];
    if(match.endwait) {
        if(!match.winner) {
            if(match.cel>=10)return WIN0+match.cel-10;
            if(!match.cel&&!match.timeout_result)return match.special&&!match.beat?SMASH:STRIKE_L+match.side;
            return match.cel==1?TAUNT:foe_loop[(match.rhythm>>3)&7];
        }
        if(match.timeout_result)return RECOVERED;
        if(!match.cel)return STAGGER;
        return FALL0+(match.cel>9?8:match.cel-1);
    }
    if(match.rush_wait)return rush_rival[match.rush_frame];
    if(match.special && !match.beat) {
        if(match.phase==WINDUP) {
            if(match.remain<=6)return LAUNCH;
            if(match.remain<=match.load_time)return LOAD;
            return TELL;
        }
        if(match.phase==SWING)return match.remain>7?SMASH:FOLLOW;
    }
    if(match.phase==SWING) {
        if(match.defence==BRACE)return COVER;
        return (match.remain>5?STRIKE_L:RETURN_L)+match.side;
    }
    if(match.phase==WINDUP) {
        if(match.defence==BRACE)return match.remain>match.load_time?HALF_COVER:COVER;
        if(match.remain<=5)return EXTEND_L+match.side;
        return (match.remain>match.load_time?WIND_MID_L:WIND_L)+match.side;
    }
    if(match.reaction) {
        if(match.pose==COVER)return match.reaction<4?HALF_COVER:COVER;
        if(match.reaction<=3)return RECOVERED;
        return match.reaction<=7?RECOIL:STAGGER;
    }
    if(match.taunt)return TAUNT;
    if((match.rhythm&127)<5)return BLINK;
    return foe_loop[(match.rhythm>>3)&7];
}
static uint8_t hero_pose(void){
    if(match.standup && !card.fallen) {
        static const uint8_t rise[]={ACE_FALL+7,ACE_FALL+5,ACE_FALL+4,ACE_FALL+3,ACE_RECOVER,HALF_GUARD,BLOCK,BASE};
        return rise[match.cel];
    }
    if(match.entrance)return ACE_ENTER+(match.cel<7?0:match.cel-7);
    if(match.endwait) {
        if(match.winner) {
            if(match.cel>=10)return ACE_WIN+(match.cel>17?7:match.cel-10);
            if(!match.cel&&!match.timeout_result && match.active)return match.move;
            if(match.cel==1 && match.active)return match.move==JAB?JAB_BACK:CROSS_BACK;
            return ace_loop[((match.rhythm+3)>>3)&7];
        }
        if(match.timeout_result)return ACE_BREATHE;
        if(!match.cel)return REEL;
        return ACE_FALL+(match.cel>8?7:match.cel-1);
    }
    if(match.rush_wait)return RUSH0+match.rush_frame;
    if(match.active){
        if(match.move==JAB)return match.active>10?JAB_START:match.active>8?JAB_MID:match.active>4?JAB:JAB_BACK;
        if(match.move==CROSS)return match.active>14?CROSS_START:match.active>11?CROSS_MID:match.active>5?CROSS:CROSS_BACK;
        return match.active>10?REEL:match.active>5?ACE_RECOIL:ACE_RECOVER;
    }
    if(match.lean) {
        if(match.lean_ticks<3 || !(keys&(J_DOWN|J_LEFT|J_RIGHT)))
            return match.lean==BLOCK?HALF_GUARD:match.lean==SLIP_L?HALF_L:HALF_R;
        return match.lean;
    }
    return ace_loop[((match.rhythm+3)>>3)&7];
}
// Guard and dodge protection begin with the first frame of the transition.
static void track_lean(void) {
    uint8_t target=(keys&J_DOWN)?BLOCK:(keys&J_LEFT)?SLIP_L:(keys&J_RIGHT)?SLIP_R:0;
    if(match.active){match.lean=match.lean_ticks=0;return;}
    if(!target){if(match.lean_ticks)--match.lean_ticks;else match.lean=0;return;}
    if(match.lean!=target){match.lean=target;match.lean_ticks=0;}
    else if(match.lean_ticks<3)++match.lean_ticks;
}
static void ref_start(uint8_t event,uint8_t resume){
    state=OFFICIAL;
    blank();
    load_stage(match.bout,0);
    ref_enter(event,match.bout,resume);
    present(!card.fallen && (event==TEN_COUNT || event==WAVE_OFF || (resume && match.endwait)));
}
static void clear_exchange(void) {
    match.phase=NEUTRAL;match.remain=49;match.taunt=0;
    match.move=match.active=match.cooldown=match.reaction=match.pose=match.caught=match.guard=match.neutral_hit=match.freeze=0;
    match.open=match.endwait=tick=match.side=match.winner=0;
    match.chain=match.special=match.beat=match.punch_keys=match.buffered=match.timeout_result=match.rush_frame=match.rush_wait=0;
    match.entrance=match.standup=match.cel=match.lean=match.lean_ticks=match.pending=0;
}
static void enter_ring(uint8_t reset){
    blank();
    if(reset) {
        rules_init();
        memset(&notes,0,sizeof(notes));
        clear_exchange();
        match.hp=match.rival_hp=MAX_HP;
        match.entrance=1;match.hold=entry_holds[0];
        match.rush=exhibit?4:0;
        match.seconds=ROUND_TIME;match.subsecond=0;
        match.pattern=exhibit?1:0;
        ref_pause=match.show_rush=0;
    }
    state=FIGHT;
    previous_hero=previous_foe=last_hp=last_rival=last_rush=last_time=last_banner=255;
    page=sprite_page=1;
    last_left=last_right=0;
    load_stage(match.bout,0);
    foe_frame(foe_pose());
    hero_frame(hero_pose());
    cell(17,17,RT_FONT+1,GOLD);
    cell(18,17,RT_FONT+1+card.round,GOLD);
    hud();
    flip();
    present(1);
    if(!match.endwait)rr_bout_music(match.bout);
    if(match.entrance)rr_sfx(FX_ENTRY);
    CRITICAL { rising=0;last_tick=clock_tick; }
}
static void finish(uint8_t won){
    match.winner=won;
    rules_fall(won?RIVAL:PLAYER,match.bout,won && match.gold_finish);
    if(!exhibit && card.outcome==TKO)remember_result();
    match.endwait=1;match.freeze=0;match.cel=0;match.hold=finish_holds[0];
    match.buffered=match.pending=0;
    rr_music(SONG_SILENT);rr_sfx(FX_KO);
}
static void hurt_ace(uint8_t n){
    if(n>match.hp)n=match.hp;
    card.damage[RIVAL]+=n;
    match.hp-=n;
}
static void hurt_rival(uint8_t n,uint8_t gold){
    match.gold_finish=gold;
    if(n>match.rival_hp)n=match.rival_hp;
    card.damage[PLAYER]+=n;
    match.rival_hp-=n;
}
static void decide(void) {
    match.winner=card.ahead==PLAYER;
    if(card.outcome==DRAW){menu(LOST);return;}
    match.timeout_result=card.outcome==POINTS;
    match.endwait=2;match.cel=10;match.hold=finish_holds[match.cel];
    enter_ring(0);
    rr_sfx(FX_SALUTE);
}
static void referee(uint8_t result){
    if(result==REF_WAIT)return;
    if(result==REF_SCORE){
        menu(BREAK);
    } else if(result==REF_STOP){
        decide();
    } else {
        clear_exchange();
        if(result==REF_RISE){
            uint8_t p=card.fallen;
            uint8_t refill=card.total[p]==1?64:40;
            if(p==PLAYER)match.hp=refill;
            else match.rival_hp=refill;
            match.standup=1;match.hold=4;
        }
        enter_ring(0);
        if(match.show_rush && match.rush==4){match.buffered=15;match.punch_keys=J_UP|J_A;}
        match.show_rush=0;
    }
}
static void next_round(void) {
    rules_new_round();
    memset(&notes,0,sizeof(notes));
    clear_exchange();
    match.seconds=ROUND_TIME;match.subsecond=0;
    match.hp=match.hp>MAX_HP-32?MAX_HP:match.hp+32;
    match.rival_hp=match.rival_hp>MAX_HP-32?MAX_HP:match.rival_hp+32;
    ref_start(ROUND_OPEN,0);
}
static void connect(void){
    uint8_t p=(match.active||!(keys&(J_LEFT|J_RIGHT|J_DOWN)))?BASE:match.lean;
    match.caught=0;match.guard=0;match.open=0;
    if(match.defence==BRACE?(p==BLOCK):(p==(match.defence==LEFT_SLIP?SLIP_L:SLIP_R))){
        if(match.rush<4)++match.rush;
        ++notes.slips;
        match.caught=1;
        rr_sfx(match.defence==BRACE?FX_BLOCK:FX_DODGE);
    } else if(p==BLOCK) {
        match.guard=1;
        uint8_t chip=match.special?4:2;
        ++notes.chips;
        if(match.special)++notes.signature_hits;
        hurt_ace(chip);
        rr_sfx(FX_BLOCK);
    } else {
        uint8_t damage=match.special?signature_hit[match.bout]:power_hit[match.bout];
        if(match.special)++notes.signature_hits;
        hurt_ace(damage);
        match.active=16;match.pending=0;match.move=REEL;match.cooldown=21;
        rr_sfx(FX_HURT);
        match.freeze=3;
    }
    if(!match.hp)finish(0);
}
static void next_exchange(void){
    match.phase=NEUTRAL;match.remain=wait_time[match.bout];
    match.special=match.beat=match.open=match.neutral_hit=match.chain=match.caught=match.guard=0;
    match.taunt=match.pattern==4?14:0;
}
static void start_rush(void){
    match.rush=0;match.pending=match.buffered=match.active=match.freeze=match.cooldown=match.reaction=match.open=match.chain=match.taunt=0;
    match.rush_frame=0; match.rush_wait=rush_time[0];
    rr_sfx(FX_CHARGE);
}
static void rush_tick(void){
    if(--match.rush_wait)return;
    if(++match.rush_frame==9){
        next_exchange();
        if(!match.rival_hp)finish(1);
        else {match.remain+=9;match.cooldown=6;match.reaction=7;match.pose=STAGGER;}
        return;
    }
    match.rush_wait=rush_time[match.rush_frame];
    if(match.rush_frame==5){
        hurt_rival(24,1);
        rr_sfx(FX_RUSH);
    }
}
static void punch(uint8_t buttons){
    uint8_t heavy=(buttons&J_B)!=0;
    match.move=heavy?CROSS:JAB;
    match.active=heavy?17:12;
    match.cooldown=heavy?23:14;
    // The fist travels first. Test the opening and spend damage at contact.
    match.pending=heavy?6:4;
    match.lean=match.lean_ticks=0;
}
static void land_punch(void){
    uint8_t heavy=match.move==CROSS;
    uint8_t damage;
    if(match.phase==WINDUP || match.phase==SWING || (match.phase==RECOVER && !match.open)){
        ++notes.shots_blocked;
        rr_sfx(FX_BLOCK);
        return;
    }
    if(!match.open && match.neutral_hit) {
        ++notes.shots_blocked;
        match.reaction=11;match.pose=COVER;
        rr_sfx(FX_BLOCK);
        return;
    }
    damage=match.open?(heavy?(match.chain?16:11):8):(heavy?5:3);
    if(damage>armour[match.bout])damage-=armour[match.bout];
    if(!match.open)match.neutral_hit=1;
    if(match.open)++notes.counters;
    if(match.open && heavy && match.chain)++notes.combos;
    match.chain=(match.open && !heavy)?26:0;
    hurt_rival(damage,0);
    match.reaction=heavy?14:10;match.pose=STAGGER;
    match.freeze=heavy?3:1;
    rr_sfx(heavy?FX_CROSS:FX_JAB);
    if(!match.rival_hp) finish(1);
}
static void special_windup(void){
    match.defence=defences[match.bout][match.beat];
    match.remain=signature_time[match.bout][match.beat];
    match.load_time=match.remain>>1;
    match.side=match.defence==LEFT_SLIP;
    match.phase=WINDUP;
    rr_sfx(match.beat?FX_WARN:FX_SPECIAL);
}
static void combat(void) {
    if(match.endwait){
        if(!--match.hold) {
            ++match.cel;
            if(match.cel==10){ref_start(card.outcome==TKO?WAVE_OFF:TEN_COUNT,0);return;}
            if(match.cel==19){menu(match.winner?WON:LOST);return;}
            match.hold=finish_holds[match.cel];
            if(match.cel==7 && !match.timeout_result)rr_sfx(FX_THUD);

        }
        return;
    }
    if(match.standup) {
        if(!--match.hold) {
            match.hold=4;
            if(++match.cel==8){match.cel=match.standup=0;rr_sfx(FX_BELL);}
        }
        return;
    }
    if(match.entrance) {
        uint8_t skip=pressed&(J_A|J_B|J_START);
        if(!skip && --match.hold) return;
        if(!skip && ++match.cel<15) {
            match.hold=entry_holds[match.cel];
            if(match.cel==5)rr_sfx(FX_FLOURISH);
            return;
        }
        match.entrance=0; tick=8;
        if(skip){
            rr_sfx(FX_BELL);
            if((keys&(J_A|J_UP))==(J_A|J_UP) && match.rush==4)start_rush();
        }else ref_start(ROUND_OPEN,0);
        return;
    }
    if(pressed&J_START){ref_pause=0;menu(PAUSED);return;}
    if(match.rush_wait){rush_tick();return;}
    if(pressed&(J_A|J_B) || ((pressed&J_UP) && (keys&J_A))){
        match.punch_keys=keys;
        match.buffered=((keys&J_UP)&&(keys&J_A)&&match.rush==4)?25:7;
    }
    if(match.freeze){--match.freeze;return;}
    if(match.taunt)--match.taunt;
    if(match.chain)--match.chain;
    match.subsecond+=elapsed;
    if(match.subsecond>=60) {
        match.subsecond-=60;
        if(!--match.seconds){
            // Settle the score at the bell, before the referee can be paused.
            rules_bell();
            if(!exhibit && card.outcome==POINTS)remember_result();
            ref_start(ROUND_CLOSE,0);
            return;
        }
    }
    if(match.active)--match.active;
    track_lean();
    if(match.cooldown)--match.cooldown;
    if(match.reaction)--match.reaction;
    if(match.buffered && match.rush==4 && (match.punch_keys&J_UP) && (match.punch_keys&J_A) && !(match.active&&match.move==REEL)){
        start_rush();return;
    }
    if(match.pending && !--match.pending) {
        land_punch();
        if(match.endwait || match.freeze)return;
    }
    if(!--match.remain){
        switch(match.phase) {
        case NEUTRAL:{
            uint8_t a=attacks[match.bout][match.pattern];
            match.pattern=(match.pattern+1)&7;
            match.special=!a;match.beat=0;
            if(match.special)special_windup();
            else{
                match.phase=WINDUP;match.remain=a&127;match.side=match.defence=a>>7;match.load_time=match.remain-6;
                rr_sfx(FX_WARN);
            }
            break;
        }
        case WINDUP: match.phase=SWING;match.remain=match.special&&!match.beat?16:12;connect();break;
        case SWING:
            if(match.special && defences[match.bout][match.beat+1]!=DONE){
                ++match.beat;match.guard=0;special_windup();
            }else{
                match.phase=RECOVER;match.open=match.caught;
                match.remain=match.caught?(openings[match.bout]+(match.special?6:0)):match.guard?20:17;
                match.guard=0;
            }
            break;
        default:next_exchange();break;
        }
    }
    if(match.buffered) {
        if(!match.cooldown && !match.endwait && !(match.phase==SWING && match.caught && match.remain<=6)) {
            match.buffered=0;
            punch(match.punch_keys);
        } else --match.buffered;
    }
}
// Exhibition's film reel also presents the artwork without Ace occluding
// the center of a rival's torso. No combat or health clock runs here.
static const char reel_name[][12]={"RING WALK","BATTLE WEAR","KNOCKDOWN","VICTORY"};
static const uint8_t reel_start[]={ENTER0,IDLE,FALL0,WIN0};
static const uint8_t reel_count[]={10,9,9,9};
static const uint8_t reel_cue[]={FX_ENTRY,FX_MENU,FX_KO,FX_SALUTE};
static void reel_frame(void){
    uint8_t p=reel_start[reel]+match.cel;
    if(reel==1) {
        p=match.cel%3==1?SWAY_L:IDLE;
        match.rival_hp=match.cel<3?MAX_HP:match.cel<6?TIRED:BATTERED;
        if(match.cel==3||match.cel==6) {
            rr_sfx(FX_JAB);
            centered(1,match.cel==3?"BRUISED":"BATTERED",HOT);
        }
    }
    foe_frame(p);
    match.hold=(match.cel+1==reel_count[reel])?39:reel==1?12:6;
}
static void show_clip(uint8_t index){
    reel=index&3;match.cel=0;
    match.rival_hp=reel==2?0:MAX_HP;
    centered(1,reel_name[reel],GOLD);
    reel_frame();rr_sfx(reel_cue[reel]);
}
static void start_show(void){
    blank();
    state=SHOWCASE;
    page=1;previous_foe=255;
    load_stage(match.bout,0);
    centered(0,names[match.bout],COOL);
    cell(4,0,RT_FLAIR,COOL);
    cell(15,0,(uint8_t)(RT_FLAIR+1u),COOL);
    centered(15,"",GOLD);
    centered(16,"UP NEXT",GOLD);
    centered(17,"A FIGHT   B BACK",COOL);
    rr_bout_music(match.bout);
    show_clip(0);
    flip();present(0);
}
static void watch_reel(void){
    if(pressed&(J_B|J_SELECT)){rr_music(SONG_TITLE);menu(INTRO);return;}
    if(pressed&(J_A|J_START)){enter_ring(1);return;}
    if(pressed&(J_LEFT|J_RIGHT)){
        match.bout=(match.bout+((pressed&J_LEFT)?7:1))&7;
        start_show();return;
    }
    if(pressed&(J_UP|J_DOWN)){
        show_clip(reel+((pressed&J_UP)?1:3));return;
    }
    if(!--match.hold){
        if(++match.cel==reel_count[reel])show_clip(reel+1);
        else{
            if(!reel && match.cel==5)rr_sfx(FX_FLOURISH);
            if(reel==2 && match.cel==7)rr_sfx(FX_THUD);
            reel_frame();
        }
    }
}
static void begin_story(void){
    exhibit=ref_pause=0;
    memset(&match,0,sizeof(match));
    rules_init();
    menu(PLOT);
}
static void story_menu(void){
    if(!saved_wins){begin_story();return;}
    exhibit=ref_pause=0;
    recall();
    menu(CONTINUE_STORY);
}
static void resume_story(void){
    // Only the next chapter (or the epilogue) survives a power cycle.
    // enter_ring(1) always starts a fresh match from the opponent card.
    recall();
    menu(match.skip_story?(saved_wins==8?CHAMP:INTRO):PLOT);
}
static void navigate(void){
    if(state==INTRO && exhibit && (pressed&J_UP)){start_show();return;}
    if(state==INTRO && exhibit && (pressed&(J_LEFT|J_RIGHT))){
        match.bout=(match.bout+((pressed&J_LEFT)?7:1))&7;
        rr_sfx(FX_MENU);
        menu(INTRO);
        return;
    }
    if(!(pressed&(J_START|J_A|J_B|J_SELECT)))return;
    rr_sfx(FX_MENU);
    switch(state){
    case TITLE:
        match.bout=match.chapter=match.skip_story=0;exhibit=(pressed&J_B)!=0;
        if(pressed&J_SELECT)menu(GUIDE);
        else if(exhibit)menu(INTRO);
        else story_menu();
        break;
    case CONTINUE_STORY:
        if(pressed&J_B)menu(TITLE);
        else if(pressed&J_SELECT)menu(REPLACE);
        else resume_story();
        break;
    case REPLACE:
        if(pressed&(J_B|J_SELECT))menu(CONTINUE_STORY);
        else if(pressed&J_A){
            clear_story();
            begin_story();
        }
        break;
    case GUIDE:
        exhibit=0;menu((pressed&(J_B|J_SELECT))?TITLE:RULES);break;
    case RULES:
        if(pressed&(J_B|J_SELECT))menu(GUIDE);
        else story_menu();
        break;
    case PLOT:
        if(pressed&J_SELECT)menu(TITLE);
        else if(pressed&J_START){match.skip_story=1;menu(match.chapter>=9?CHAMP:INTRO);}
        else if(pressed&(J_A|J_B)){
            if(match.chapter==0 || match.chapter==9){++match.chapter;menu(PLOT);}
            else menu(match.chapter==10?CHAMP:INTRO);
        }
        break;
    case INTRO: if(pressed&(J_B|J_SELECT))menu(TITLE);else enter_ring(1);break;
    case BREAK:case SCORES:
        if((pressed&J_B) && !card.outcome)menu(state==BREAK?SCORES:BREAK);
        else if(pressed&J_SELECT)menu(exhibit?INTRO:TITLE);
        else if(pressed&(J_A|J_START)) {
            if(card.outcome)decide();else next_round();
        }
        break;
    case PAUSED:
        if(pressed&J_SELECT)menu(exhibit?INTRO:TITLE);
        else if(pressed&J_START){
            if(ref_pause)ref_start(0,1);else enter_ring(0);
        }
        break;
    case LOST:case WON:
        if(pressed&J_SELECT)menu(TITLE);
        else if(pressed&J_B)menu(exhibit?INTRO:TITLE);
        else if(exhibit || card.outcome==DRAW)enter_ring(1);
        else if(state==LOST)begin_story();
        else if(match.bout==7){match.chapter=9;menu(match.skip_story?CHAMP:PLOT);}
        else {++match.bout;match.chapter=match.bout+1;menu(match.skip_story?INTRO:PLOT);}
        break;
    default: menu(TITLE);break;
    }
}
// The sound driver runs at VBlank even when a new cel takes multiple
// refreshes to upload. The fixed-bank trampoline can interrupt any art bank.
static void score_clock(void) NONBANKED {
    uint8_t k=joypad();
    rising|=k & ~sampled;
    sampled=k;
    ++clock_tick;
    rr_tick();
}
void ring_riot(SCRIPT_CTX * THIS) OLDCALL BANKED {
    THIS;
    disable_interrupts();
    remove_VBL(VBL_isr);
    IE_REG=VBL_IFLAG;
    enable_interrupts();
    if(!(KEY1_REG&KEY1F_DBLSPEED))cpu_fast();
    ENABLE_OAM_DMA;
    save_init();
    rr_sound_init();
    CRITICAL { add_VBL(score_clock); }
    sampled=rising=clock_tick=last_tick=match.rhythm=0;
    menu(TITLE);
    while(1) {
        vsync();
        if(state==FIGHT || state==SHOWCASE)flip();
        if(state==TITLE && !(tick&31))
            set_bkg_palette_entry(3,2,(tick&32)?RGB(31,25,7):RGB(31,30,19));
        // Preserve very short button taps between large tile transfers.
        CRITICAL {
            pressed=rising; keys=sampled|pressed; rising=0;
            elapsed=clock_tick-last_tick; last_tick=clock_tick;
        }
        match.rhythm+=elapsed;
        ++tick;
        if(state==FIGHT) {
            combat();
            if(state==FIGHT){
                foe_frame(foe_pose());
                hero_frame(hero_pose());
                hud();
            }
        }else if(state==OFFICIAL) {
            if(pressed&J_START){ref_pause=1;menu(PAUSED);}
            else{
                if(!match.endwait && (keys&(J_UP|J_A))==(J_UP|J_A) && match.rush==4)match.show_rush=1;
                uint8_t previous=official.event;
                uint8_t result=ref_step(elapsed,pressed);
                if(!exhibit && previous==TEN_COUNT && official.event==WAVE_OFF && card.outcome==KO)
                    remember_result();
                referee(result);
            }
        }else if(state==SHOWCASE)watch_reel();
        else navigate();
    }
}
