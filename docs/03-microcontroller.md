# 3. Мікроконтролер зсередини

**Навіщо:** базові терміни, без яких не прочитати жодної документації: GPIO, ISR, PWM, DMA, RTOS.

![Мікроконтролер](images/09-mcu-inside.png)

**Мікроконтролер** (MCU) це процесор, пам'ять і периферія в одному чипі. На відміну від iPhone, зазвичай без повноцінної операційної системи: після ввімкнення одразу виконується `main()`.

## Популярні мікроконтролери

| | STM32 | ESP32 |
|---|---|---|
| Виробник | STMicroelectronics | Espressif |
| Ядро | ARM Cortex-M | Xtensa або RISC-V |
| Сильна сторона | великий вибір, точна робота в реальному часі, промисловість | Wi-Fi і Bluetooth уже всередині, низька ціна |
| Інструменти | STM32CubeIDE, CubeMX, HAL | ESP-IDF, Arduino |
| Приклад | STM32F103C8: 72 МГц, 64 КБ Flash, 20 КБ RAM | ESP32: до 240 МГц, 2 ядра, 520 КБ RAM |

**HAL** (Hardware Abstraction Layer) це бібліотека виробника. Замість запису в регістри викликаєш `HAL_GPIO_WritePin(...)`. Порівняй: регістри схожі на Core Graphics, HAL на UIKit, Arduino на SwiftUI. Що вище, то простіше, але менше контролю.

## Периферія

| Термін | Розшифровка | Що робить | Приклад |
|---|---|---|---|
| **GPIO** | General Purpose Input/Output | ніжка: подати або прочитати 0 чи 1 | світлодіод, кнопка |
| **ADC** | Analog-to-Digital Converter | перетворює напругу на число | заряд батареї |
| **DAC** | Digital-to-Analog Converter | навпаки, число на напругу | звук |
| **Timer** | таймер | рахує час незалежно від програми | подія кожну 1 мс |
| **PWM** | Pulse-Width Modulation | швидко вмикає та вимикає ніжку | яскравість, оберти мотора |
| **DMA** | Direct Memory Access | переносить дані без участі процесора | потік з ADC або UART у буфер |
| **Watchdog** | «сторожовий пес» | перезапускає завислий пристрій | будь-який автономний прилад |

### PWM

![PWM](images/14-pwm.png)

Ніжка вміє лише 0 або 3.3 В. Якщо перемикати її тисячі разів на секунду, око бачить середню яскравість. **Duty cycle** це частка часу, коли сигнал увімкнено.

### ADC

![ADC](images/15-adc.png)

12 бітів дають 4096 рівнів. Значення трохи стрибає, тому беруть середнє з кількох вимірів:

```c
uint32_t sum = 0;
for (int i = 0; i < 16; i++) sum += read_adc();
uint16_t average = sum / 16;
```

### Watchdog

Таймер іде до нуля. Програма має регулярно його «годувати». Зависла, не нагодувала, і чип перезапускається. В iOS є схожий механізм: система завершує застосунок, який надто довго блокує головний потік під час запуску.

### DMA

Без DMA процесор сам перекладає кожен байт. З DMA ти кажеш: «перенеси 1000 байтів з UART у цей буфер і повідом, коли закінчиш». Схоже на `URLSessionDownloadTask`: робота йде без тебе, а потім приходить callback.

## Головний цикл

```c
int main(void) {
    init_hardware();      // viewDidLoad
    while (1) {           // RunLoop
        read_buttons();
        read_sensor();
        update_led();
    }
}
```

Це називається **super loop**. В Arduino ті самі дві частини звуться `setup()` і `loop()`.

**Головне правило те саме, що для main thread: не блокувати.**

| iOS | Мікроконтролер |
|---|---|
| `sleep(1)` на main thread заморожує екран | `delay(1000)` у `loop()` заморожує весь пристрій |
| `Timer` або `asyncAfter` | перевірка `millis()` |

```cpp
// погано: півсекунди не бачимо ні кнопок, ні радіо
digitalWrite(LED, HIGH);
delay(500);

// добре: щоразу питаємо, чи вже час
if (millis() - last >= 500) {
    last = millis();
    toggle_led();
}
```

## Переривання

**Переривання** (interrupt) це сигнал «кинь усе й зроби це». Процесор зупиняє код, виконує коротку функцію і повертається. Функція називається **ISR** (Interrupt Service Routine).

**Аналогія з MS-DOS:** `int 10h` викликав BIOS програмно, а клавіатура сама викликала апаратне переривання `int 09h`. Тут ідеться про друге.

![Переривання](images/10-interrupt.png)

**Правила для ISR:**

