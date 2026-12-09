// Кільцевий буфер: переривання кладе байти, головний цикл забирає
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define SIZE 8                    // одна комірка завжди порожня, тож місця на 7

static volatile uint8_t data[SIZE];
static volatile uint8_t head = 0; // куди писати
static volatile uint8_t tail = 0; // звідки читати

bool ring_put(uint8_t byte) {     // викликає обробник переривання
    uint8_t next = (uint8_t)((head + 1) % SIZE);
    if (next == tail) return false;          // повний, байт втрачено
    data[head] = byte;
    head = next;
    return true;
}

bool ring_get(uint8_t *byte) {    // викликає головний цикл
    if (head == tail) return false;          // порожній
    *byte = data[tail];
    tail = (uint8_t)((tail + 1) % SIZE);
    return true;
}

int main(void) {
    int stored = 0;
    for (int i = 0; i < 10; i++) stored += ring_put((uint8_t)('A' + i));
    printf("stored %d of 10\n", stored);

    uint8_t byte;
    while (ring_get(&byte)) printf("%c ", byte);
    printf("\n");
    return 0;
}
