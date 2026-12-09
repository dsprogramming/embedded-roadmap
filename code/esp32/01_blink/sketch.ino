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
