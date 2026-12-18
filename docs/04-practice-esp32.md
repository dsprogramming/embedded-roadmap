# 4. Практика: ESP32 у браузері

**Навіщо:** практика без заліза. У симуляторі ESP32 по черзі пробуємо GPIO, переривання, ADC, PWM, I2C та UART, а в кінці пишемо драйвер датчика без бібліотек.

## Як запустити проєкт

1. Відкрий [wokwi.com](https://wokwi.com) і створи новий проєкт **ESP32** (шаблон Arduino).
2. У вкладці `sketch.ino` встав код з папки проєкту `code/esp32/...`.
3. У вкладці `diagram.json` встав вміст файлу `diagram.json` з тієї самої папки. Деталі й дроти з'являться самі.
4. Натисни зелену кнопку запуску.

Дроти намалюються прямими лініями. Це нормально, деталі можна перетягувати мишею.

## Будова Arduino-програми

```cpp
void setup() { }   // один раз після ввімкнення, як viewDidLoad
void loop()  { }   // знову й знову, як RunLoop
```

| Функція | Що робить |
|---|---|
| `pinMode(26, OUTPUT)` | ніжка 26 буде виходом |
| `digitalWrite(26, HIGH)` | подати 3.3 В |
| `digitalRead(27)` | прочитати 0 або 1 |
| `analogRead(34)` | виміряти напругу, 0…4095 |
| `analogWrite(26, 128)` | PWM, 0…255 |
| `millis()` | мілісекунди від запуску |
| `Serial.println("...")` | аналог `print`, текст іде через UART |

---

## Проєкт 01. Світлодіод

![Схема світлодіода](images/11-led-schematic.png)

Код: [`code/esp32/01_blink`](../code/esp32/01_blink/sketch.ino)

```cpp
// Світлодіод без delay
const int LED = 26;
unsigned long last = 0;
bool on = false;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  if (millis() - last >= 500) {
    last = millis();
    on = !on;
    digitalWrite(LED, on);
  }
}
```

**Спробуй:**
- [ ] зміни 500 на 100;
- [ ] зроби 100 мс увімкнено, 900 мс вимкнено.

## Проєкт 02. Два світлодіоди з різним ритмом

З `delay` це зробити незручно, а з `millis()` просто. Кожен світлодіод це окремий об'єкт, який сам знає, коли перемкнутися.

Код: [`code/esp32/02_two_leds`](../code/esp32/02_two_leds/sketch.ino)

```cpp
// Два світлодіоди з різними інтервалами: "багатозадачність" без RTOS
struct Blinker {
  int pin;
  unsigned long interval;
  unsigned long last;
  bool on;

  void begin() {
    pinMode(pin, OUTPUT);
  }

  void update(unsigned long now) {
    if (now - last < interval) return;
    last = now;
    on = !on;
    digitalWrite(pin, on);
  }
};

Blinker red  = {26, 500, 0, false};
Blinker blue = {25, 170, 0, false};

void setup() {
  red.begin();
  blue.begin();
}

void loop() {
  unsigned long now = millis();
  red.update(now);
  blue.update(now);
}
```

У C++ `struct` може мати методи, як у Swift. `update` змінює поля, тобто це аналог `mutating func`.

**Спробуй:**
- [ ] додай третій світлодіод на GPIO 33. Скільки рядків довелося змінити?

## Проєкт 03. Кнопка з перериванням

![Кнопка з pull-up](images/12-button-pullup.png)

Без резистора відпущена ніжка «висить у повітрі» (**floating**) і читає випадкові 0 та 1. **Pull-up** тримає на ній одиницю. Тому логіка перевернута: **натиснуто означає LOW**.

![Брязкіт](images/13-debounce.png)

Механічні контакти кілька мілісекунд стрибають. Програма бачить кілька натискань замість одного. Захист від цього називається **debounce**. Це те саме, що `debounce` у Combine, яким ти чекаєш паузи в полі пошуку: дочекалися 20 мс тиші й лише тоді дивимося, чи кнопка справді натиснута.

Код: [`code/esp32/03_button_interrupt`](../code/esp32/03_button_interrupt/sketch.ino)

```cpp
// Кнопка з перериванням і захистом від брязкоту
const int LED = 26;
const int BTN = 27;
const unsigned long QUIET_MS = 20;        // скільки тиші чекаємо

volatile bool changed = false;            // змінює переривання, читає loop
volatile unsigned long lastEdge = 0;      // коли був останній спад
volatile unsigned long edges = 0;         // скільки разів спрацювало насправді
bool on = false;

void IRAM_ATTR onPress() {
  lastEdge = millis();
  edges = edges + 1;
  changed = true;                         // лише позначили, нічого довгого
}

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
  pinMode(BTN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(BTN), onPress, FALLING);
}

void loop() {
  if (!changed) return;

  unsigned long edge = lastEdge;          // спершу копія, потім millis()
  if (millis() - edge < QUIET_MS) return; // контакти ще стрибають

  changed = false;
  if (digitalRead(BTN) == HIGH) return;   // це був брязкіт при відпусканні

  on = !on;
  digitalWrite(LED, on);
  Serial.printf("%s, edges so far: %lu\n", on ? "ON" : "OFF", edges);
}
```

| Рядок | Навіщо |
|---|---|
| `volatile` | змінну змінює переривання |
| `IRAM_ATTR` | покласти функцію в RAM, щоб вона була доступна, навіть коли Flash зайнята |
| `FALLING` | спрацювати, коли рівень падає з 1 до 0, тобто в момент натискання |
| `digitalRead(BTN) == HIGH` | контакти стрибають і при відпусканні. Якщо після тиші там 1, це не натискання |

**Спробуй** (кнопку можна натискати клавішею `B`):
- [ ] натисни кілька разів і порівняй кількість повідомлень з `edges`. Різниця це і є брязкіт;
- [ ] постав `QUIET_MS = 0` і подивися, чи з'являться зайві перемикання.

## Проєкт 04. Ручка керує яскравістю

Потенціометр (як ручка гучності) ділить напругу. ADC вимірює її, PWM задає яскравість.

Код: [`code/esp32/04_adc_pwm`](../code/esp32/04_adc_pwm/sketch.ino)

```cpp
// Потенціометр керує яскравістю: ADC на вході, PWM на виході
const int LED = 26;
const int POT = 34;                   // ця ніжка вміє лише вхід
unsigned long last = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
}

void loop() {
  int raw = analogRead(POT);          // 0...4095, бо ADC 12-бітний
  int duty = raw / 16;                // 0...255
  analogWrite(LED, duty);

  if (millis() - last >= 500) {
    last = millis();
    float volts = raw * 3.3f / 4095;
    Serial.printf("raw=%d  volts=%.2f  duty=%d\n", raw, volts, duty);
  }
}
```

**Аналогія:** регулятор гучності в електрогітарі це такий самий потенціометр. Там він зменшує сигнал, а тут дає чипу напругу від 0 до 3.3 В.

**Спробуй:**
- [ ] зроби так, щоб нижче 10% світлодіод вимикався повністю;
- [ ] усередни 16 вимірів, як у [розділі 3](03-microcontroller.md#adc).

## Проєкт 05. Хто є на шині I2C

![Підключення MPU6050](images/26-mpu6050-wiring.png)

**MPU6050** це акселерометр, гіроскоп і термометр. Дані, які дає `CMMotionManager`, приходять з подібного датчика.

Код: [`code/esp32/05_i2c_scanner`](../code/esp32/05_i2c_scanner/sketch.ino)

```cpp
// Хто є на шині I2C?
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);                 // SDA, SCL

  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {  // 0 означає: пристрій відповів ACK
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found: check power, GND, SDA/SCL");
}

void loop() {}
```

Очікувано: `Found device at 0x68`. На справжньому залізі це часто перша програма, яку запускають з новим датчиком.

**Спробуй:**
- [ ] видали дріт SDA і запусти ще раз;
- [ ] з'єднай `AD0` датчика з `3V3`. Адреса стане `0x69`: так на одну шину ставлять два однакові датчики.

## Проєкт 06. Драйвер датчика за документацією

Головний проєкт розділу. Беремо з документації чотири числа й пишемо драйвер без бібліотек.

| Що | Значення |
|---|---|
| Адреса на шині | `0x68` |
| Регістр ідентифікації `WHO_AM_I` | `0x75`, має повернути `0x68` |
| Живлення `PWR_MGMT_1` | `0x6B`, записати 0, щоб розбудити |
| Початок даних `ACCEL_XOUT_H` | `0x3B`, далі X, Y, Z і температура по 2 байти |

![Обмін I2C](images/19-i2c-transaction.png)

Код: [`code/esp32/06_mpu6050`](../code/esp32/06_mpu6050/sketch.ino)

```cpp
// Драйвер датчика без бібліотек: лише datasheet і регістри
#include <Wire.h>

const uint8_t ADDR         = 0x68;    // адреса на шині
const uint8_t WHO_AM_I     = 0x75;    // регістр ідентифікації
const uint8_t PWR_MGMT_1   = 0x6B;    // керування живленням
const uint8_t ACCEL_XOUT_H = 0x3B;    // перший із 14 байтів даних

bool writeReg(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

bool readRegs(uint8_t reg, uint8_t *buf, uint8_t len) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;   // false: шину не відпускаємо
  if (Wire.requestFrom(ADDR, len) != len) return false;
  for (uint8_t i = 0; i < len; i++) buf[i] = Wire.read();
  return true;
}

int16_t toInt16(const uint8_t *p) {   // старший байт перший, число зі знаком
  return (int16_t)((p[0] << 8) | p[1]);
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);

  uint8_t id = 0;
  if (!readRegs(WHO_AM_I, &id, 1) || id != 0x68) {
    Serial.printf("Sensor not found, id=0x%02X\n", id);
    while (true) delay(1000);
  }
  writeReg(PWR_MGMT_1, 0x00);         // після вмикання датчик спить, будимо
  Serial.println("Sensor ready");
}

void loop() {
  uint8_t d[8];
  if (readRegs(ACCEL_XOUT_H, d, 8)) {
    float ax = toInt16(&d[0]) / 16384.0f;        // у діапазоні +-2g: 16384 на 1g
    float ay = toInt16(&d[2]) / 16384.0f;
    float az = toInt16(&d[4]) / 16384.0f;
    float t  = toInt16(&d[6]) / 340.0f + 36.53f; // формула з документації
    Serial.printf("x=%.2fg y=%.2fg z=%.2fg t=%.1fC\n", ax, ay, az, t);
  } else {
    Serial.println("Read error");
  }
  delay(1000);
}
```

Тут зібрано все з розділів 1 і 2: вказівник на буфер, довжина окремо, складання двох байтів, знак, перевірка помилок.

Очікувано приблизно `x=0.50g y=0.00g z=1.00g t=24.0C`. Одиниця по Z це земне тяжіння: датчик лежить рівно.

**Спробуй:**
- [ ] у `toInt16` заміни `int16_t` на `uint16_t`, а в `diagram.json` постав `"accelX": "-0.5"`. Подивися, як виглядає помилка зі знаком;
- [ ] закоментуй `writeReg(PWR_MGMT_1, 0x00)`. На справжньому датчику отримаєш нулі.

## Проєкт 07. Команди через UART

Пристрій приймає текстові команди. Так налагоджують більшість прошивок, і так само керують модемами (AT-команди).

Код: [`code/esp32/07_serial_commands`](../code/esp32/07_serial_commands/sketch.ino)

```cpp
// Команди через UART: набери в Serial Monitor "on", "off", "blink 200"
const int LED = 26;
const size_t MAX_LINE = 32;

char line[MAX_LINE];
size_t length = 0;
unsigned long interval = 0;           // 0 = не блимати
unsigned long last = 0;
bool on = false;

void setLed(bool value) {
  on = value;
  digitalWrite(LED, on);
}

void handle(const char *cmd) {
  if (strcmp(cmd, "on") == 0)  { interval = 0; setLed(true); }
  else if (strcmp(cmd, "off") == 0) { interval = 0; setLed(false); }
  else if (strncmp(cmd, "blink ", 6) == 0) { interval = atoi(cmd + 6); }
  else { Serial.printf("Unknown command: %s\n", cmd); return; }
  Serial.println("OK");
}

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
  Serial.println("Ready: on | off | blink 200");
}

void loop() {
  while (Serial.available() > 0) {    // забираємо байти, які вже прийшли
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      line[length] = '\0';
      if (length > 0) handle(line);
      length = 0;
    } else if (length < MAX_LINE - 1) {   // місце для завершального нуля
      line[length++] = c;
    }
  }

  if (interval > 0 && millis() - last >= interval) {
    last = millis();
    setLed(!on);
  }
}
```

Зверни увагу на `length < MAX_LINE - 1`. Без цієї перевірки довгий рядок вийде за межі буфера. Це класична вразливість **buffer overflow**.

**Спробуй:**
- [ ] додай команду `status`, яка друкує стан та інтервал;
- [ ] надішли рядок на 100 символів і переконайся, що нічого не зламалося.

---

## Якщо щось не працює

| Симптом | Що перевірити |
|---|---|
| Немає тексту | у `diagram.json` мають бути рядки з `$serialMonitor` |
| `Nothing found` | SDA на 21, SCL на 22, є 3V3 і GND |
| Світлодіод не світить | напрямок: `A` до резистора, `C` до GND |
| Помилка збирання | чи вставлено файл повністю |

Симулятор добре перевіряє логіку, але не покаже поганої пайки, завад і просідання живлення.

---
[Назад](03-microcontroller.md) · [Зміст](../README.md) · Далі: [5. Інтерфейси та протоколи](05-interfaces.md)
