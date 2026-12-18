# 2. Біти, числа, регістри

**Навіщо:** уся робота із залізом зводиться до зміни окремих бітів за певними адресами. Досвід з асемблером тут стане в пригоді.

## Терміни

| Термін | Що це | Аналог |
|---|---|---|
| **Біт** | 0 або 1 | `Bool` |
| **Байт** | 8 бітів, числа 0…255 | `UInt8` |
| **Hex** | запис числа за основою 16, одна цифра це рівно 4 біти | `0xFF` у кольорах |
| **Маска** (mask) | число, яке показує, які біти нас цікавлять | `OptionSet` |
| **Регістр процесора** | комірка всередині CPU | `AX`, `BX` в асемблері x86 |
| **Регістр периферії** | адреса, за якою керують залізом | відеопам'ять у MS-DOS |
| **MSB / LSB** | старший / молодший біт або байт | перша й остання цифра числа |
| **Endianness** | порядок байтів числа в пам'яті | `.bigEndian`, `.littleEndian` |

## 2.1. Типи з точним розміром

У C розмір `int` залежить від процесора: на старих 8-бітних Arduino це 2 байти, на ESP32 і STM32 4. Тому в embedded пишуть розмір явно (`#include <stdint.h>`):

| C | Swift | Діапазон |
|---|---|---|
| `uint8_t` | `UInt8` | 0 … 255 |
| `int8_t` | `Int8` | −128 … 127 |
| `uint16_t` | `UInt16` | 0 … 65 535 |
| `int16_t` | `Int16` | −32 768 … 32 767 |
| `uint32_t` | `UInt32` | 0 … 4 294 967 295 |

**Переповнення.** Swift зупинить програму, C тихо почне з нуля:

```swift
var x: UInt8 = 255
x += 1      // крах
x &+= 1     // 0, ось це поводиться як C
```

```c
uint8_t x = 255;
x++;        // 0, жодного попередження
```

Для беззнакових типів таке переповнення дозволене й передбачуване. Для знакових `int` це **undefined behavior**.

## 2.2. Шістнадцяткові числа

Одна hex-цифра це чотири біти. Досить пам'ятати ваги **8 4 2 1**.

```
0xB5
  B = 11 = 8 + 2 + 1 = 1011
  5      = 4 + 1     = 0101
0xB5 = 1011 0101
```

Корисні значення: `0xFF` усі вісім бітів увімкнені, `0x0F` молодші чотири, `0x80` лише біт 7, `0x01` лише біт 0.

## 2.3. Чотири операції, які треба знати напам'ять

```c
reg |=  (1u << n);        // увімкнути біт n
reg &= ~(1u << n);        // вимкнути біт n
reg ^=  (1u << n);        // перемкнути біт n
if (reg & (1u << n)) { }  // перевірити біт n
```

`1u << 5` означає «одиниця, зсунута на 5 місць»: `0010 0000`. Це і є маска.

![Маски](images/05-bit-masks.png)

**Чому не просто `reg = 0x20`?** Бо решта бітів керує іншими ніжками. Таким записом ти їх усі вимкнеш. Це типова помилка новачка.

**У Swift це знайомий `OptionSet`:**

| Swift | C |
|---|---|
| `flags.insert(.ready)` | `flags \|= READY;` |
| `flags.remove(.ready)` | `flags &= ~READY;` |
| `flags.formSymmetricDifference(.ready)` | `flags ^= READY;` |
| `flags.contains(.ready)` | `flags & READY` |

```swift
struct Status: OptionSet {
    let rawValue: UInt8
    static let ready = Status(rawValue: 1 << 0)
    static let error = Status(rawValue: 1 << 7)
}
```

В Objective-C те саме: `UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight`.

## 2.4. Поле з кількох бітів

Датчики економлять місце й кладуть кілька значень в один байт.

![Байт статусу](images/06-status-byte.png)

**Прочитати поле:** зсунь його до нульової позиції та обріж зайве.

```c
uint8_t mode = (status >> 1) & 0x07;   // 0x07 = 0000 0111, три біти
```

**Записати поле:** спочатку очисть його, потім додай нове значення.

```c
status = (status & ~(0x07u << 1)) | (5u << 1);
```

Програма [`code/c/06_bits.c`](../code/c/06_bits.c):

