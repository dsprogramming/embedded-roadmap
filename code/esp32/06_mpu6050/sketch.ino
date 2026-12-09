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
