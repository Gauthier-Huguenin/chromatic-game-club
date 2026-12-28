#ifndef RR_TEST_SYSTEM_H
#define RR_TEST_SYSTEM_H
#include <gbdk/platform.h>

/* Only the mapper and its visible window are simulated. The engine's SRAM
   code sees one fixed address even while the selected backing bank changes. */
extern volatile uint8_t _current_ram_bank;
void mock_enable_ram(void);
void mock_switch_ram(uint8_t bank, uint8_t mask);
volatile uint8_t *mock_window(void);
#define ENABLE_RAM_MBC5 mock_enable_ram()
#define SWITCH_RAM_BANK(bank, mask) mock_switch_ram((bank), (mask))
#define RAM_BANKS_AND_FLAGS 0xffu
#define RAM_BANKS_ONLY 0x0fu
#define RR_TEST_SRAM mock_window()
#endif
