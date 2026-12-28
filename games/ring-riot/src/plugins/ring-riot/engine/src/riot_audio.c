#pragma bank 255
#include "riot_audio.h"

/* Ring Riot, four voices. Pulse 1 and the noise channel hand the groove
   over to the gloves whenever a cue plays. Pulse 2 and wave keep time. */
enum {
    C3=1046, Db3=1102, D3=1155, Eb3=1205, E3=1253, F3=1297, Fs3=1339,
    Ab3=1417, Db4=1575, Ab5=1890, B5=1915, D6=1936, E6=1949,
    G3=1379, A3=1452, Bb3=1486, B3=1517, C4=1547, D4=1602, Eb4=1627,
    E4=1650, F4=1673, Fs4=1694, G4=1714, Ab4=1732, A4=1750, Bb4=1767,
    B4=1783, C5=1798, Db5=1812, D5=1825, Eb5=1837, E5=1849, F5=1860,
    Fs5=1871, G5=1881, A5=1899, Bb5=1907, C6=1923
};

#include "riot_score.h"

/* The wave voice reads a pulse pitch one octave lower. This round bass
   has a little extra edge in the first half for small speakers. */
static const uint8_t bass_wave[16] = {
    0x79,0xce,0xff,0xfd,0xb9,0x99,0xac,0xba,0x86,0x31,0x00,0x02,0x46,0x66,0x53,0x45
};

/* Each row is a bar of sixteenths. Rests let the envelope ring out. */
static const uint16_t bass[][16] = {
    {G3,0,0,G4, 0,D4,F4,0, G3,0,Bb3,0, 0,F4,D4,0},
    {G3,0,D4,0, 0,G4,0,G3, 0,Bb3,0,C4, D4,0,0,F4},
    {Eb4,0,0,Bb3, 0,Eb4,0,D4, C4,0,0,G3, 0,Bb3,C4,0},
    {F4,0,0,C4, 0,F4,C4,0, D4,0,A3,0, D4,0,Fs4,0},
    {G3,0,0,0, D4,0,0,G4, 0,G3,0,D4, 0,0,F4,0},
    {C4,0,0,G3, 0,Bb3,0,C4, 0,G4,E4,0, F4,0,0,Fs4},
    {Bb3,0,0,F4, 0,Bb3,0,C4, D4,0,A3,0, 0,D4,0,Fs4},
    {G3,0,D4,0, G4,0,0,0, C4,0,0,0, D4,0,0,0},
    {G3,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0},
    {G3,0,0,0, F4,0,0,0, Eb4,0,0,0, D4,0,0,0}
};

static const uint16_t hook[][16] = {
    {G4,0,0,Bb4, 0,C5,D5,0, 0,G4,0,F5, 0,D5,0,0},
    {0,0,Bb4,0, C5,0,Db5,D5, 0,0,C5,0, Bb4,0,0,F4},
    {G4,0,0,Bb4, 0,D5,Eb5,0, 0,C5,0,G4, 0,Bb4,0,0},
    {A4,0,0,C5, 0,F5,0,0, D5,0,0,A4, 0,Fs4,0,0},
    {G5,0,0,D5, 0,Bb4,C5,0, 0,D5,0,G4, 0,0,F4,0},
    {0,0,G4,0, Bb4,0,C5,0, D5,0,F5,0, 0,D5,Db5,C5},
    {Bb4,0,0,F5, 0,D5,0,Bb4, A4,0,0,D5, 0,A4,0,Fs4},
    /* Short brass answers leave air for the warning and impact sounds. */
    {0,0,0,0, 0,D4,0,F4, G4,0,0,0, 0,0,0,0},
    {0,0,0,0, 0,0,0,0, 0,0,Bb4,0, A4,0,0,F4},
    {0,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0},
    {0,0,G4,0, 0,0,C5,0, 0,Bb4,0,G4, 0,0,0,0},
    {0,0,0,0, 0,G4,0,Bb4, D5,0,0,0, 0,0,0,0},
    {0,0,0,0, 0,0,0,0, 0,A4,0,0, D5,0,0,Fs4},
    /* Victory in G major and a falling minor cadence for a loss. */
    {G4,0,B4,D5, G5,0,0,0, E5,0,G5,0, A5,0,Fs5,0},
    {G5,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0},
    {G4,0,0,0, F4,0,0,0, Eb4,0,0,0, D4,0,0,0},
    {Bb3,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0}
};

/* Packed bass and hook row indices. */
static const uint8_t title_score[] = {0x00,0x11,0x22,0x33,0x04,0x15,0x22,0x66};
static uint8_t rival;
static uint8_t song, step, row_wait, cue, tail;

