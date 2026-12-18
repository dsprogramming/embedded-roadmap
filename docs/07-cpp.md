# 7. C++ через ARC

**Навіщо:** багато прошивок пишуть на C++. Тут його основи через порівняння зі Swift.

## Словник: Swift → C++

| Swift | C++ | Різниця |
|---|---|---|
| `init` / `deinit` | конструктор / деструктор `~Port()` | у C++ деструктор є і в об'єктів на стеку |
| `class` | `class` | **у C++ копіюється**, якщо не взяти вказівник або посилання |
| `struct` | `struct` | у C++ майже те саме, що `class`, лише поля відкриті за замовчуванням |
| `protocol` | клас з методами `virtual ... = 0` | |
| `override` | `override` | |
| generics `<T>` | `template <typename T>` | компілюється окремо для кожного типу |
| `inout` | посилання `int &x` | |
| `let` | `const` | |
| `Optional` | `std::optional` | |
| `Array` | `std::vector` | `v[i]` **не** перевіряє межі, `v.at(i)` перевіряє |
| `Dictionary` | `std::unordered_map` | |
| closure | lambda `[x](int a) { return a + x; }` | у `[]` явно пишеш, що захопити |
| `extension` | немає | |

**Найбільша пастка для Swift-розробника:**

```cpp
Port a(1);
Port b = a;      // КОПІЯ об'єкта, а не друге посилання!
```

## RAII

**Resource Acquisition Is Initialization:** ресурс беремо в конструкторі, звільняємо в деструкторі. Вийшли з області видимості будь-яким шляхом, і ресурс звільнено. Це як `defer`, тільки вбудований у сам тип.

| Swift | C++ |
|---|---|
| `lock.lock(); defer { lock.unlock() }` | `std::lock_guard<std::mutex> guard(m);` |

## Розумні вказівники

![Розумні вказівники](images/28-smart-pointers.png)

| C++ | Swift | Коли |
|---|---|---|
| `std::unique_ptr` | немає прямого, ближче `~Copyable` | за замовчуванням |
| `std::shared_ptr` | `strong` | справді кілька власників |
| `std::weak_ptr` | `weak` | розірвати цикл |
| `T*` | `unowned(unsafe)` | подивитися, не володіючи |

`weak.lock()` це `guard let self`: отримати сильне посилання або порожнє.

Retain cycle у C++ теж буває: два `shared_ptr` один на одного дають витік.

Програма [`code/cpp/01_raii.cpp`](../code/cpp/01_raii.cpp):

```cpp
// RAII: ресурс живе рівно стільки, скільки об'єкт
#include <cstdio>
#include <memory>
#include <stdexcept>

class Port {
public:
    explicit Port(int number) : number_(number) { std::printf("open %d\n", number_); }
    ~Port() { std::printf("close %d\n", number_); }

    Port(const Port &) = delete;              // копіювати порт не можна
    Port &operator=(const Port &) = delete;

    void send(const char *text) const { std::printf("port %d: %s\n", number_, text); }

private:
    int number_;
};

void early_return(bool fail) {
    Port port(1);
    if (fail) return;                         // деструктор усе одно спрацює
    port.send("not printed when fail");
}

int main() {
    early_return(true);

    {
        auto owner = std::make_unique<Port>(2);
        owner->send("hello");
        auto new_owner = std::move(owner);    // власник змінився
        std::printf("old owner is %s\n", owner ? "valid" : "empty");
    }                                         // тут порт 2 закрито

    auto a = std::make_shared<Port>(3);
    {
        auto b = a;
        std::printf("owners: %ld\n", a.use_count());
    }
    std::printf("owners: %ld\n", a.use_count());

    std::weak_ptr<Port> weak = a;
    a.reset();                                // останній власник зник
    std::printf("weak is %s\n", weak.lock() ? "alive" : "expired");
    return 0;
}
```

```text
open 1
close 1
open 2
port 2: hello
old owner is empty
close 2
open 3
owners: 2
owners: 1
close 3
weak is expired
```

**`std::move`** передає власність. Після цього старий вказівник порожній. У Swift схоже працює `consume`.

## virtual

Без `virtual` C++ вибирає метод за **типом змінної**, а з `virtual` за **справжнім типом об'єкта**. У Swift методи класів поводяться як `virtual`.

Програма [`code/cpp/02_virtual.cpp`](../code/cpp/02_virtual.cpp):

