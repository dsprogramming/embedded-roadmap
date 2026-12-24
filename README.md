<div align="center">

# 🧭 Embedded Roadmap

### C/C++ embedded для iOS-розробника: пам'ять, залізо, інтерфейси й пошук несправностей — з прикладами, схемами та практикою в симуляторі

[![Chapters](https://img.shields.io/badge/chapters-10-1575F9)](#-розділи)
[![Diagrams](https://img.shields.io/badge/diagrams-29-7B5EA7)](docs/images/)
[![Examples](https://img.shields.io/badge/examples-22-2EA44F)](code/)
[![Self-check](https://img.shields.io/badge/self--check-40%20questions-orange)](docs/09-questions.md)
[![Status](https://img.shields.io/badge/status-work%20in%20progress-F59E0B)](docs/ROADMAP.md) <!-- site:skip -->
[![Checks](https://github.com/dsprogramming/embedded-roadmap/actions/workflows/checks.yml/badge.svg)](https://github.com/dsprogramming/embedded-roadmap/actions/workflows/checks.yml)
[![Language](https://img.shields.io/badge/language-%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-FFD500?labelColor=0057B7)](README.md) <!-- /site:skip -->
[![License](https://img.shields.io/badge/license-noncommercial-black)](LICENSE)

<!-- site:skip -->
## [🌐 Відкрити посібник як сайт](https://dsprogramming.github.io/embedded-roadmap/)

**Усі розділи й великі схеми на одній сторінці — зручно читати з комп'ютера й телефона.**

[![Сайт Embedded Roadmap: меню розділів ліворуч і велика схема пам'яті](site/preview.png)](https://dsprogramming.github.io/embedded-roadmap/)
<!-- /site:skip -->

</div>

Довідник для тих, хто переходить з iOS-розробки до embedded: C, робота коду із залізом, інтерфейси, базова електроніка та пошук несправностей.

Кожна тема пояснена через знайоме iOS-розробнику: Swift, Objective-C, UIKit, GCD.
Де доречно, є аналогії з асемблером x86 і MS-DOS.

<!-- site:skip -->
Усі розділи зібрані на [одній сторінці сайту](https://dsprogramming.github.io/embedded-roadmap/), а для читання офлайн є та сама [HTML-сторінка](docs/Embedded_Roadmap.html) у репозиторії.
Джерело істини — Markdown-розділи.
<!-- /site:skip -->

> [!TIP]
> **🌱 Живий посібник.** Розділи уточнюються, отримують нові приклади, схеми й завдання; посібник не вважається завершеним.
> Що й де планується розширити — у [дорожній карті](docs/ROADMAP.md). Щоб стежити за змінами, додай репозиторій у Watch або Star.

---

<!-- site:skip -->
## 📑 Зміст

- [⚠️ Що це і чим це не є](#-що-це-і-чим-це-не-є)
- [📚 Що всередині](#-що-всередині)
- [📖 Розділи](#-розділи)
- [🚦 З чого почати](#-з-чого-почати)
- [🧪 Як працювати з прикладами](#-як-працювати-з-прикладами)
- [🗺️ Статус і план](#-статус-і-план)
- [🗂️ Структура](#-структура)
- [✅ Перевірки](#-перевірки)
- [🔗 Пов'язані проєкти](#-повязані-проєкти)
- [📄 Ліцензія](#-ліцензія)

---
<!-- /site:skip -->

## ⚠️ Що це і чим це не є

**Це загальний навчальний довідник** для розробників, які вже знають Swift або Objective-C і хочуть зрозуміти, як код працює із залізом.
Він не прив'язаний до конкретної плати, компанії чи навчальної програми: приклади показують підхід, а не єдиний правильний вибір.

**Це не повний курс і не заміна документації.**
Тут є базовий матеріал, приклади й завдання, але глибина, що залежить від конкретного чипа, HAL і версії SDK, залишається за datasheet і reference manual.
Код у розділах навчальний: його потрібно адаптувати до своєї плати, інструментів і вимог.

---

## 📚 Що всередині

| | Тема | Що є в посібнику |
|---|---|---|
| 🧠 | **Пам'ять і C** | Стек, купа, вказівники, масиви, рядки, `static`, `const`, `extern`, структури, callback |
| 🔢 | **Біти й регістри** | Типи фіксованого розміру, hex, маски, endianness, `volatile`, memory-mapped I/O |
| 🧩 | **Мікроконтролер** | Периферія, головний цикл, переривання, кінцевий автомат, super loop і RTOS, watchdog |
| 🛠️ | **Практика ESP32** | Сім проєктів у Wokwi: GPIO, переривання, ADC/PWM, I2C, MPU6050, команди через UART |
| 🔌 | **Інтерфейси** | UART, I2C, SPI, CAN, пакети, CRC, кільцевий буфер |
| 🔋 | **Електроніка** | Закон Ома, pull-up/pull-down, debounce, схеми, datasheet, прилади, паяння, діагностика |
| 🧱 | **C++** | RAII, розумні вказівники, `virtual`, посилання, embedded-обмеження, `extern "C"` |
| 🧭 | **Суміжні теми** | Радіо, захист прошивки, Linux, OpenCV, Git |
| ❓ | **Самоперевірка** | 40 запитань із короткими відповідями |

---

## 📖 Розділи

| № | Розділ | Про що |
|---|---|---|
| 1 | [Пам'ять і вказівники](docs/01-memory-pointers.md) | Стек і купа, вказівники, масиви, рядки, `static`/`const`/`extern`, структури, callback |
| 2 | [Біти, числа, регістри](docs/02-bits-registers.md) | Типи фіксованого розміру, hex, бітові операції, endianness, регістри периферії, `volatile` |
| 3 | [Мікроконтролер зсередини](docs/03-microcontroller.md) | Популярні MCU, периферія, головний цикл, переривання, кінцевий автомат, super loop і RTOS |
| 4 | [Практика: ESP32 у браузері](docs/04-practice-esp32.md) | Сім проєктів у Wokwi: від мигання світлодіодом до драйвера MPU6050 і команд через UART |
| 5 | [Інтерфейси та протоколи](docs/05-interfaces.md) | UART, I2C, SPI, CAN, формат пакета, CRC, кільцевий буфер |
| 6 | [Електроніка, схеми, datasheet](docs/06-electronics.md) | Базові схеми, pull-up/pull-down, вимірювання, паяння, пошук несправностей |
| 7 | [C++ через ARC](docs/07-cpp.md) | RAII, розумні вказівники, `virtual`, посилання, C++ в embedded, `extern "C"` |
| 8 | [Суміжні теми: радіо, захист коду, Linux, OpenCV](docs/08-related-topics.md) | Огляд суміжних напрямків і містків з iOS |
| 9 | [40 запитань для самоперевірки](docs/09-questions.md) | Короткі запитання з відповідями за темами C, бітів, мікроконтролера, інтерфейсів, електроніки й суміжних тем |
| 10 | [Відповіді до завдань](docs/10-answers.md) | Розв'язки й пояснення до завдань |
| | [Словник термінів](docs/glossary.md) | Короткі означення з посиланнями на розділи |

---

## 🚦 З чого почати

Посібник побудований як послідовність, але його не обов'язково читати від першого до останнього.
Обери точку входу за своїм досвідом:

- **Якщо ти iOS-розробник і хочеш пройти шлях від основ:** [пам'ять і вказівники](docs/01-memory-pointers.md), [біти й регістри](docs/02-bits-registers.md), [мікроконтролер зсередини](docs/03-microcontroller.md), [практика на ESP32](docs/04-practice-esp32.md). Далі — інтерфейси, електроніка й C++.
- **Якщо ти вже знаєш C:** почни з [мікроконтролера](docs/03-microcontroller.md), [інтерфейсів](docs/05-interfaces.md) та [електроніки](docs/06-electronics.md), а потім перевір себе на [40 запитаннях](docs/09-questions.md).
- **Якщо тебе цікавить практика:** відкривай [ESP32 у браузері](docs/04-practice-esp32.md) і проходь проєкти по одному.
- **Якщо хочеш освіжити окрему тему:** [список розділів](#-розділи) і [словник](docs/glossary.md) допоможуть знайти потрібне.

---

## 🧪 Як працювати з прикладами

У розділах є короткі програми, які можна запустити локально або в симуляторі.
Перед запуском спробуй передбачити результат — це головна вправа.

**C і C++** (macOS, з папки `code/c` або `code/cpp`):

```bash
clang -std=c11 -Wall -Wextra -fsanitize=address,undefined 01_pointers.c -o demo && ./demo
clang++ -std=c++17 -Wall -Wextra 01_raii.cpp -o demo && ./demo
```

`-fsanitize=address,undefined` це той самий Address Sanitizer, що вмикається у схемі Xcode.
Він одразу покаже вихід за межі масиву.

**ESP32.** Відкрий [wokwi.com](https://wokwi.com) і створи проєкт ESP32, або візьми готовий із [`code/esp32`](code/esp32).
Покроково — у [розділі 4](docs/04-practice-esp32.md).

**Як читати тему, щоб вона запам'яталася:**

1. Прочитай приклад і **до запуску** передбач, що він виведе.
2. Запусти та порівняй.
3. Зміни щось у коді й знову передбач результат.
4. Перекажи тему своїми словами двома реченнями.

---

## 🗺️ Статус і план

**Статус:** у розвитку (work in progress).
Базовий набір уже є: 10 розділів, 29 схем, 22 приклади й 40 запитань самоперевірки.
Але це не фінальна версія: частина тем розкрита оглядово, а деякі приклади чекають на розширення.

Найближчі напрямки:

- більше прикладів і завдань до наявних розділів;
- глибші теми: ARM Cortex-M/STM32, RTOS, завантажувачі й OTA, налагодження, тестування прошивок;
- більше схем і сценаріїв пошуку несправностей.

Це напрямок розвитку, а не фіксований графік.
Детально, з розподілом за розділами — у [ROADMAP.md](docs/ROADMAP.md).

---

<!-- site:skip -->
## 🗂️ Структура

```text
embedded-roadmap/
├── README.md
├── LICENSE
├── docs/
│   ├── 01-memory-pointers.md ... 10-answers.md
│   ├── glossary.md
│   ├── ROADMAP.md
│   ├── Embedded_Roadmap.html
│   └── images/                 29 схем
├── site/                   список розділів, стилі, скрипт і прев'ю сайту
├── code/
│   ├── c/                  12 програм
│   ├── cpp/                3 програми
│   └── esp32/              7 проєктів для Wokwi
├── ci/
│   ├── build_guide.py      Markdown-розділи → одна HTML-сторінка
│   ├── build_site.py       збірка сайту в _site/
│   ├── check_links.py      перевірка посилань і якорів
│   └── requirements.txt    бібліотеки генератора
└── .github/workflows/
    ├── checks.yml          перевірки
    └── site.yml            публікація сайту
```

---

## ✅ Перевірки

Локальні посилання, якорі, зображення, файли прикладів і згенерована HTML-версія перевіряються одним скриптом:

```bash
python3 ci/check_links.py
```

Скрипт використовує лише стандартну бібліотеку Python.
Той самий скрипт запускається в CI на кожен push і pull request — [workflow](.github/workflows/checks.yml).

### Як оновлюється сайт

Після push у `main` сайт сам збирається з Markdown-розділів і публікується на GitHub Pages — [workflow](.github/workflows/site.yml).
Достатньо змінити потрібний `.md`.
Новий розділ треба ще додати одним рядком у [`site/guide.json`](site/guide.json).

Щоб оновити HTML-сторінку для читання офлайн і зібрати сайт локально в папку `_site/`:

```bash
python3 -m venv .venv
.venv/bin/pip install -r ci/requirements.txt
.venv/bin/python ci/build_guide.py
.venv/bin/python ci/build_site.py
```

---
<!-- /site:skip -->

## 🔗 Пов'язані проєкти

Інші відкриті проєкти автора:

| Проєкт | Що показує |
|---|---|
| [Mobile Team Handbook](https://github.com/dsprogramming/mobile-team-handbook) | Інженерні практики продуктових команд: вимоги, тести, AI-агенти, QA, аналітика й процес — з прикладами, шаблонами й перевірками |
| [RouteReady](https://github.com/dsprogramming/swiftui-uikit-server-driven-onboarding-claude-code) | Навчальний iOS-застосунок із документацією, тестами й агентною інфраструктурою |
| [spec-to-project](https://github.com/dsprogramming/spec-to-project) | Генерація Xcode або Android проєкту з Markdown-специфікації |

---

## 📄 Ліцензія

[Некомерційна ліцензія](LICENSE) © 2026 Oleksandr Abakumov.

Текст і приклади призначені для навчання; умови використання описані в [LICENSE](LICENSE).
Питання й пропозиції — через [Issues](https://github.com/dsprogramming/embedded-roadmap/issues).