static void noise(uint8_t env, uint8_t tone) {
    NR41_REG = 0;
    NR42_REG = env;
    NR43_REG = tone;
    NR44_REG = 0x80;
}

static void effect(uint16_t freq, uint8_t sweep, uint8_t env, uint8_t shape) {
    NR10_REG = sweep;
    NR11_REG = shape;
    NR12_REG = env;
    NR13_REG = (uint8_t)freq;
    NR14_REG = 0x80 | (freq >> 8);
}

void rr_sound_init(void) BANKED {
    uint8_t i;
    NR52_REG = 0;
    NR52_REG = 0x80;
    NR50_REG = 0x66;
    NR51_REG = 0xff;
    NR30_REG = 0;
    for (i = 0; i < 16; ++i) AUD3WAVE[i] = bass_wave[i];
    rival = song = step = row_wait = cue = tail = 0;
}

static void start_score(uint8_t track) {
    uint8_t i;
    const uint8_t *wave;
    NR22_REG = 0;
    NR30_REG = 0;
    if (!tail) {
        NR12_REG = 0;
        NR42_REG = 0;
    }
    if (track) {
        wave = track == SONG_BOUT ? waves[rival] : bass_wave;
        for (i = 0; i < 16; ++i) AUD3WAVE[i] = wave[i];
    }
    step = row_wait = 0;
    song = track;
}

void rr_music(uint8_t track) BANKED {
    CRITICAL { start_score(track); }
}

void rr_bout_music(uint8_t bout) BANKED {
    CRITICAL {
        rival = bout & 7;
        start_score(SONG_BOUT);
    }
}

// Ring-walk pickups and victory calls in the key of each venue.
static const uint16_t call[][4] = {
    {D4,F4,A4,D5},{A4,Db5,E5,A5},{E4,G4,B4,E5},{C4,Eb4,G4,C5},
    {D4,Fs4,A4,D5},{Fs4,A4,Db5,Fs5},{G4,B4,D5,G5},{Bb3,Db4,F4,Bb4}
};
static void start_effect(uint8_t fx) {
    cue = fx;
    tail = 10;
    switch (fx) {
    case FX_TAP:
        effect(G5,0,0x41,0x40); tail=4;
        break;
    case FX_COUNT:
        effect(D4,0x19,0x92,0x80); noise(0x81,0x35);tail=12;
        break;
    case FX_LAST:
        effect(D5,0x19,0xc2,0x40);noise(0x91,0x36);tail=16;
        break;
    case FX_STOP:
        effect(A5,0,0xc3,0);noise(0x81,0x24);tail=49;
        break;
    case FX_RISE:
        effect(G4,0,0x92,0x40);noise(0x42,0x33);tail=22;
        break;
    case FX_ENTRY:
        effect(call[rival][0],0,0x93,0x80);
        noise(0x53,0x57);tail=22;
        break;
    case FX_FLOURISH:
        effect(call[rival][1],0,0x91,0x40);
        noise(0x42,0x24);tail=18;
        break;
    case FX_SALUTE:
        effect(call[rival][0],0,0x92,0x40);
        noise(0x63,0x24);tail=48;
        break;
    case FX_THUD:
        effect(C3,0x1a,0xe3,0x80);
        noise(0xc3,0x64);tail=20;
        break;
    case FX_MENU:
        effect(D5,0,0x71,0x40);
        break;
    case FX_BELL:
        effect(A5,0,0xb2,0);
        noise(0x51,0x14);
        tail = 32;
        break;
    case FX_WARN:
        effect(Bb4,0,0x91,0x40);
        tail = 14;
        break;
    case FX_DODGE:
        NR12_REG = 0;
        noise(0x62,0x43);
        break;
    case FX_BLOCK:
        effect(D4,0x1b,0x61,0);
        noise(0x91,0x46);
        break;
    case FX_JAB:
        effect(C4,0x1a,0xb1,0x80);
        noise(0xa1,0x34);
        break;
    case FX_CROSS:
        effect(A3,0x19,0xd1,0x80);
        noise(0xd1,0x55);
        tail = 13;
        break;
    case FX_CHARGE:
        effect(D4,0,0xa2,0x80);
        noise(0x62,0x55);
        tail = 30;
        break;
    case FX_SPECIAL:
        effect(Eb5,0,0xc2,0x40);
        noise(0x61,0x28);
        tail = 24;
        break;
    case FX_RUSH:
        effect(C5,0x1a,0xe1,0x40);
        noise(0xe1,0x33);
        tail = 18;
        break;
    case FX_HURT:
        effect(G3,0x29,0xc1,0x40);
        noise(0xc1,0x64);
        tail = 15;
        break;
    case FX_KO:
        effect(G4,0x2a,0xd2,0x80);
        noise(0xe2,0x56);
        tail = 30;
        break;
    }
}

