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
