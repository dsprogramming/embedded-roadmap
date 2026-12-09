// Біти: увімкнути, вимкнути, перемкнути, перевірити, виділити поле
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>

#define BIT(n) (1u << (n))

void print_bits(const char *label, uint8_t value) {
    printf("%-10s", label);
    for (int i = 7; i >= 0; i--) {
        printf("%d", (value >> i) & 1);
        if (i == 4) printf(" ");
    }
    printf("  0x%02X\n", value);
}

int count_bits(uint8_t value) {
    int count = 0;
    while (value) {
        count += value & 1u;
        value >>= 1;
    }
    return count;
}

int main(void) {
    uint8_t reg = 0x81;
    print_bits("start", reg);

    reg |= BIT(5);
    print_bits("set 5", reg);

    reg &= (uint8_t)~BIT(0);
    print_bits("clear 0", reg);

    reg ^= BIT(7);
    print_bits("toggle 7", reg);

    printf("bit 5 is %s\n", (reg & BIT(5)) ? "on" : "off");

    // байт статусу датчика: біт 0 готовність, біти 1-3 режим, біт 7 помилка
    uint8_t status = 0xB5;
    print_bits("status", status);
    bool ready = status & BIT(0);
    uint8_t mode = (status >> 1) & 0x07;
    bool error = status & BIT(7);
    printf("ready=%d mode=%d error=%d\n", ready, mode, error);

    // записати режим 5, не зачепивши решту
    status = (uint8_t)((status & ~(0x07u << 1)) | (5u << 1));
    print_bits("mode = 5", status);

    printf("ones in 0xB5: %d\n", count_bits(0xB5));
    return 0;
}