void rr_sfx(uint8_t fx) BANKED {
    CRITICAL { start_effect(fx); }
}

/* Secondary transients and echoes. A new cue cancels the old tail. */
static void echo(void) {
    --tail;
    if (cue == FX_STOP) {
        if(tail==34 || tail==19)effect(A5,0,0xb3,0);
        if(tail==43 || tail==28 || tail==13)effect(1959,0,0x73,0x40);
    } else if(cue==FX_RISE) {
        if(tail==17)effect(B4,0,0x91,0x40);
        if(tail==12)effect(D5,0,0x92,0x40);
        if(tail==7)effect(G5,0,0x73,0x40);
    } else if (cue == FX_ENTRY) {
        if(tail==16 || tail==10)effect(call[rival][tail==16?1:2],0,0x81,0x40);
    } else if (cue == FX_FLOURISH) {
        if(tail==13)effect(call[rival][2],0,0x81,0x40);
        if(tail==9)effect(call[rival][3],0,0x93,0);
    } else if (cue == FX_SALUTE) {
        if(tail==40)effect(call[rival][1],0,0xb2,0x80);
        if(tail==32)effect(call[rival][2],0,0xb2,0x40);
        if(tail==25)noise(0x82,0x34);
        if(tail==21)effect(call[rival][3],0,0xb4,0x80);
        if(tail==10)effect(call[rival][3],0,0x74,0x40);
    } else if (cue == FX_BELL) {
        if (tail == 28) effect(1959,0,0x62,0);
        if (tail == 25) effect(A5,0,0x95,0x40);
        if (tail == 13) effect(A5,0,0x43,0);
    } else if (cue == FX_WARN && tail == 9) {
        effect(F5,0,0xa1,0x40);
    } else if (cue == FX_MENU && tail == 7) {
        effect(G5,0,0x61,0x40);
    } else if (cue == FX_DODGE && tail == 7) {
        NR43_REG = 0x24;
    } else if (cue == FX_CHARGE) {
        switch (tail) {
        case 26: effect(A4,0,0xa1,0x80); break;
        case 22: effect(D5,0,0xb1,0x40); noise(0x52,0x33); break;
        case 18: effect(Fs5,0,0xc1,0x40); break;
        case 15: effect(A5,0,0xc1,0); noise(0x51,0x23); break;
        case 12: effect(D6,0,0xd1,0); break;
        case 9:  effect(E6,0,0xb1,0x40); break;
        case 6:  effect(D6,0,0xa1,0); break;
        case 3:  effect(E6,0,0x81,0); break;
        }
    } else if (cue == FX_SPECIAL) {
        if (tail == 19 || tail == 9) effect(A5,0,0xc1,0);
        if (tail == 14) effect(Eb5,0,0xc2,0x40);
    } else if (cue == FX_RUSH && tail == 14) {
        noise(0xc1,0x56);
        effect(Bb3,0x29,0xe1,0x80);
    } else if (cue == FX_KO && tail == 22) {
        noise(0xb2,0x65);
        effect(D4,0x39,0xb2,0x80);
    }
}

static void drums(uint8_t col) {
    if (col == 0 || col == 8 || col == 11) {
        effect(C4,0x19,0x71,0x80);
        noise(0x31,0x52);
    } else if (col == 4 || col == 12) {
        noise(0x61,0x35);
    } else if (col == 14 && (step & 0x30) == 0x30) {
        noise(0x42,0x24);
    } else if ((col & 3) == 2) {
        noise(0x21,0x12);
    }
}

static void fight_drums(uint8_t bar, uint8_t col) {
    switch (kits[rival][(bar & 3) == 3][col]) {
    case 'K': effect(C4,0x19,0x81,0x80); noise(0x41,0x54); break;
    case 'k': effect(A3,0x29,0x61,0x40); noise(0x31,0x43); break;
    case 'S': noise(0x71,0x35); break;
    case 'P': noise(0x62,0x26); break;
    case 'h': noise(0x21,0x12); break;
    case 'H': noise(0x31,0x14); break;
    case 'O': noise(0x42,0x22); break;
    case 'o': noise(0x32,0x24); break;
    case 'r': noise(0x41,0x3b); break;
    }
}

