#ifndef RR_REF_H
#define RR_REF_H
#include <gbdk/platform.h>
enum { ROUND_OPEN, TEN_COUNT, WAKE_UP, WAVE_OFF, ROUND_CLOSE };
enum { REF_WAIT, REF_BOX, REF_RISE, REF_STOP, REF_SCORE };
void ref_enter(uint8_t event,uint8_t stage,uint8_t resume) BANKED;
uint8_t ref_step(uint8_t delta,uint8_t pressed) BANKED;
#endif
