// Native CGB graphics streaming. The fixed bank stays mapped while reading
// art across the cartridge. Both tilemaps are complete before a page is shown.
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include <string.h>
#include "riot_video.h"

uint16_t rr_screen_pal[32];
uint8_t rr_loading;

void rr_enemy_pixels(uint8_t bank,const uint8_t *p,uint8_t page,uint8_t wear) NONBANKED {
    uint8_t save=CURRENT_BANK;
    uint8_t *map=page?(uint8_t *)0x9c00:(uint8_t *)0x9800;
    uint8_t count;
    uint16_t bytes;
    SWITCH_ROM(bank);
    if(rr_loading)memcpy(rr_screen_pal,p,64);
    p+=64;
    VBK_REG=page;
    count=*p++;
    bytes=(uint16_t)count<<4;
    if(count)set_tile_data(0,count,p,0x88);
    p+=bytes;
    p+=((const uint16_t *)p)[wear];
    count=*p++;
    if(count) {
        set_tile_data((uint8_t)(bytes>>4),count,p,0x88);
        p+=((uint16_t)count)<<4;
    }
    VBK_REG=0;
    set_tiles(4,2,12,12,map,p);
    VBK_REG=1;
    set_tiles(4,2,12,12,map,p+(page?288:144));
    VBK_REG=0;
    SWITCH_ROM(save);
}

void rr_ace_pixels(uint8_t bank,const uint8_t *p,uint8_t page) NONBANKED {
    uint8_t save=CURRENT_BANK;
    uint8_t n;
    SWITCH_ROM(bank);
    n=*p++;
    if(rr_loading)set_sprite_palette(0,n,(const palette_color_t *)p);
    p+=n<<3;
    n=*p++;
    VBK_REG=page;
    if(n)set_sprite_data(0,n,p);
    VBK_REG=0;
    p+=((uint16_t)n)<<4;
    DISABLE_OAM_DMA;
    memcpy(shadow_OAM,page?p+160:p,160);
    ENABLE_OAM_DMA;
    SWITCH_ROM(save);
}
