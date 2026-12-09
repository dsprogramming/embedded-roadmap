// Розміри типів, переповнення, знак, порядок байтів
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t small = 255;
    small++;
    printf("255 + 1 in uint8_t = %d\n", small);

    // датчик надіслав старший байт першим (big-endian)
    uint8_t hi = 0x12, lo = 0x34;
    uint16_t value = (uint16_t)((hi << 8) | lo);
    printf("0x12 0x34 -> 0x%04X = %d\n", value, value);

    // ті самі два байти, але число зі знаком
    hi = 0xFF; lo = 0x38;
    uint16_t as_unsigned = (uint16_t)((hi << 8) | lo);
    int16_t  as_signed   = (int16_t)((hi << 8) | lo);
    printf("0xFF 0x38 -> unsigned %u, signed %d\n", as_unsigned, as_signed);

    // як число 0x12345678 лежить у пам'яті
    uint32_t number = 0x12345678;
    uint8_t bytes[4];
    memcpy(bytes, &number, 4);
    printf("in memory: %02X %02X %02X %02X\n", bytes[0], bytes[1], bytes[2], bytes[3]);

    // таймер, що переповнився: різниця беззнакових усе одно правильна
    uint32_t start = 0xFFFFFFF0u;
    uint32_t now   = 0x00000010u;
    printf("elapsed = %u\n", now - start);
    return 0;
}
