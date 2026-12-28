#ifndef RIOT_AUDIO_H
#define RIOT_AUDIO_H

#include <gbdk/platform.h>

enum {
    SONG_SILENT, SONG_TITLE, SONG_BOUT, SONG_WIN, SONG_LOSE, SONG_CORNER, SONG_STORY, SONG_HOME
};
enum {
    FX_MENU, FX_BELL, FX_WARN, FX_DODGE, FX_BLOCK,
    FX_JAB, FX_CROSS, FX_RUSH, FX_HURT, FX_KO, FX_CHARGE, FX_SPECIAL,
    FX_ENTRY, FX_FLOURISH, FX_THUD, FX_SALUTE,
    FX_TAP, FX_COUNT, FX_LAST, FX_STOP, FX_RISE
};

void rr_sound_init(void) BANKED;
void rr_music(uint8_t song) BANKED;
void rr_bout_music(uint8_t bout) BANKED;
void rr_sfx(uint8_t fx) BANKED;
void rr_story(uint8_t chapter) BANKED;
void rr_tick(void) BANKED;

#endif