```cpp
// Інтерфейс датчика: аналог protocol у Swift
#include <cstdio>
#include <memory>
#include <vector>

class Sensor {
public:
    virtual ~Sensor() = default;              // обов'язково для базового класу
    virtual const char *name() const = 0;     // = 0: нащадок мусить реалізувати
    virtual float read() = 0;
};

class Thermometer : public Sensor {
public:
    const char *name() const override { return "temperature"; }
    float read() override { return 24.5f; }
};

class Battery : public Sensor {
public:
    const char *name() const override { return "battery"; }
    float read() override { return 3.7f; }
};

int main() {
    std::vector<std::unique_ptr<Sensor>> sensors;
    sensors.push_back(std::make_unique<Thermometer>());
    sensors.push_back(std::make_unique<Battery>());

    for (const auto &sensor : sensors) {
        std::printf("%s: %.1f\n", sensor->name(), sensor->read());
    }
    return 0;
}
```

```text
temperature: 24.5
battery: 3.7
```

**Навіщо віртуальний деструктор.** Коли видаляєш нащадка через вказівник на базовий клас, без нього це undefined behavior. На практиці ресурси нащадка не звільняться.

## Вказівник і посилання

| | `int *p` | `int &r` |
|---|---|---|
| Може бути порожнім | так | ні |
| Може змінити ціль | так | ні |
| Доступ до значення | `*p` | `r` |

Великі об'єкти тільки для читання передають як `const Type &value`: без копії та без права змінити.

## C++ у мікроконтролері

**Можна, майже безкоштовно:** класи, RAII, шаблони, `constexpr`, `enum class`, `std::array`.

**Обережно:** `virtual` (трохи пам'яті на таблицю методів), шаблони для багатьох типів (росте Flash).

**Часто вимикають:** винятки, RTTI, `new` після старту, `std::string` і `std::vector`, бо вони беруть пам'ять з купи.

Програма [`code/cpp/03_embedded_style.cpp`](../code/cpp/03_embedded_style.cpp): буфер, розмір якого відомий під час збирання, і перевірка, яку робить компілятор.

```cpp
// C++ для мікроконтролера: без купи, розмір відомий на етапі компіляції
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdio>

template <typename T, std::size_t Capacity>
class RingBuffer {
public:
    bool push(const T &value) {
        if (count_ == Capacity) return false;
        items_[(start_ + count_) % Capacity] = value;
        count_++;
        return true;
    }

    bool pop(T &value) {
        if (count_ == 0) return false;
        value = items_[start_];
        start_ = (start_ + 1) % Capacity;
        count_--;
        return true;
    }

    std::size_t size() const { return count_; }

private:
    std::array<T, Capacity> items_{};
    std::size_t start_ = 0;
    std::size_t count_ = 0;
};

constexpr uint32_t ticks_for_ms(uint32_t clock_hz, uint32_t ms) {
    return clock_hz / 1000 * ms;
}
static_assert(ticks_for_ms(72'000'000, 1) == 72'000, "checked by the compiler");

enum class Mode : uint8_t { Sleep = 0, Measure = 1 };

int main() {
    RingBuffer<int, 3> buffer;
    for (int i = 1; i <= 4; i++) std::printf("push %d: %s\n", i, buffer.push(i) ? "ok" : "full");

    int value;
    while (buffer.pop(value)) std::printf("pop %d\n", value);

    std::printf("mode = %d\n", static_cast<int>(Mode::Measure));
    return 0;
}
```

```text
push 1: ok
push 2: ok
push 3: ok
push 4: full
pop 1
pop 2
pop 3
mode = 1
```

- `constexpr` рахується під час збирання, якщо аргументи відомі.
- `static_assert` це `assert`, який не дасть зібрати програму.
- `enum class` це `enum` як у Swift: `Mode::Sleep`, без неявного перетворення на число.

## `extern "C"`

C++ змінює імена функцій, щоб підтримати перевантаження. Щоб C і C++ бачили функції одне одного, пишуть:

```cpp
extern "C" {
#include "driver.h"
}
```

**Аналогія з iOS:** схожа задача виникає, коли поєднують C++ з Objective-C через `.mm` файли, а в заголовках Apple для цього є `FOUNDATION_EXPORT`.

## Завдання

**7.1.** Що виведе програма, якщо в `01_raii.cpp` викликати `early_return(false)`?

**7.2.** Чим `unique_ptr` кращий за `new` і `delete`?

**7.3.** Чому цей код небезпечний?

```cpp
std::vector<int> v = {1, 2, 3};
int &first = v[0];
v.push_back(4);
first = 10;
```

[Відповіді](10-answers.md#розділ-7)

---
[Назад](06-electronics.md) · [Зміст](../README.md) · Далі: [8. Суміжні теми](08-related-topics.md)
