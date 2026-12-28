/* Exercise the cartridge save code against a private, synthetic 32 KiB SRAM.
   Including the actual source lets us interrupt the journal at any byte and
   reject records that have valid checksums but impossible checkpoints. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "../plugins/ring-riot/engine/src/riot_save.c"

struct match_state match;
struct scorecard card;
struct coach_notes notes;
struct ref_clock official;
volatile uint8_t _current_ram_bank;

static unsigned assertions;
#define check(condition) do { ++assertions; if (!(condition)) { \
    fprintf(stderr,"FAIL savecheck.c:%d  %s\n",__LINE__,#condition); exit(1); \
} } while(0)

enum { BANK_SIZE = 8192, BANKS = 4, SLOT_SIZE = 256, RUMBLE = 8 };
static uint8_t sram[BANKS][BANK_SIZE], before[BANKS][BANK_SIZE];
static _Alignas(struct record) uint8_t window[BANK_SIZE];
static unsigned switches;
static uint8_t origin, enabled, break_readback;

void mock_enable_ram(void) { enabled=1; }
void mock_switch_ram(uint8_t bank, uint8_t mask) {
    uint8_t old=_current_ram_bank, next=(old & ~mask) | (bank & mask);
    check(enabled && (next & 7)<BANKS);
    check((next & RUMBLE)==(origin & RUMBLE));
    check((switches==0 && (next & 7)==3) || (switches==1 && next==origin));
    memcpy(sram[old & 7],window,BANK_SIZE);
    memcpy(window,sram[next & 7],BANK_SIZE);
    _current_ram_bank=next;
    ++switches;
}
volatile uint8_t *mock_window(void) {
    /* commit() resolves a window address before switching, then reads the
       committed record for verification. Simulate loss on the latter read. */
    if(break_readback && switches==1) {
        window[(last_copy^1u)*SLOT_SIZE]=0;
        break_readback=0;
    }
    return window;
}

static void begin(uint8_t bank) {
    memcpy(before,sram,sizeof sram);
    origin=_current_ram_bank=bank;
    memcpy(window,sram[bank & 7],BANK_SIZE);
    switches=enabled=0;
}
static void finish(int read_only) {
    check(enabled && switches==2 && _current_ram_bank==origin);
    check(!memcmp(sram,before,3*BANK_SIZE));
    for (unsigned n=0;n<2;n++) {
        size_t start=n*SLOT_SIZE+sizeof(struct record);
        check(!memcmp(sram[3]+start,before[3]+start,SLOT_SIZE-sizeof(struct record)));
    }
    check(!memcmp(sram[3]+2*SLOT_SIZE,before[3]+2*SLOT_SIZE,BANK_SIZE-2*SLOT_SIZE));
    check(!memcmp(window,sram[origin & 7],BANK_SIZE));
    if(read_only) check(!memcmp(sram,before,sizeof sram));
}
static void untouched(void) {
    check(!enabled && !switches && _current_ram_bank==origin);
    check(!memcmp(sram,before,sizeof sram));
    check(!memcmp(window,before[origin & 7],BANK_SIZE));
}

/* A checkpoint carries no round, timer, health, or coach state. Corrupt
   the live values before recall so accidental snapshot restores show up. */
