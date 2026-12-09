// Вказівник на функцію: callback у C
#include <stdio.h>

typedef void (*ButtonHandler)(int button, void *context);

static ButtonHandler saved_handler = NULL;
static void *saved_context = NULL;

void button_on_press(ButtonHandler handler, void *context) {
    saved_handler = handler;
    saved_context = context;
}

void simulate_press(int button) {
    if (saved_handler != NULL) saved_handler(button, saved_context);
}

void count_press(int button, void *context) {
    int *counter = context;       // context замінює захоплення змінних у closure
    (*counter)++;
    printf("button %d, presses: %d\n", button, *counter);
}

int main(void) {
    int counter = 0;
    button_on_press(count_press, &counter);
    simulate_press(3);
    simulate_press(3);
    return 0;
}