1. Коротко. Виставити прапорець або покласти байт у буфер.
2. Без `delay`, друку та `malloc`.
3. Спільні змінні `volatile`.
4. Якщо змінна складніша за одне машинне слово, захистити доступ.

**Аналогія з iOS:** callback прийшов на чужій черзі. Ти не оновлюєш там екран, а передаєш подію на main.

```swift
func peripheral(_ p: CBPeripheral, didUpdateValueFor c: CBCharacteristic, error: Error?) {
    DispatchQueue.main.async { self.handle(c.value) }   // швидко передали далі
}
```

```c
volatile bool data_ready = false;

void sensor_isr(void) { data_ready = true; }      // швидко позначили

while (1) {
    if (data_ready) {
        data_ready = false;
        handle_data();                             // спокійно обробили
    }
}
```

### Polling чи interrupt

**Polling:** у циклі питаємо «є щось?». Просто, але можна пропустити коротку подію. **Interrupt:** залізо повідомляє саме. Реакція швидка, процесор може спати, але код складніший. Це як опитувати сервер кожні 5 секунд або отримати push.

## Кінцевий автомат

**State machine** замінює послідовність з `delay`. Є поточний стан, і щоразу ми перевіряємо, чи час переходити. У Swift це `enum State` і `switch`.

Програма [`code/c/12_state_machine.c`](../code/c/12_state_machine.c): світлофор, який не блокує цикл.

```c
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
```

```text
 3000 ms: GREEN
 5000 ms: YELLOW
 6000 ms: RED
 9000 ms: GREEN
```

## Super loop чи RTOS

![Super loop і RTOS](images/29-superloop-rtos.png)

**RTOS** (Real-Time Operating System) ділить програму на **задачі** (tasks) з пріоритетами. Найвідоміша FreeRTOS, в ESP-IDF вона вбудована.

| FreeRTOS | iOS |
|---|---|
| task | `Thread` зі своїм стеком |
| priority | `QualityOfService`, але суворіше: вищий пріоритет завжди витісняє нижчий |
| queue | `AsyncStream`: одна задача кладе, інша чекає |
| mutex | `NSLock` |
| semaphore | `DispatchSemaphore` |
| `vTaskDelay` | `Task.sleep`: спить лише ця задача, інші працюють |

```c
void sensor_task(void *arg) {
    while (1) {
        float t = read_temperature();
        xQueueSend(queue, &t, 0);           // поклали в чергу
        vTaskDelay(pdMS_TO_TICKS(1000));    // інші задачі тим часом працюють
    }
}
```

**Real-time** означає «вчасно», а не «швидко». Якщо двигун треба вимкнути за 10 мс, то 11 мс це помилка.

**Deadlock** і **race condition** тут такі самі, як в iOS. Є ще **priority inversion**: важлива задача чекає на mutex, який тримає неважлива. Така проблема є і в GCD.

> **Коротко:** «Для простого пристрою вистачить super loop з перериваннями. Коли є кілька незалежних задач з різними вимогами до часу, наприклад радіо, датчики та екран, зручніше RTOS».

## Прошивка та налагодження

| Термін | Що це | Аналог в iOS |
|---|---|---|
| **Firmware** | прошивка, програма пристрою | `.ipa` |
| **Cross-compilation** | збираєш на Mac для іншого процесора | збірка для arm64 |
| **Flash / прошити** | записати програму в чип | Run на пристрій |
| **Bootloader** | мала програма, що запускається першою, вміє оновлювати основну | iBoot |
| **OTA** | оновлення через мережу або радіо | TestFlight |
| **SWD / JTAG** | дроти для прошивки й налагодження | кабель до Xcode |
| **ST-Link, J-Link** | програматори | |
| **GDB, OpenOCD** | налагоджувач | LLDB |
| **HardFault** | аварія процесора | `EXC_BAD_ACCESS` |

## Завдання

**3.1.** Опиши трьома реченнями, що станеться між натисканням кнопки та зміною світлодіода, якщо використати переривання.

**3.2.** Знайди три помилки:

```c
bool ready = false;

void isr(void) {
    printf("data!\n");
    delay(10);
    ready = true;
}
```

**3.3.** Пристрій раз на хвилину вимірює температуру, надсилає її радіо й має працювати рік від батареї. Що робитиме процесор решту часу? Що його розбудить?

**3.4.** Для чого вибереш PWM, ADC, DMA, watchdog: рівень батареї; запис звуку; швидкість вентилятора; метеостанція в лісі?

[Відповіді](10-answers.md#розділ-3)

---
[Назад](02-bits-registers.md) · [Зміст](../README.md) · Далі: [4. Практика: ESP32 у браузері](04-practice-esp32.md)
