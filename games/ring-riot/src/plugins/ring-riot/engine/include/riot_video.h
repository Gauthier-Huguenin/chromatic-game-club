#ifndef RIOT_VIDEO_H
#define RIOT_VIDEO_H
#include <gbdk/platform.h>
extern uint16_t rr_screen_pal[32];
extern uint8_t rr_loading;
struct cell_ref { uint8_t bank; const uint8_t *data; };
void rr_enemy_pixels(uint8_t bank,const uint8_t *p,uint8_t page,uint8_t wear) NONBANKED;
void rr_ace_pixels(uint8_t bank,const uint8_t *p,uint8_t page) NONBANKED;
void load_foe(uint8_t rival,uint8_t pose,uint8_t page,uint8_t wear) BANKED;
void load_hero(uint8_t pose,uint8_t page,uint8_t wear) BANKED;
void load_official(uint8_t rival,uint8_t pose,uint8_t page) BANKED;
#endif
