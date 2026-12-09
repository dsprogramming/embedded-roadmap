// Чому CRC краща за просту суму
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

uint8_t checksum_xor(const uint8_t *data, size_t len) {
    uint8_t sum = 0;
    for (size_t i = 0; i < len; i++) sum ^= data[i];
    return sum;
}

uint8_t crc8(const uint8_t *data, size_t len) {   // поліном 0x07
    uint8_t crc = 0;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int bit = 0; bit < 8; bit++) {
            crc = (crc & 0x80) ? (uint8_t)((crc << 1) ^ 0x07) : (uint8_t)(crc << 1);
        }
    }
    return crc;
}

int main(void) {
    const uint8_t good[]    = {0x01, 0x02, 0x03};
    const uint8_t swapped[] = {0x02, 0x01, 0x03};   // два байти переставлено
    printf("xor: %02X and %02X\n", checksum_xor(good, 3), checksum_xor(swapped, 3));
    printf("crc: %02X and %02X\n", crc8(good, 3), crc8(swapped, 3));
    return 0;
}
