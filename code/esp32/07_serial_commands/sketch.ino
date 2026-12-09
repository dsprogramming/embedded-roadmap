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
