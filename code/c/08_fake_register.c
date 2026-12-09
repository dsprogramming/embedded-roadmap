// Регістри без заліза: звичайні змінні замість справжніх адрес
#include <stdint.h>
#include <stdio.h>

typedef struct {
    volatile uint32_t MODE;       // 1 = вихід, 0 = вхід (по одному біту на ніжку)
    volatile uint32_t IN;         // що зараз на ніжках
    volatile uint32_t OUT;        // що ми подаємо на ніжки
} GPIO_Type;

static GPIO_Type fake_port;       // на справжньому чипі тут фіксована адреса:
#define GPIOA (&fake_port)        // #define GPIOA ((GPIO_Type *)0x40020000)

void gpio_output(GPIO_Type *port, int pin)  { port->MODE |=  (1u << pin); }
void gpio_high(GPIO_Type *port, int pin)    { port->OUT  |=  (1u << pin); }
void gpio_low(GPIO_Type *port, int pin)     { port->OUT  &= ~(1u << pin); }
void gpio_toggle(GPIO_Type *port, int pin)  { port->OUT  ^=  (1u << pin); }
int  gpio_read(GPIO_Type *port, int pin)    { return (port->IN >> pin) & 1u; }

int main(void) {
    gpio_output(GPIOA, 5);
    gpio_high(GPIOA, 5);
    printf("MODE = 0x%08X, OUT = 0x%08X\n", (unsigned)GPIOA->MODE, (unsigned)GPIOA->OUT);

    gpio_toggle(GPIOA, 5);
    printf("after toggle OUT = 0x%08X\n", (unsigned)GPIOA->OUT);

    GPIOA->IN = 0x4;              // ніби хтось подав напругу на ніжку 2
    printf("pin 2 = %d, pin 3 = %d\n", gpio_read(GPIOA, 2), gpio_read(GPIOA, 3));
    return 0;
}
