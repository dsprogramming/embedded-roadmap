// Структури: вирівнювання, доступ через вказівник
#include <stdint.h>
#include <stdio.h>

struct Wasteful { uint8_t a; uint32_t b; uint8_t c; };
struct Compact  { uint32_t b; uint8_t a; uint8_t c; };

typedef struct {
    int16_t x;
    int16_t y;
    int16_t z;
} Vector;

void scale(Vector *v, int16_t factor) {
    v->x *= factor;               // v->x це скорочення для (*v).x
    v->y *= factor;
    v->z *= factor;
}

int main(void) {
    printf("Wasteful: %zu bytes\n", sizeof(struct Wasteful));
    printf("Compact:  %zu bytes\n", sizeof(struct Compact));

    Vector v = {1, 2, 3};
    scale(&v, 10);
    printf("%d %d %d\n", v.x, v.y, v.z);
    return 0;
}