```c
// Біти: увімкнути, вимкнути, перемкнути, перевірити, виділити поле
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>

#define BIT(n) (1u << (n))

void print_bits(const char *label, uint8_t value) {
    printf("%-10s", label);
    for (int i = 7; i >= 0; i--) {
        printf("%d", (value >> i) & 1);
        if (i == 4) printf(" ");
    }
    printf("  0x%02X\n", value);
}

int count_bits(uint8_t value) {
    int count = 0;
    while (value) {
        count += value & 1u;
        value >>= 1;
    }
    return count;
}

int main(void) {
    uint8_t reg = 0x81;
    print_bits("start", reg);

    reg |= BIT(5);
    print_bits("set 5", reg);

    reg &= (uint8_t)~BIT(0);
    print_bits("clear 0", reg);

    reg ^= BIT(7);
    print_bits("toggle 7", reg);

    printf("bit 5 is %s\n", (reg & BIT(5)) ? "on" : "off");

    // байт статусу датчика: біт 0 готовність, біти 1-3 режим, біт 7 помилка
    uint8_t status = 0xB5;
    print_bits("status", status);
    bool ready = status & BIT(0);
    uint8_t mode = (status >> 1) & 0x07;
    bool error = status & BIT(7);
    printf("ready=%d mode=%d error=%d\n", ready, mode, error);

    // записати режим 5, не зачепивши решту
    status = (uint8_t)((status & ~(0x07u << 1)) | (5u << 1));
    print_bits("mode = 5", status);

    printf("ones in 0xB5: %d\n", count_bits(0xB5));
    return 0;
}
```

```text
start     1000 0001  0x81
set 5     1010 0001  0xA1
clear 0   1010 0000  0xA0
toggle 7  0010 0000  0x20
bit 5 is on
status    1011 0101  0xB5
ready=1 mode=2 error=1
mode = 5  1011 1011  0xBB
ones in 0xB5: 5
```

## 2.5. Збираємо число з байтів

Датчик передає температуру двома байтами. Їх треба скласти.

```c
uint16_t value = (uint16_t)((hi << 8) | lo);
// hi = 0x12           0x12 << 8 = 0x1200
// lo = 0x34           0x1200 | 0x34 = 0x1234
```

```swift
let value = UInt16(hi) << 8 | UInt16(lo)
let signed = Int16(bitPattern: value)
```

**Знак.** Від'ємні числа зберігають у **доповняльному коді** (two's complement): старший біт 1 означає мінус. Ті самі байти `0xFF 0x38` це 65336 без знаку або −200 зі знаком. Якщо датчик на морозі раптом показує 6500 градусів, найімовірніше, забули `int16_t`.

### Порядок байтів

![Endianness](images/07-endianness.png)

- **Little-endian:** молодший байт перший. Так працюють ESP32, STM32, x86 та iPhone.
- **Big-endian:** старший байт перший. Так передають дані мережеві протоколи та багато датчиків, зокрема MPU6050.

Правило: порядок дивись у документації, а число збирай зсувами, як вище. Такий код правильний на будь-якому процесорі.

Програма [`code/c/07_numbers.c`](../code/c/07_numbers.c):

```c
// Розміри типів, переповнення, знак, порядок байтів
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t small = 255;
    small++;
    printf("255 + 1 in uint8_t = %d\n", small);

    // датчик надіслав старший байт першим (big-endian)
    uint8_t hi = 0x12, lo = 0x34;
    uint16_t value = (uint16_t)((hi << 8) | lo);
    printf("0x12 0x34 -> 0x%04X = %d\n", value, value);

    // ті самі два байти, але число зі знаком
    hi = 0xFF; lo = 0x38;
    uint16_t as_unsigned = (uint16_t)((hi << 8) | lo);
    int16_t  as_signed   = (int16_t)((hi << 8) | lo);
    printf("0xFF 0x38 -> unsigned %u, signed %d\n", as_unsigned, as_signed);

    // як число 0x12345678 лежить у пам'яті
    uint32_t number = 0x12345678;
    uint8_t bytes[4];
    memcpy(bytes, &number, 4);
    printf("in memory: %02X %02X %02X %02X\n", bytes[0], bytes[1], bytes[2], bytes[3]);

    // таймер, що переповнився: різниця беззнакових усе одно правильна
    uint32_t start = 0xFFFFFFF0u;
    uint32_t now   = 0x00000010u;
    printf("elapsed = %u\n", now - start);
    return 0;
}
```

```text
255 + 1 in uint8_t = 0
0x12 0x34 -> 0x1234 = 4660
0xFF 0x38 -> unsigned 65336, signed -200
in memory: 78 56 34 12
elapsed = 32
```

Останній рядок показує важливий трюк. Лічильник мілісекунд переповнився, але `now - start` усе одно дає правильні 32. Тому час порівнюють так: `now - start >= interval`, а **не** `now >= start + interval`.

