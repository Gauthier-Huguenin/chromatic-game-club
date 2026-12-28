#ifndef RR_RULES_H
#define RR_RULES_H
#include <gbdk/platform.h>

#define ROUND_TIME 60
#define ROUND_LIMIT 3
enum { LIVE, KO, TKO, POINTS, DRAW };
enum { PLAYER, RIVAL };
struct scorecard {
    uint8_t round, outcome, ahead;
    uint8_t falls[2], total[2], points[2], score[2][ROUND_LIMIT];
    uint16_t damage[2], damage_all[2];
    uint8_t count, target, effort, fallen, stand_at;
    uint16_t count_time;
};
extern struct scorecard card;

void rules_init(void) BANKED;
void rules_new_round(void) BANKED;
void rules_bell(void) BANKED;
void rules_fall(uint8_t fighter, uint8_t rival, uint8_t gold) BANKED;
uint8_t rules_count(uint8_t delta, uint8_t edges) BANKED;
void score_panel(uint8_t bout) BANKED;

#endif
