all:
	arm-none-eabi-gcc -Wall -Wpedantic -std=c11 -ffreestanding -nostdlib -mthumb -march=armv7-m -O3 -Wl,-Tlinker.ld -Wl,-estart example.c -o binary.elf