static void resume_at(uint8_t wins,uint8_t skip) {
    struct match_state expected;
    memset(&match,0xd5,sizeof match);
    memcpy(&expected,&match,sizeof match);
    expected.bout=wins==8?7:wins;
    expected.chapter=wins?wins+1:0;
    expected.skip_story=wins?skip:0;
    begin(0); recall(); untouched();
    check(!memcmp(&match,&expected,sizeof match));
    check(card.round==3 && card.count_time==409);
    check(notes.combos==7 && official.time==371);
}
static void boot(uint8_t wins,uint8_t skip) {
    memset(&cached,0,sizeof cached);
    memset(&scratch,0,sizeof scratch);
    saved_wins=save_error=last_copy=0;
    card=(struct scorecard){.round=3,.count_time=409};
    notes=(struct coach_notes){.combos=7};
    official=(struct ref_clock){.time=371};
    begin(2|RUMBLE); save_init(); finish(1);
    check(!save_error && saved_wins==wins);
    resume_at(wins,skip);
}
static void result(uint8_t bout,uint8_t skip,uint8_t outcome,uint8_t ahead) {
    match.bout=bout;
    match.chapter=bout+1;
    match.skip_story=skip;
    card.outcome=outcome;
    card.ahead=ahead;
    remember_result();
    check(match.bout==bout && match.chapter==bout+1 && match.skip_story==skip);
    check(card.outcome==outcome && card.ahead==ahead);
}
static void win(uint8_t bout,uint8_t skip,uint8_t outcome,uint8_t bank) {
    uint8_t old=last_copy;
    uint8_t serial=saved_wins?(uint8_t)(cached.serial+1):1;
    begin(bank); result(bout,skip,outcome,PLAYER); finish(0);
    check(!save_error && saved_wins==bout+1 && last_copy==(old^1));
    check(cached.wins==bout+1 && cached.skip==skip && cached.serial==serial);
    check(!memcmp(sram[3]+old*SLOT_SIZE,before[3]+old*SLOT_SIZE,SLOT_SIZE));
    check(sram[3][last_copy*SLOT_SIZE]==MARKER);
}
static void no_change(uint8_t bout,uint8_t outcome,uint8_t ahead) {
    uint8_t wins=saved_wins,skip=cached.skip,serial=cached.serial,old=last_copy;
    begin(RUMBLE|3); result(bout,!skip,outcome,ahead); untouched();
    check(saved_wins==wins && last_copy==old && cached.serial==serial);
    resume_at(wins,skip);
    boot(wins,skip);
}
static void progression(void) {
    check(sizeof(struct progress)==8);
    for(int fill=0;fill<=255;fill+=85) {
        memset(sram,fill,sizeof sram);
        boot(0,0);
        begin(1); clear_story(); untouched();
        no_change(0,POINTS,RIVAL);
        no_change(0,DRAW,2);
        no_change(0,LIVE,PLAYER);
    }
    for(unsigned skip=0;skip<2;skip++)for(unsigned method=KO;method<=POINTS;method++) {
        for(unsigned i=0;i<BANKS;i++) memset(sram[i],0x40+i,BANK_SIZE);
        boot(0,0);
        for(unsigned bout=0;bout<8;bout++) {
            uint8_t bank=(bout&3)|((bout&4)?RUMBLE:0);
            begin(bank); save_init(); finish(1);
            win(bout,skip,method,bank);
            check(last_copy==((bout+1)&1));
            boot(bout+1,skip);
            no_change(bout,DRAW,2);
            no_change(bout,LIVE,PLAYER);
            no_change(bout,LIVE,RIVAL);
            no_change(bout,POINTS,2);
            no_change(8,KO,PLAYER);
        }
    }
    puts("PASS all win methods, wins 1-8, skip flag, ending, mapper and unchanged unfinished fights");
}
static void erase(void) {
    for(unsigned method=KO;method<=POINTS+1;method++) {
        memset(sram,0xff,sizeof sram);
        boot(0,0);
        win(0,0,KO,1);
        win(1,1,TKO,2);
        boot(2,1);
        check(sram[3][0]==MARKER && sram[3][SLOT_SIZE]==MARKER);
        begin(1|RUMBLE);
        if(method==POINTS+1)clear_story();
        else result(2,1,method,RIVAL);
        finish(0);
        check(!save_error && !saved_wins && !last_copy);
        check(sram[3][0]==0 && sram[3][SLOT_SIZE]==0);
        boot(0,0);
        begin(0); clear_story(); untouched();
        win(0,0,KO,0);
        check(last_copy==1 && cached.serial==1);
        boot(1,0);
    }
    puts("PASS losses and confirmed replacements clear both generations and restart on copy 1");
}
static void journal(void) {
    memset(sram,0xff,sizeof sram);
    boot(0,0);
    win(0,0,KO,1);
    uint8_t *latest=sram[3]+SLOT_SIZE;
    struct record previous,good;
    memcpy(&previous,latest,sizeof previous);
    win(1,1,TKO,2);
    win(2,0,POINTS,0);
    memcpy(&good,latest,sizeof good);
    /* Each prefix ends before the final marker write. The last committed
       record should load whether power failed before or after the checksum. */
    for(size_t k=1;k<=sizeof good;k++) {
        memcpy(latest,&previous,sizeof previous);
        memcpy(latest,&good,k);
        latest[0]=0;
        boot(2,1);
        check(last_copy==0);
    }
    memcpy(latest,&good,sizeof good);
    boot(3,0);
    for(size_t i=0;i<sizeof good;i++) {
        if(i>=offsetof(struct record,check)+sizeof good.check)break;
        if(i>=offsetof(struct record,data)+sizeof good.data && i<offsetof(struct record,check))continue;
        latest[i]^=0x20;
        boot(2,1);
        memcpy(latest,&good,sizeof good);
    }
    for(int i=0;i<6;i++){
        struct record bad=good;
        switch(i){
            case 0:bad.data.signature[0]='X';break;
            case 1:bad.data.version=1;break;
            case 2:++bad.data.version;break;
            case 3:bad.data.wins=0;break;
            case 4:bad.data.wins=9;break;
            case 5:bad.data.skip=2;break;
        }
        bad.check=checksum(&bad.data);
        memcpy(latest,&bad,sizeof bad);
        boot(2,1);
    }
    sram[3][0]=0;
    boot(0,0);
    win(0,1,KO,2);
    break_readback=1;
    begin(RUMBLE);result(1,0,TKO,PLAYER);finish(0);
    check(!break_readback && save_error && saved_wins==1 && last_copy==1);
    resume_at(1,1);
    boot(1,1);
    win(1,0,POINTS,1);
    boot(2,0);
    puts("PASS interrupted writes, corrupt and obsolete records, failed readback, fallback and retry");
}
static void generations(void) {
    memset(sram,0,sizeof sram);boot(0,0);
    for(unsigned i=1;i<=514;i++){
        uint8_t bout=(i-1)%8,skip=i&1;
        win(bout,skip,POINTS,RUMBLE);
        boot(bout+1,skip);
        check(cached.serial==(uint8_t)i);
    }
    puts("PASS 514 commits and cold boots across two serial wraps");
}
int main(void) {
    progression(); erase(); journal(); generations();
    printf("PASS %u cartridge save assertions\n",assertions);
    return 0;
}
