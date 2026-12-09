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
