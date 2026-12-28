firmware.elf: main.c startup.c stm32.ld
	arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -O1 -g -Wall -Wextra -nostartfiles --specs=nano.specs -T stm32.ld main.c startup.c -o $@