static void fight_tick(uint8_t bar, uint8_t col) {
    const struct instrument *voice = band + rival;
    uint16_t pitch;
    row_wait = ((col & 1) ? voice->odd : voice->even) - 1;
    pitch = grooves[rival][bar & 3][col];
    if (pitch) {
        NR30_REG = 0;
        NR31_REG = (col & 3) ? 227 : voice->gate;
        NR32_REG = 0x40;
        NR33_REG = (uint8_t)pitch;
        NR30_REG = 0x80;
        NR34_REG = 0xc0 | (pitch >> 8);
    }
    pitch = melodies[rival][bar][col];
    if (pitch) {
        NR21_REG = bar & 4 ? voice->reply : voice->lead;
        NR22_REG = voice->env;
        NR23_REG = (uint8_t)pitch;
        NR24_REG = 0x80 | (pitch >> 8);
    }
    if (!tail) fight_drums(bar,col);
    ++step;
    if ((rival == 3 || rival == 4) && col == 11) step += 4;
    if (step == 128) step = 0;
}

// Corner vamp, Harbor Gym and its homecoming reprise in the major.
static const uint16_t air[3][32]={
    {G4,0,Bb4,D5, 0,0,C5,Bb4, A4,0,0,C5, 0,A4,0,F4,
     G4,0,Bb4,D5, 0,G5,0,0, F5,0,D5,0, C5,0,0,A4},
    {D4,0,G4,0, Bb4,0,0,A4, G4,0,0,D4, F4,0,0,0,
     D4,0,G4,0, Bb4,0,C5,0, D5,0,0,Bb4, A4,0,0,0},
    {D4,0,G4,0, B4,0,0,A4, G4,0,0,D4, E4,0,0,G4,
     B4,0,D5,0, E5,0,D5,B4, A4,0,0,D5, G5,0,0,0}
};
static const uint16_t roots[3][8]={
    {G3,D4,F3,C4,Eb3,Bb3,D3,Fs3},
    {G3,D4,Eb3,Bb3,C4,G3,D4,A3},
    {G3,D4,E3,B3,C4,G3,D4,G3}
};
void rr_story(uint8_t chapter) BANKED {
    uint8_t track=chapter>=9?SONG_HOME:SONG_STORY;
    CRITICAL { if(song!=track)start_score(track); }
}
static void interlude(uint8_t k){
    uint16_t pitch;
    row_wait=k==1?13:k==2?10:8;
    if(!(step&3)){
        pitch=roots[k][step>>2];
        NR30_REG=0;NR31_REG=k?128:190;NR32_REG=0x40;
        NR33_REG=(uint8_t)pitch;NR30_REG=0x80;NR34_REG=0xc0|(pitch>>8);
    }
    pitch=air[k][step];
    if(pitch){
        NR21_REG=k==1?0x80:0x40;NR22_REG=k?0x64:0x62;
        NR23_REG=(uint8_t)pitch;NR24_REG=0x80|(pitch>>8);
    }
    if(!tail && !k)noise((step&3)?0x11:0x42,(step&3)?0x13:0x46);
    if(!tail && k==2 && (step&3)==2)noise(0x31,0x24);
    step=(step+1)&31;
}

void rr_tick(void) BANKED {
    uint8_t row, col, bar, fanfare;
    uint16_t pitch;
    if (tail) echo();
    if (!song) return;
    if (row_wait) {
        --row_wait;
        return;
    }
    bar = step >> 4;
    col = step & 15;
    if (song == SONG_BOUT) {
        fight_tick(bar,col);
        return;
    }
    if(song>=SONG_CORNER){interlude(song-SONG_CORNER);return;}
    fanfare = song >= SONG_WIN;
    if (song == SONG_TITLE) {
        row = title_score[bar];
        row_wait = 5;
    } else if (song == SONG_WIN) {
        row = bar ? 0x8e : 0x7d;
        row_wait = 4;
    } else {
        row = bar ? 0x80 : 0x9f;
        row_wait = 7;
    }
    pitch = bass[row >> 4][col];
    if (pitch) {
        NR30_REG = 0;
        NR31_REG = (fanfare && bar) ? 144 : ((col & 3) ? 236 : 218);
        NR32_REG = 0x40;
        NR33_REG = (uint8_t)pitch;
        NR30_REG = 0x80;
        NR34_REG = 0xc0 | (pitch >> 8);
    }
    if (song == SONG_LOSE && bar) pitch = hook[16][col];
    else pitch = hook[row & 15][col];
    if (pitch) {
        NR21_REG = song == SONG_LOSE ? 0x80 : 0x40;
        NR22_REG = fanfare ? (bar ? 0x86 : 0x82) : 0x72;
        NR23_REG = (uint8_t)pitch;
        NR24_REG = 0x80 | (pitch >> 8);
    }
    if (!tail) {
        if (!fanfare) drums(col);
        else if (song == SONG_WIN && (!bar || !col)) drums(col);
    }
    ++step;
    if (fanfare && step == 32) song = SONG_SILENT;
    if (step == 128) step = 0;
}
