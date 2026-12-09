// Розбір пакета [0xAA][len][data...][xor] по одному байту
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define START   0xAA
#define MAX_LEN 16

typedef enum { WAIT_START, WAIT_LEN, READ_DATA, CHECK_SUM } State;

typedef struct {
    State   state;
    uint8_t len;
    uint8_t pos;
    uint8_t sum;
    uint8_t data[MAX_LEN];
} Parser;

// повертає true, коли пакет зібрано повністю і він не пошкоджений
bool parser_feed(Parser *p, uint8_t byte) {
    switch (p->state) {
    case WAIT_START:
        if (byte == START) p->state = WAIT_LEN;
        break;
    case WAIT_LEN:
        if (byte == 0 || byte > MAX_LEN) {   // довжині з лінії не віримо
            p->state = WAIT_START;
            break;
        }
        p->len = byte;
        p->pos = 0;
        p->sum = 0;
        p->state = READ_DATA;
        break;
    case READ_DATA:
        p->data[p->pos++] = byte;
        p->sum ^= byte;
        if (p->pos == p->len) p->state = CHECK_SUM;
        break;
    case CHECK_SUM:
        p->state = WAIT_START;
        return byte == p->sum;
    }
    return false;
}

int main(void) {
    Parser parser = {0};
    const uint8_t stream[] = {
        0x00, 0x17,                          // сміття на лінії
        0xAA, 0x03, 0x01, 0x02, 0x03, 0x00,  // правильний пакет
        0xAA, 0x02, 0x10, 0x20, 0x31,        // пошкоджений: сума має бути 0x30
        0xAA, 0xFF,                          // неможлива довжина
        0xAA, 0x01, 0x42, 0x42               // знову правильний
    };

    for (size_t i = 0; i < sizeof(stream); i++) {
        if (parser_feed(&parser, stream[i])) {
            printf("packet, %d bytes:", parser.len);
            for (int j = 0; j < parser.len; j++) printf(" %02X", parser.data[j]);
            printf("\n");
        }
    }
    return 0;
}
