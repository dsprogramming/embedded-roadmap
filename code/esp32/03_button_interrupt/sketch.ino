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
