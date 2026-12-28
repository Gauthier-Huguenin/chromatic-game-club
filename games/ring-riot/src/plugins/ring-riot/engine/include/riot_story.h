#ifndef RIOT_STORY_H
#define RIOT_STORY_H
#include "riot_rules.h"

// Live match state. None of this struct is written to cartridge memory.
struct match_state {
    uint8_t bout, chapter, skip_story, hp, rival_hp, rush, seconds, subsecond;
    uint8_t pattern, phase, remain, side, open, endwait, winner, taunt;
    uint8_t move, active, cooldown, reaction, pose, caught, guard, neutral_hit;
    uint8_t load_time, freeze, special, beat, defence, chain, punch_keys, buffered;
    uint8_t timeout_result, rush_frame, rush_wait, entrance, cel, hold;
    uint8_t lean, lean_ticks, pending, standup, show_rush, gold_finish, rhythm;
};
struct coach_notes {
    uint8_t slips, chips, signature_hits, shots_blocked, counters, combos;
};
struct ref_clock { uint16_t time; uint8_t event, beat; };
extern struct match_state match;
extern struct coach_notes notes;
extern struct ref_clock official;

// Story stores one checkpoint between fights. Eight wins unlock the ending.
extern uint8_t saved_wins, save_error;
void save_init(void) BANKED;
void remember_result(void) BANKED;
void clear_story(void) BANKED;
void recall(void) BANKED;
void jo_talk(void) BANKED;
void save_panel(uint8_t confirm) BANKED;
void story_verdict(void) BANKED;
#endif
