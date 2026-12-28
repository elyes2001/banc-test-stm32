#include <stdint.h>
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack;
int main(void);
void Reset_Handler(void)
{
    uint32_t *s = &_sidata, *d;
    for (d = &_sdata; d < &_edata; ) { *d++ = *s++; }
    for (d = &_sbss; d < &_ebss; ) { *d++ = 0U; }
    (void)main();
    for (;;) { }
}
__attribute__((section(".isr_vector"), used))
static void (* const vecteurs[])(void) = { (void (*)(void))&_estack, Reset_Handler };
