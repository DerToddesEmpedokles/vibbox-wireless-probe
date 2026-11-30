// ADXL345 I2C check: is the sensor alive?   v0.1
// Wiring (different from the probe wiring, just for this check):
//   ADXL VCC -> 3V3     ADXL GND -> GND
//   ADXL SDA -> D21     ADXL SCL -> D22
//   ADXL CS  -> 3V3  (tells the sensor to use I2C)
//   ADXL SDO -> GND  (sets its address to 0x53)
// Serial Monitor at 115200. Lying flat, it should show about 1.00 g in total.

#include <Wire.h>

uint8_t adxl = 0;

uint8_t readReg(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0xFF;
  if (Wire.requestFrom((int)addr, (int)1) != 1) return 0xFF;
  return Wire.read();
}

void writeReg(uint8_t addr, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\nADXL345 I2C check v0.1");
  Wire.begin(21, 22);
  Wire.setClock(100000);
  int found = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf("  something answers at address 0x%02X\n", a); found++; }
  }
  if (!found) Serial.println("  nothing answers: check VCC, GND, SDA -> D21, SCL -> D22, and the solder joints");
  const uint8_t addrs[2] = {0x53, 0x1D};
  for (int i = 0; i < 2; i++) {
    uint8_t id = readReg(addrs[i], 0x00);
    Serial.printf("  address 0x%02X: chip ID 0x%02X %s\n", addrs[i], id, id == 0xE5 ? "<- ADXL345 is alive" : "");
    if (id == 0xE5) adxl = addrs[i];
  }
  if (adxl) {
    writeReg(adxl, 0x31, 0x08);        // full resolution, +-2 g (256 per g)
    writeReg(adxl, 0x2D, 0x08);        // measure
    Serial.println("  readings (g), tilt it and watch them change:");
  } else {
    Serial.println("  no ADXL345 found");
  }
}

void loop() {
  if (!adxl) { delay(1000); return; }
  Wire.beginTransmission(adxl);
  Wire.write(0x32);
  Wire.endTransmission(false);
  if (Wire.requestFrom((int)adxl, (int)6) == 6) {
    int16_t x = Wire.read() | (Wire.read() << 8);
    int16_t y = Wire.read() | (Wire.read() << 8);
    int16_t z = Wire.read() | (Wire.read() << 8);
    float gx = x / 256.0f, gy = y / 256.0f, gz = z / 256.0f;
    Serial.printf("  x %6.2f  y %6.2f  z %6.2f   total %.2f g\n", gx, gy, gz, sqrtf(gx * gx + gy * gy + gz * gz));
  }
  delay(500);
}
