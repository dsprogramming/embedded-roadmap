// static, стек, купа: хто скільки живе
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int next_id(void) {
    static int counter = 0;       // живе весь час, ініціалізується один раз
    counter++;
    return counter;
}

char *copy_text(const char *text) {
    char *copy = malloc(strlen(text) + 1);   // +1 для завершального нуля
    if (copy == NULL) return NULL;           // malloc може не дати пам'ять
    strcpy(copy, text);
    return copy;                             // звільнити має той, хто викликав
}

int main(void) {
    int first = next_id();
    int second = next_id();
    int third = next_id();
    printf("%d %d %d\n", first, second, third);

    char *name = copy_text("sensor");
    if (name != NULL) {
        printf("%s, %zu chars\n", name, strlen(name));
        free(name);
        name = NULL;              // захист від випадкового повторного використання
    }
    return 0;
}
