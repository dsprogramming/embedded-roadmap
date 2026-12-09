// Масиви: арифметика вказівників, довжина, перевертання буфера
#include <stdint.h>
#include <stdio.h>

int sum(const int *items, size_t count) {
    int total = 0;
    for (size_t i = 0; i < count; i++) {
        total += items[i];        // те саме, що *(items + i)
    }
    return total;
}

void reverse(uint8_t *buf, size_t len) {
    if (buf == NULL || len < 2) return;
    uint8_t *left = buf;
    uint8_t *right = buf + len - 1;
    while (left < right) {
        uint8_t tmp = *left;
        *left = *right;
        *right = tmp;
        left++;
        right--;
    }
}

int main(void) {
    int a[4] = {10, 20, 30, 40};
    int *p = a;                   // адреса першого елемента

    printf("*p = %d, *(p + 1) = %d, p[2] = %d\n", *p, *(p + 1), p[2]);
    printf("step in bytes: %d\n", (int)((uint8_t *)(p + 1) - (uint8_t *)p));

    size_t count = sizeof(a) / sizeof(a[0]);   // працює лише там, де a оголошено
    printf("count = %zu, sum = %d\n", count, sum(a, count));

    uint8_t buf[] = {1, 2, 3, 4, 5};
    reverse(buf, sizeof(buf));
    for (size_t i = 0; i < sizeof(buf); i++) printf("%d ", buf[i]);
    printf("\n");
    return 0;
}
