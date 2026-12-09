// Кінцевий автомат і неблокувальний цикл: світлофор без delay
#include <stdint.h>
#include <stdio.h>

typedef enum { RED, GREEN, YELLOW } Light;

static const char *names[] = {"RED", "GREEN", "YELLOW"};
static const uint32_t duration[] = {3000, 2000, 1000};

typedef struct {
    Light light;
    uint32_t since;
} Traffic;

void traffic_update(Traffic *t, uint32_t now) {
    if (now - t->since < duration[t->light]) return;   // ще рано
    switch (t->light) {
    case RED:    t->light = GREEN;  break;
    case GREEN:  t->light = YELLOW; break;
    case YELLOW: t->light = RED;    break;
    }
    t->since = now;
    printf("%5u ms: %s\n", (unsigned)now, names[t->light]);
}

int main(void) {
    Traffic t = {RED, 0};
    for (uint32_t now = 0; now <= 9000; now += 10) {   // імітація loop()
        traffic_update(&t, now);
        // тут можна опитувати кнопки, датчики, радіо
    }
    return 0;
}
