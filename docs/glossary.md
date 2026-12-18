# Словник термінів

| Термін | Пояснення | Розділ |
|---|---|---|
| **ACK / NACK** | підтвердження: «прийняв» / «не прийняв» | [5](05-interfaces.md) |
| **ADC** | перетворює напругу на число | [3](03-microcontroller.md) |
| **Alignment, padding** | вирівнювання полів, порожні байти в структурі | [1](01-memory-pointers.md) |
| **Baud rate** | швидкість UART | [5](05-interfaces.md) |
| **Bootloader** | програма, що запускається перед основною | [3](03-microcontroller.md) |
| **Bounce / debounce** | брязкіт контактів / захист від нього | [4](04-practice-esp32.md) |
| **Buffer overflow** | запис за межі буфера | [4](04-practice-esp32.md) |
| **CAN** | надійна шина для авто та промисловості | [5](05-interfaces.md) |
| **CRC** | контрольне число, що виявляє пошкодження даних | [5](05-interfaces.md) |
| **CS** | лінія, якою в SPI вибирають пристрій | [5](05-interfaces.md) |
| **Datasheet** | електричні параметри та ніжки деталі | [6](06-electronics.md) |
| **Decoupling** | конденсатор біля живлення чипа | [6](06-electronics.md) |
| **DMA** | перенесення даних без процесора | [3](03-microcontroller.md) |
| **Duty cycle** | частка часу, коли PWM увімкнено | [3](03-microcontroller.md) |
| **Endianness** | порядок байтів числа | [2](02-bits-registers.md) |
| **Errata** | список помилок самого чипа | [6](06-electronics.md) |
| **Firmware** | прошивка | [3](03-microcontroller.md) |
| **Flash** | пам'ять, що зберігається без живлення | [1](01-memory-pointers.md) |
| **Floating** | ніжка ні до чого не підтягнута, читає випадкове | [4](04-practice-esp32.md) |
| **GPIO** | звичайна ніжка входу або виходу | [3](03-microcontroller.md) |
| **HAL** | бібліотека виробника поверх регістрів | [3](03-microcontroller.md) |
| **HardFault** | аварія процесора ARM | [3](03-microcontroller.md) |
| **I2C** | шина на двох лініях з адресами | [5](05-interfaces.md) |
| **ISR** | функція-обробник переривання | [3](03-microcontroller.md) |
| **JTAG / SWD** | дроти для прошивки й налагодження | [3](03-microcontroller.md) |
| **Mask** | число, що вибирає потрібні біти | [2](02-bits-registers.md) |
| **Memory-mapped I/O** | керування залізом через адреси пам'яті | [2](02-bits-registers.md) |
| **MOSI / MISO** | дані від контролера / до контролера | [5](05-interfaces.md) |
| **OTA** | оновлення прошивки через мережу або радіо | [3](03-microcontroller.md) |
| **Polling** | постійне опитування замість переривання | [3](03-microcontroller.md) |
| **Pull-up / pull-down** | резистор, що тримає лінію в 1 / у 0 | [6](06-electronics.md) |
| **PWM** | керування середньою потужністю через імпульси | [3](03-microcontroller.md) |
| **RAII** | ресурс живе стільки, скільки об'єкт | [7](07-cpp.md) |
| **RDP** | захист прошивки STM32 від читання | [8](08-related-topics.md) |
| **Read-modify-write** | прочитати регістр, змінити біт, записати назад | [6](06-electronics.md) |
| **Reference Manual** | опис регістрів і периферії | [6](06-electronics.md) |
| **Register** | комірка процесора або адреса керування периферією | [2](02-bits-registers.md) |
| **Ring buffer** | черга фіксованого розміру по колу | [5](05-interfaces.md) |
| **RSSI / SNR** | сила сигналу / перевага сигналу над шумом | [8](08-related-topics.md) |
| **RTOS** | операційна система реального часу | [3](03-microcontroller.md) |
| **SPI** | швидка шина з окремою лінією вибору | [5](05-interfaces.md) |
| **State machine** | кінцевий автомат | [3](03-microcontroller.md) |
| **Super loop** | нескінченний головний цикл | [3](03-microcontroller.md) |
| **Two's complement** | спосіб зберігати від'ємні числа | [2](02-bits-registers.md) |
| **UART** | зв'язок двох пристроїв без спільного такту | [5](05-interfaces.md) |
| **Undefined behavior** | випадок, для якого стандарт C нічого не гарантує | [1](01-memory-pointers.md) |
| **volatile** | заборона оптимізувати читання та записи змінної | [2](02-bits-registers.md) |
| **Watchdog** | таймер, що перезапускає завислий пристрій | [3](03-microcontroller.md) |

[Зміст](../README.md)
