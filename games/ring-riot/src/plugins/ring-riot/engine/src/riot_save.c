#pragma bank 255
#include <string.h>
#include "system.h"
#include "riot_story.h"

// GB Studio uses SRAM banks 0 to 2. One Story slot uses two independently
// committed copies in bank 3. Keep the rumble flag and restore the old bank.
enum { SAVE_VERSION=2, MARKER=0xa7 };
// V1 carried complete mid-bout snapshots. Only V2 records are checkpoints.
struct progress {
    uint8_t signature[4], version, serial, wins, skip;
};
struct record {
    uint8_t committed;
    struct progress data;
    uint16_t check;
};
typedef char fits_record[(sizeof(struct record)<256u)?1:-1];
#ifndef RR_TEST_SRAM
#define RR_TEST_SRAM ((volatile uint8_t *)0xa000u)
#endif
static struct progress cached;
static struct record scratch;
static uint8_t last_copy;
uint8_t saved_wins, save_error;

static volatile struct record *slot(uint8_t which) {
    return (volatile struct record *)(RR_TEST_SRAM + (which?256u:0u));
}
static uint16_t checksum(const struct progress *p) {
    const uint8_t *s=(const uint8_t *)p;
    uint8_t a=17,b=91;
    for(uint8_t i=0;i<sizeof(*p);i++){a+=*s++;b+=a;}
    return ((uint16_t)b<<8)|a;
}
static uint8_t valid(void) {
    const struct progress *p=&scratch.data;
    return scratch.committed==MARKER && !memcmp(p->signature,"RIOT",4) &&
        p->version==SAVE_VERSION && scratch.check==checksum(p) &&
        p->wins>=1 && p->wins<=8 && p->skip<=1;
}
static void read_copy(uint8_t index) {
    volatile uint8_t *src=(volatile uint8_t *)slot(index);
    uint8_t *dst=(uint8_t *)&scratch;
    for(uint8_t i=0;i<sizeof(scratch);i++)*dst++=*src++;
}
void save_init(void) BANKED {
    uint8_t old=_current_ram_bank;
    saved_wins=save_error=last_copy=0;
    ENABLE_RAM_MBC5;
    SWITCH_RAM_BANK(3,0x07u);
    for(uint8_t i=0;i!=2;i++){
        read_copy(i);
        // Neighbouring generations differ by one, including 255 -> 0.
        if(valid() && (!saved_wins || (uint8_t)(scratch.data.serial-cached.serial)<128)){
            memcpy(&cached,&scratch.data,sizeof(cached));
            saved_wins=cached.wins;
            last_copy=i;
        }
    }
    SWITCH_RAM_BANK(old,RAM_BANKS_AND_FLAGS);
}
static void commit(void) {
    uint8_t index=last_copy^1;
    uint8_t old=_current_ram_bank;
    volatile struct record *target=slot(index);
    volatile uint8_t *dst=(volatile uint8_t *)target;
    uint8_t *src=(uint8_t *)&scratch;
    uint8_t serial=scratch.data.serial;
    scratch.check=checksum(&scratch.data);
    ENABLE_RAM_MBC5;
    SWITCH_RAM_BANK(3,0x07u);
    target->committed=0;
    for(uint8_t i=1;i<sizeof(scratch);i++)dst[i]=src[i];
    target->committed=MARKER;
    read_copy(index);
    SWITCH_RAM_BANK(old,RAM_BANKS_AND_FLAGS);
    save_error=!valid() || scratch.data.serial!=serial;
    if(!save_error) {
        memcpy(&cached,&scratch.data,sizeof(cached));
        saved_wins=cached.wins;
        last_copy=index;
    }
}
// Both generations must cease to be valid before returning to the title.
// Removing just the latest one would resurrect an older run at the next boot.
void clear_story(void) BANKED {
    uint8_t old=_current_ram_bank;
    save_error=0;
    if(!saved_wins)return;
    ENABLE_RAM_MBC5;
    SWITCH_RAM_BANK(3,0x07u);
    volatile struct record *a=slot(0),*b=slot(1);
    a->committed=0;
    b->committed=0;
    save_error=(a->committed==MARKER || b->committed==MARKER);
    SWITCH_RAM_BANK(old,RAM_BANKS_AND_FLAGS);
    saved_wins=last_copy=0;
    memset(&cached,0,sizeof(cached));
}
void remember_result(void) BANKED {
    if(card.outcome!=KO && card.outcome!=TKO && card.outcome!=POINTS)return;
    if(card.ahead==RIVAL){
        clear_story();
        return;
    }
    if(card.ahead!=PLAYER || match.bout>=8)return;
    struct progress *p=&scratch.data;
    memcpy(p->signature,"RIOT",4);
    p->version=SAVE_VERSION;
    p->serial=saved_wins?cached.serial+1:1;
    p->wins=match.bout+1;
    p->skip=match.skip_story;
    commit();
}
void recall(void) BANKED {
    match.bout=saved_wins==8?7:saved_wins;
    match.chapter=saved_wins?saved_wins+1:0;
    match.skip_story=saved_wins?cached.skip:0;
}
