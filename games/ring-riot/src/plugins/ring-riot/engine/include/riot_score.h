/* Ring Riot • eight arrangements. Each group of four is one beat in
   sixteenths. Zeroes leave the current envelope to decay. The 12-step
   tunes use the first three groups, with an implicit fourth group of zeroes.
   The wave channel sounds one octave below its written part.
   Drums: K/k kick, S snare, P clap, h/H hats, O and o open hats, r rim. */
static const uint16_t melodies[8][8][16] = {
    { /* Iron Yard / Chain Reaction / D minor */
        { D4,  0,  0, D4,    0,  0, A4, F4,   D4,  0,  0, C4,    0,  0, D4,  0},
        {  0, D4,  0,  0,   F4,  0, G4,  0,  Ab4,  0, A4, G4,    0,  0, F4,  0},
        { D4,  0,  0, D4,    0,  0, A4, F4,   D4,  0,  0, C4,    0,  0, D5,  0},
        { C5,  0,  0, A4,   F4,  0, G4,  0,   A4,  0,  0,  0,    0,  0, C4,  0},
        { D4,  0,  0, F4,    0,  0, A4, G4,    0,  0, D5,  0,   C5,  0, A4,  0},
        {  0, G4, F4,  0,   D4,  0,  0,  0,   F4,  0,  0, A4,    0,  0, C5,  0},
        { D5,  0,  0, C5,   A4,  0,  0, G4,    0, F4,  0, G4,    0,  0,Ab4,  0},
        { A4,  0,  0,  0,    0, A4, G4, F4,   D4,  0,  0,  0,    0,  0, A4,  0}
    },
    { /* Heart Club / Sugar Rush / A major */
        {  0,  0, E5,  0,    0,Db5,  0, A4,    0, B4,  0,Db5,    0,  0,  0,  0},
        {  0,Fs5,  0,  0,   E5,  0,  0,Db5,    0, B4,  0, A4,    0,  0,Db5,  0},
        {  0,  0, D5,  0,    0,Fs5,  0, A4,    0, D5,  0,Fs5,    0,  0, A5,  0},
        {Ab5,  0,  0,  0,    0,  0, E5,  0,  Fs5,  0, E5,  0,   D5,  0,Db5,  0},
        {  0,  0, E5,  0,    0,Db5,  0, A4,    0, B4,  0,Db5,    0, E5,  0,  0},
        {  0,Fs5,  0,  0,   E5,  0,  0,Db5,    0, A5,  0,Ab5,    0,  0,Fs5,  0},
        { E5,  0,  0, D5,    0,  0,Db5,  0,    0, B4,  0, E4,    0,Ab4,  0, B4},
        { A4,  0,  0,  0,    0,  0,Db5,  0,    0, B4,  0,  0,    0,  0,  0, E4}
    },
    { /* Skyport / Slipstream / E minor */
        { E4, B4, E5, G5,   E5, B4,  0, E5,   D4, A4, D5,Fs5,   D5, A4,  0, D5},
        { C4, E4, G4, C5,   E5, G4, C5, G4,   D4,  0, B4,  0,   A4,  0, G4,  0},
        { E4, B4, E5, G5,   E5, B4,  0, E5,   G4, B4, E5, D5,  Fs5, A4,  0,Fs5},
        { G5,  0,  0,  0,  Fs5,  0, E5,  0,   D5,  0, B4,  0,    0, A4, G4,Fs4},
        { E4,  0, G4, B4,   E5,  0, G5,  0,   B5,  0,  0, A5,   G5,  0, E5,Fs5},
        { D5,  0,  0,Fs5,   A5,  0,Fs5, D5,   C5, E4, G4, C5,   E5,  0, C5,  0},
        { B4,  0, E5,  0,   G5, E5, B4, E5,    0, D5, A4,Fs5,    0, B4, D5,Fs5},
        { E5,  0, E5,  0,    0, E4, B4,  0,   G4,Fs4, E4, D4,   E4,  0,  0,  0}
    },
    { /* Moon Keep / Black Lace / C harmonic minor */
        { G4,  0, C5,  0,  Eb5,  0, G5,  0,    0,Eb5,  0, C5},
        { B4,  0, D5,  0,   F5,  0,Ab5,  0,    0, G5,  0, F5},
        {Eb5,  0,  0,  0,   C5,  0, G4,  0,    0,Eb4,  0, G4},
        { D4,  0,  0,  0,    0, G4, B4, D5,   G5,  0, F5,  0},
        { G4,  0, C5,Eb5,   G5,  0,  0,  0,  Eb5,  0, G5,  0},
        {Ab5,  0,  0,  0,   C5,  0,Eb5,  0,  Ab5,  0, G5,  0},
        { F5,  0, D5,  0,   B4,  0, G4,  0,   D4,  0, F4,  0},
        {Eb4,  0, C5,  0,   G4,  0,Eb4,  0,   D4,  0, B4,  0}
    },
    { /* Frost Fjord / Aurora Run / D major */
        { D4,  0,Fs4, A4,   D5,  0, A4,  0,    0,Fs4,  0, A4},
        { B4,  0,  0, D5,  Fs5,  0, D5,  0,   A4,  0,Fs4,  0},
        { G4,  0, B4, D5,   G5,  0,Fs5,  0,   D5,  0, B4,  0},
        { A4,  0,  0, E4,  Fs4,  0, A4,  0,   E4,  0,Fs4,  0},
        { D4,  0,Fs4, A4,   D5,  0,Fs5, E5,   D5,  0, A4,  0},
        { B4,  0,  0, D5,  Fs5,  0, A5, G5,  Fs5,  0, D5,  0},
        { G4,  0, B4, D5,   G5,  0,  0,Fs5,   E5,  0,  0, D5},
        {Db5,  0, E5,  0,   A4,  0,Fs4,  0,   E4,  0,  0, A4}
    },
    { /* Static City / Gridlock / F sharp minor */
        {Fs4,  0,  0,Fs5,    0,  0,Db5,  0,    0,Fs4,  0, A4,    0,  0,Db5,  0},
        { B4,  0,  0,Fs5,    0, E5,  0,  0,   B4,  0,  0,  0,    0, D5,  0, B4},
        {  0,  0,Fs4,  0,  Fs5,  0,  0, A4,    0,Db5,  0, E5,    0,Fs5,  0,  0},
        {  0,Ab5,  0,Fs5,    0,Fs5,  0, E5,  Db5,  0,  0,  0,    0, E5,  0,Db5},
        {Fs4,  0,  0,Fs5,    0,  0,Db5,  0,    0, A5,  0,Ab5,    0,  0,Fs5,  0},
        { B4,  0,  0, D5,    0,Fs5,  0,  0,   A5,  0,Fs5,  0,    0, E5,  0, D5},
        {  0,  0,Db5,  0,   E5,  0,  0, A4,    0, B4,  0, A4,    0,  0,Ab4,  0},
        {Db5,  0,  0, E5,    0,Db5,Fs5,  0,  Fs4,  0,  0,  0,    0,  0,Db5,  0}
    },
    { /* Sunset Bay / Mango Heat / G major */
        {  0, B4,  0, D5,    0, G5,  0,  0,    0, E5,  0, D5,    0, B4,  0, G4},
        {  0, A4,  0, C5,    0,  0, E5,  0,    0, G5,  0, E5,    0, D5,  0,  0},
        { D4,  0,  0, G4,    0, B4,  0, D5,    0,  0,Fs5,  0,    0, E5,  0, D5},
        {  0, C5,  0, A4,    0,  0,Fs4,  0,    0, A4,  0,  0,   D4, E4,Fs4,  0},
        {  0, G4,  0, B4,    0, D5,  0,  0,    0, G5,  0,Fs5,    0, E5,  0, D5},
        {  0, E5,  0, G5,    0,  0, A5,  0,    0, G5,  0, E5,    0, C5,  0,  0},
        { B4,  0,  0, A4,    0, G4,  0, B4,    0,  0, D5,  0,    0,Fs4,  0, A4},
        {  0, G4,  0,  0,    0, B4,  0,  0,    0, A4,  0,Fs4,   G4,  0,  0,  0}
    },
    { /* Crown Hall / Final Decree / B flat minor */
        {Bb4,  0,  0,Bb4,    0,Db5,  0, F5,  Bb5,  0,  0,Ab5,    0, F5,  0,Db5},
        {Eb5,  0,  0,Eb5,    0,Ab5,  0, C5,   G5,  0,  0,  0,    0,Eb5,  0, C5},
        {Db5,  0,  0,Db5,    0, F5,  0,Ab5,  Bb5,  0,  0,Ab5,    0, F5,  0,Db5},
        { A4,  0,  0,  0,    0,Bb4,  0, C5,   F5,  0,  0,  0,   F4,  0, F4,  0},
        {Bb4,  0,  0,Db5,    0, F5,  0,Bb5,    0,  0,  0,  0,    0,Ab5,  0, F5},
        {Fs4,  0,  0,Bb4,    0,Db5,  0,Fs5,  Ab5,  0,Fs5,  0,    0, F5,  0,Eb5},
        {Db5,  0,  0, F5,    0,Ab5,  0,Bb5,    0, A4,  0, C5,    0, F5,  0, A4},
        {Bb4,  0, F4,  0,  Bb4,  0,Db5,  0,  Bb5,  0,  0,  0,    0,  0, F4, F4}
    }
};