## 2.6. Регістри периферії

**Аналогія з MS-DOS:** запис байта за адресою `0xA0000` у графічному режимі виводив піксель на екран. Мікроконтролер працює так само.

![Memory-mapped I/O](images/08-memory-mapped-io.png)

Це називається **memory-mapped I/O**: частина адрес веде не в пам'ять, а до пристроїв.

Ось повна програма, яка блимає світлодіодом на платі з **STM32F103** без жодної бібліотеки. Адреси взято з Reference Manual:

```c
#include <stdint.h>

#define RCC_APB2ENR (*(volatile uint32_t *)0x40021018)   // кому подати такт
#define GPIOC_CRH   (*(volatile uint32_t *)0x40011004)   // режим ніжок 8...15
#define GPIOC_ODR   (*(volatile uint32_t *)0x4001100C)   // стан виходів

int main(void) {
    RCC_APB2ENR |= (1u << 4);        // 1. увімкнути порт C
    GPIOC_CRH &= ~(0xFu << 20);      // 2. очистити 4 біти налаштувань ніжки 13
    GPIOC_CRH |=  (0x2u << 20);      //    0010 = звичайний вихід
    while (1) {
        GPIOC_ODR ^= (1u << 13);     // 3. перемкнути ніжку 13
        for (volatile int i = 0; i < 500000; i++) { }   // груба затримка
    }
}
```

Розберімо найстрашніший рядок зсередини назовні:

```c
(*(volatile uint32_t *)0x4001100C)
   0x4001100C               число
   (volatile uint32_t *)    вважай його адресою 32-бітного регістра
   *                        дай доступ до значення за цією адресою
```

**Крок 1 забувають найчастіше.** Щоб економити енергію, периферія за замовчуванням вимкнена. Поки не подав на неї такт, записи в її регістри ігноруються, а код виглядає правильним.

На практиці адреси вручну не пишуть: виробник дає готові структури на кшталт `GPIOC->ODR`. Програма [`code/c/08_fake_register.c`](../code/c/08_fake_register.c) показує, як вони влаштовані, і запускається прямо на Mac:

```c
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
```

```text
MODE = 0x00000020, OUT = 0x00000020
after toggle OUT = 0x00000000
pin 2 = 1, pin 3 = 0
```

## 2.7. volatile

Компілятор припускає, що змінну змінює лише код, який він бачить. Тому може прочитати її один раз:

```c
bool pressed = false;            // змінює обробник переривання

while (!pressed) { }             // компілятор: у циклі ніхто її не змінює,
                                 // отже, цикл вічний
```

Типовий симптом: у Debug працює, а в Release зависає. `volatile` каже: **щоразу справді читай із пам'яті та справді записуй**.

```c
volatile bool pressed = false;   // тепер правильно
```

**Де потрібен:** регістри периферії та змінні, спільні з обробником переривання.

**Чого не робить:** не дає атомарності й не замінює lock. `counter++` це три дії: прочитати, додати, записати. Переривання може втрутитися посередині.

**Аналог у Swift:** прямого немає. Найближче до теми data race: у Swift ти захистив би змінну через `actor`, lock або `Atomic`. У мікроконтролері для цього на кілька тактів забороняють переривання:

```c
noInterrupts();
unsigned long copy = counter;
counter = 0;
interrupts();
```

> **Коротко:** «`volatile` забороняє компілятору оптимізувати читання та записи. Потрібен для регістрів і змінних, спільних з перериванням. Атомарності він не дає».

## Завдання

**2.1.** З пам'яті, на папері: увімкни біт 3, вимкни біт 6, перемкни біт 0, перевір біт 7.

**2.2.** Переведи в біти `0x3C`, `0xF0`, `0xA5`. Переведи в hex `1100 0011`.

**2.3.** Регістр дорівнює `0x0F`. Що буде після `reg &= ~(1u << 1); reg |= (1u << 7);`?

**2.4.** Датчик надіслав `0xFF 0x9C`, старший байт перший, число зі знаком у десятих градуса. Яка температура?

**2.5.** Напиши `bool is_power_of_two(uint32_t x)` без циклу. Підказка: подумай про `x & (x - 1)`.

**2.6.** Розклади `uint16_t value = 0xBEEF` на два байти `hi` та `lo`.

[Відповіді](10-answers.md#розділ-2)

---
[Назад](01-memory-pointers.md) · [Зміст](../README.md) · Далі: [3. Мікроконтролер зсередини](03-microcontroller.md)
