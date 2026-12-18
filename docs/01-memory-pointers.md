# 1. Пам'ять і вказівники

**Навіщо:** це основа мови C. Без розуміння стеку, купи та вказівників решта тем не складеться.

## Терміни

| Термін | Що це | Аналог у Swift / Objective-C |
|---|---|---|
| **Адреса** | номер комірки пам'яті | те, що показує `<UIView: 0x1057...>` |
| **Вказівник** (pointer) | змінна, у якій лежить адреса | посилання на `class`, але видиме й без ARC |
| **Розіменування** `*p` | взяти значення за адресою | `pointer.pointee` |
| **Взяти адресу** `&x` | дізнатися, де лежить змінна | `&x` при виклику функції з `inout` |
| **Стек** (stack) | пам'ять локальних змінних | те саме, що в iOS |
| **Купа** (heap) | пам'ять, яку просять вручну | там живуть екземпляри `class` |
| **Буфер** | масив байтів фіксованого розміру | `Data` або `[UInt8]` |
| **Витік** (leak) | взяв пам'ять і не звільнив | retain cycle |
| **Undefined behavior** | стандарт не обіцяє нічого: може працювати, а може впасти завтра | немає, Swift у таких місцях зупиняє програму |

## 1.1. Де живуть дані

![Карта пам'яті](images/01-memory-map.png)

```c
const int limit = 100;        // константа, на мікроконтролері зазвичай у Flash
int total = 0;                // глобальна, статична пам'ять

void measure(void) {
    static int calls = 0;     // статична пам'ять, хоч і оголошена у функції
    int value = 42;           // стек, зникне після виходу
    int *big = malloc(400);   // сам вказівник на стеку, 400 байтів у купі
    free(big);                // без цього буде витік
    calls++;
}
```

**Порівняння зі Swift:** там `struct` зазвичай живе на стеку або всередині власника, `class` у купі, а звільняє її ARC. У C те саме розділення, але звільняєш ти. Це як Objective-C до ARC: `malloc` схожий на `alloc`, `free` на останній `release`.

### Чому в мікроконтролері все серйозніше

| | RAM |
|---|---|
| iPhone | кілька **гігабайтів** |
| ESP32 | 520 **кілобайтів** |
| STM32F103C8 | 20 **кілобайтів** |

Наслідки:

- **Великий масив на стек не кладуть.** `uint8_t image[30000]` у функції може переповнити стек. Часто це не дає зрозумілої помилки, а тихо псує чужі дані.
- **`malloc` під час роботи уникають.** Пам'ять фрагментується: вільних байтів загалом досить, але вони розкидані дрібними шматками. Пристрій працює тиждень, а потім падає.
- **Буфери роблять статичними** з відомим розміром. Якщо не влізли, це видно ще під час збирання.

> **Коротко:** «Стек швидкий і очищується сам, але малий. Купою керуєш вручну, і в embedded її намагаються не чіпати після старту через фрагментацію. Буфери зазвичай статичні».

## 1.2. Вказівник

![Вказівник](images/02-pointer.png)

```c
int x = 10;
int *p = &x;   // "p вказує на x"
*p = 20;       // записати 20 туди, куди вказує p
               // тепер x == 20
```

Зірочка має два значення залежно від місця:

- в оголошенні `int *p`: «p це вказівник на int»;
- у виразі `*p`: «значення за цією адресою».

**Те саме у Swift:**

```swift
var x = 10
withUnsafeMutablePointer(to: &x) { p in
    p.pointee = 20
}
// x == 20
```

### Навіщо передавати адресу

C завжди передає **копію**. Щоб функція змінила твою змінну, їй дають адресу. У Swift це `inout`.

| C | Swift |
|---|---|
| `void add_ten(int *v) { *v += 10; }` | `func addTen(_ v: inout Int) { v += 10 }` |
| `add_ten(&x);` | `addTen(&x)` |

**Аналогія з Objective-C:** `NSError **error` це вказівник на вказівник. Метод записує туди адресу створеної помилки.

Повна програма [`code/c/01_pointers.c`](../code/c/01_pointers.c):

```c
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
```

Виведе:

```text
x = 10, *p = 10
after *p = 20: x = 20
after add_ten_wrong: x = 20
after add_ten: x = 30
after swap: a = 2, b = 1
```

Зверни увагу на третій рядок: `add_ten_wrong` нічого не змінила, бо працювала з копією.

### NULL

`NULL` означає «ні на що не вказує». Звернення за ним на iPhone дає крах, а на мікроконтролері інколи **не дає**: за адресою 0 може лежати справжня пам'ять, і програма прочитає сміття. Тому на вході перевіряють:

```c
if (buf == NULL) return;   // аналог guard let buf else { return }
```

## 1.3. Масиви та арифметика вказівників

![Масив](images/03-array-pointer.png)

`p + 1` зсуває не на один байт, а на **один елемент**. Для `int` це 4 байти. Тому `a[i]` і `*(a + i)` означають те саме.

**Головна пастка:** масив у функцію приходить як вказівник, довжина губиться.

```c
void print_all(int items[]) {
    sizeof(items);      // розмір ВКАЗІВНИКА (4 або 8), а не масиву!
}
```

Тому довжину передають окремо. У Swift масив сам знає `count`. Найближчий аналог пари «вказівник + довжина» це `UnsafeBufferPointer`.

Друга пастка: вихід за межі. Swift зупинить програму з `Index out of range`. C мовчки запише в чужу пам'ять.

Програма [`code/c/02_arrays.c`](../code/c/02_arrays.c):

```c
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
```

```text
*p = 10, *(p + 1) = 20, p[2] = 30
step in bytes: 4
count = 4, sum = 100
5 4 3 2 1
```

`reverse` показує типовий прийом: два вказівники рухаються назустріч, поки не зустрінуться.

## 1.4. Рядки

У C немає типу `String`. Рядок це масив `char`, який закінчується нулем:

```c
char name[] = "GPS";      // 4 байти: 'G' 'P' 'S' '\0'
strlen(name);             // 3, рахує до нуля
sizeof(name);             // 4, разом з нулем
```

Забув місце під `'\0'` і отримав вихід за межі. Тому безпечніше `snprintf`, якому дають розмір буфера:

```c
char text[16];
snprintf(text, sizeof(text), "t=%d", temperature);   // ніколи не вийде за 16
```

## 1.5. static, const, extern

| Слово | Де стоїть | Що означає | Аналог у Swift |
|---|---|---|---|
| `static` | змінна у функції | зберігає значення між викликами | `static var` у типі |
| `static` | функція або глобальна змінна | видно лише в цьому файлі | `fileprivate` |
| `const` | `const int *p` | через `p` не можна змінити дані | передати `let` |
| `extern` | `extern int total;` | змінна є, але в іншому файлі | не потрібно |

Програма [`code/c/03_memory.c`](../code/c/03_memory.c):

```c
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
```

```text
1 2 3
sensor, 6 chars
```

## 1.6. Структури та вирівнювання

`struct` у C це лише дані без методів. Через вказівник до полів звертаються стрілкою: `v->x` це те саме, що `(*v).x`.

![Вирівнювання](images/04-struct-padding.png)

Процесору зручно читати 4-байтове число з адреси, кратної 4. Тому компілятор вставляє порожні байти (**padding**). Правило: великі поля став першими.

**У Swift те саме,** просто зазвичай ти цього не бачиш:

```swift
struct Wasteful { var a: UInt8; var b: UInt32; var c: UInt8 }
MemoryLayout<Wasteful>.size     // 9
MemoryLayout<Wasteful>.stride   // 12, стільки займає елемент масиву
```

**Чому це важливо:** якщо надіслати структуру байтами через UART, порожні байти теж підуть у лінію, а на іншому пристрої розкладка може бути іншою. Тому поля пакують по одному.

Програма [`code/c/04_struct.c`](../code/c/04_struct.c) виведе:

```text
Wasteful: 12 bytes
Compact:  8 bytes
10 20 30
```

## 1.7. Вказівник на функцію: callback

Closures у C немає. Є вказівник на функцію, а «захоплені змінні» передають окремим параметром `void *context`.

| Swift | C |
|---|---|
| `var handler: ((Int) -> Void)?` | `void (*handler)(int, void *)` |
| захоплення `[weak self]` | `void *context` |

**Аналогія з iOS:** у Core Foundation callback теж отримує `void *info`.

Програма [`code/c/05_callback.c`](../code/c/05_callback.c):

```c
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
```

```text
button 3, presses: 1
button 3, presses: 2
```

`void *` це «адреса невідомо чого», приблизно як `UnsafeRawPointer`. Компілятор не перевіряє, чи правильно ти її потім привів.

## Завдання

**1.1.** Напиши `int max(const int *items, size_t count)`.

**1.2.** Знайди помилки:

```c
// А
int *make(void) { int value = 5; return &value; }

// Б
int a[5];
for (int i = 0; i <= 5; i++) a[i] = 0;

// В
char *s = malloc(10);
free(s);
s[0] = 'x';

// Г
char name[3] = "GPS";
printf("%s", name);

// Д
void clear(uint8_t *buf) { memset(buf, 0, sizeof(buf)); }
```

**1.3.** Що виведе?

```c
int a[3] = {1, 2, 3};
int *p = a;
p++;
*p = 9;
printf("%d %d %d", a[0], a[1], a[2]);
```

**1.4.** Чим `const int *p` відрізняється від `int *const p`?

[Відповіді](10-answers.md#розділ-1)

---
[Зміст](../README.md) · Далі: [2. Біти, числа, регістри](02-bits-registers.md)