static const uint16_t grooves[8][4][16] = {
    { /* Iron Yard / Chain Reaction / D minor */
        { D3,  0, D3,  0,   D3,  0,  0, D4,    0,  0, A3, C3,   D3,  0, D3,  0},
        { C3,  0, C3,  0,   C3,  0,  0, G3,    0,Bb3, C3,  0,    0,  0, A3,  0},
        {Bb3,  0,Bb3,  0,    0, F3,  0,  0,  Bb3,Bb3,  0, C3,    0, D3,  0,  0},
        { A3,  0, A3,  0,   A3,  0,  0, E3,    0, A3, C4,  0,  Db4,  0, A3,  0}
    },
    { /* Heart Club / Sugar Rush / A major */
        { A3,  0, A4,  0,   E3,  0, A4,  0,   A3,  0, A4,  0,   E3,  0,Ab3,  0},
        {Fs3,  0,Fs4,  0,  Db3,  0,Fs4,  0,  Fs3,  0,Fs4,  0,   E3,  0,Fs3,  0},
        { D3,  0, D4,  0,   A3,  0, D4,  0,   D3,  0, D4,  0,   E3,  0,Fs3,  0},
        { E3,  0, E4,  0,   B3,  0, E4,  0,   E3,  0, B3,  0,  Ab3,  0, B3,  0}
    },
    { /* Skyport / Slipstream / E minor */
        { E3,  0, E3, B3,   E3,  0, E3, B3,   D3,  0, D3, A3,   D3,  0, D3, A3},
        { C3,  0, C3, G3,   C3,  0, C3, G3,   D3,  0, D3, A3,   D3,  0, A3, B3},
        { E3,  0, E3, B3,   E3,  0, E3, B3,   G3,  0, G3, D3,   D3,  0, D3, A3},
        { C3,  0, C3, G3,   D3,  0, D3, A3,   E3,  0, B3,  0,   E3,  0, B3,  0}
    },
    { /* Moon Keep / Black Lace / C harmonic minor */
        { C3,  0,  0,  0,   G3,  0, C4,  0,   G3,  0, C4,  0},
        { G3,  0,  0,  0,   B3,  0, D4,  0,   B3,  0, D4,  0},
        {Ab3,  0,  0,  0,  Eb3,  0, C4,  0,  Eb3,  0, C4,  0},
        { G3,  0,  0,  0,   D3,  0, B3,  0,   D3,  0, B3,  0}
    },
    { /* Frost Fjord / Aurora Run / D major */
        { D3,  0,  0, A3,    0,  0, D4,  0,    0, A3,  0,  0},
        { B3,  0,  0,Fs3,    0,  0, B4,  0,    0,Fs3,  0,  0},
        { G3,  0,  0, D3,    0,  0, G4,  0,    0, D3,  0,  0},
        { A3,  0,  0, E3,    0,  0, A4,  0,    0, E3,  0,  0}
    },
    { /* Static City / Gridlock / F sharp minor */
        {Fs3,  0,Fs3,  0,    0,Fs4,  0,Fs3,    0,Fs3,  0,Db3,    0,  0,Fs4,  0},
        { B3,  0, B3,  0,    0, B4,  0, B3,    0, B3,  0,Fs3,    0,  0, D4,  0},
        { A3,  0, A3,  0,    0, A4,  0, A3,    0, A3,  0, E3,    0,  0, A4,  0},
        {Db3,  0,Db3,  0,    0,Db4,  0,Db3,    0,Db3,  0,Ab3,    0,  0,Db4,  0}
    },
    { /* Sunset Bay / Mango Heat / G major */
        { G3,  0,  0, D3,    0,  0, G3,  0,    0, D3,  0,  0,   G3,  0,  0, B3},
        { C3,  0,  0, G3,    0,  0, C3,  0,    0, G3,  0,  0,   C3,  0,  0, E3},
        { G3,  0,  0, D3,    0,  0, G3,  0,    0, D3,  0,  0,   E3,  0,  0, B3},
        { A3,  0,  0, E3,    0,  0, A3,  0,    0, D3,  0,  0,   A3,  0,  0, D3}
    },
    { /* Crown Hall / Final Decree / B flat minor */
        {Bb3,  0, F3,Bb3,  Bb4,  0,  0, F3,  Bb3,  0, F3,  0,  Bb4,  0, F3,  0},
        {Ab3,  0,Eb3,Ab3,  Ab4,  0,  0,Eb3,  Ab3,  0,Eb3,  0,  Ab4,  0,Eb3,  0},
        {Fs3,  0,Db3,Fs3,  Fs4,  0,  0,Db3,  Fs3,  0,Db3,  0,  Fs4,  0,Db3,  0},
        { F3,  0, C3, F3,   F4,  0,  0, C3,   F3,  0, C3,  0,   A3,  0, C3,  0}
    }
};

