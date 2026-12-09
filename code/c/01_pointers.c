// Вказівники: адреса, розіменування, зміна змінної через функцію
#include <stdio.h>

void add_ten_wrong(int value) {   // отримує КОПІЮ
    value += 10;
}

void add_ten(int *value) {        // отримує АДРЕСУ
    *value += 10;
}

void swap(int *a, int *b) {
    int tmp = *a;
    *a = *b;
    *b = tmp;
}

int main(void) {
    int x = 10;
    int *p = &x;                  // p зберігає адресу x

    printf("x = %d, *p = %d\n", x, *p);

    *p = 20;                      // записали за адресою
    printf("after *p = 20: x = %d\n", x);

    add_ten_wrong(x);
    printf("after add_ten_wrong: x = %d\n", x);

    add_ten(&x);
    printf("after add_ten: x = %d\n", x);

    int a = 1, b = 2;
    swap(&a, &b);
    printf("after swap: a = %d, b = %d\n", a, b);
    return 0;
}
