#ifndef TEST_GBDK_PLATFORM_H
#define TEST_GBDK_PLATFORM_H
#include <stdint.h>
#define BANKED
#define J_A 0x10u
#define J_B 0x20u
#define set_vram_byte(ptr,n) (*(ptr)=(n))
extern volatile uint8_t VBK_REG;
#endif