static const char kits[8][2][17] = {
    {"K..kS.k.K.K.S..o","K.K.S.H.K.k.Sroo"},
    {"K.O.P.O.K.O.P.Oh","K.OhP.H.K.O.PPPh"},
    {"KHhHSHhHKHKHSHhH","KHkHSHKHkHhSSrrr"},
    {"K..hP.H.P.H.","K.khP.HhPrro"},
    {"K.HH.HSh.H.H","K.Hk.HSH.rro"},
    {"K.hKS.h..KhKS.H.","K.HKP.hk.KHhPrrH"},
    {"K.hk.HrhK.hK.rhH","K.rk.HrHK.Ph.rrH"},
    {"K..kS.HHK.K.S.hr","K.kkS.HHKrrrSSSO"}
};

/* Two subdivisions per groove, lead pulse shape / response, envelope,
   bass gate length. Alternate subdivisions supply swing without division. */
struct instrument {
    uint8_t even, odd, lead, reply, env, gate;
};
static const struct instrument band[8] = {
    {8,8,0x80,0xc0,0x71,202}, /* Chain Reaction, 112 bpm */
    {7,7,0x40,0x80,0x62,220}, /* Sugar Rush, 128 bpm */
    {6,5,0x00,0x40,0x61,224}, /* Slipstream, 163 bpm */
    {6,6,0xc0,0x00,0x63,196}, /* Black Lace, 149 bpm, 3/4 */
    {6,6,0x00,0x80,0x53,190}, /* Aurora Run, 99 dotted beats/min, 6/8 */
    {7,6,0x80,0x00,0x61,231}, /* Gridlock, 138 bpm */
    {8,7,0x40,0x00,0x62,212}, /* Mango Heat, 120 bpm */
    {6,6,0x80,0x40,0x72,198}  /* Final Decree, 149 bpm */
};

/* 32 four-bit samples per instrument. From clipped industrial bass through
   round pop, saw, organ, bell, stepped synth, hollow drum and brass. */
static const uint8_t waves[8][16] = {
    {0x8c,0xfe,0xdc,0xba,0xfe,0xdc,0xba,0x98,0x73,0x01,0x23,0x45,0x01,0x23,0x45,0x67},
    {0x8b,0xde,0xff,0xee,0xcc,0xbb,0xba,0x98,0x74,0x21,0x00,0x11,0x33,0x44,0x45,0x67},
    {0xff,0xed,0xdc,0xcb,0xba,0xa9,0x98,0x87,0x76,0x65,0x54,0x43,0x32,0x21,0x10,0x00},
    {0x8d,0xfe,0xb9,0x9b,0xdd,0xb9,0x8a,0xa9,0x72,0x01,0x46,0x64,0x22,0x46,0x75,0x56},
    {0x8b,0xcd,0xcc,0xef,0xed,0xcd,0xcb,0x98,0x74,0x32,0x33,0x10,0x12,0x32,0x34,0x67},
    {0xff,0xff,0xcc,0xcc,0x88,0x88,0xcc,0xcc,0x00,0x00,0x33,0x33,0x77,0x77,0x33,0x33},
    {0x8e,0xff,0xed,0xba,0x99,0x9a,0xab,0xa9,0x71,0x00,0x12,0x45,0x66,0x65,0x54,0x56},
    {0xbe,0xff,0xfe,0xcb,0x98,0x9b,0xcd,0xcb,0x41,0x00,0x01,0x34,0x67,0x64,0x32,0x34}
};
