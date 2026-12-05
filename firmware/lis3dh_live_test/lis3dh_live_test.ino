// LIS3DH / LIS3DSH live test (no station needed)   v0.2  -  XIAO ESP32-C6 or the big ESP32 board
// For LIS3DH boards (ID 0x33, e.g. the blue one) and LIS3DSH boards (ID 0x3F, e.g. the purple one).
// It finds out which chip it is by itself.
// At the start: chip ID and the chip's own self-test (keep it still for 1 s).
// Then shows X, Y, Z in g, 10 times a second. Use it to find the axes:
//   Lying flat, chip side up:  Z about +1.00, X and Y about 0.00
//   Standing on an edge:       X or Y about +1.00 (that axis points up) or -1.00 (points down)
//   Tap the board:             the numbers jump
// (0.9 to 1.1 g is normal before calibration.)
//
// Serial Monitor or Serial Plotter at 115200. It picks the pins for the board you choose:
//
// XIAO ESP32-C6: Tools > Board > esp32 > XIAO_ESP32C6, Tools > USB CDC On Boot: Enabled.
//   LIS3DH VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9
//   (the same 6 wires and pins as the ADXL345)
// Big ESP32 board: Tools > Board > esp32 > ESP32 Dev Module.
//   LIS3DH VCC -> 3V3   GND -> GND   CS -> D5   SCL -> D18  SDA -> D23   SDO -> D19
// (INT1, INT2, ADC pins not needed. The pins must be soldered: pins only pushed in don't connect.)

#include <SPI.h>

#if CONFIG_IDF_TARGET_ESP32C6
const int PIN_SCK = 19, PIN_MISO = 20, PIN_MOSI = 18, PIN_CS = 21;   // XIAO D8, D9, D10, D3
const int PIN_LED = 15;                // XIAO ESP32-C6 user LED (lights when LOW)
const bool LED_ON = LOW;
#else                                  // big ESP32 board (ESP32 Dev Module)
const int PIN_SCK = 18, PIN_MISO = 19, PIN_MOSI = 23, PIN_CS = 5;    // D18, D19, D23, D5
const int PIN_LED = 2;                 // blue LED on most ESP32 boards (lights when HIGH)
const bool LED_ON = HIGH;
#endif

// LIS3DH registers
const uint8_t WHO_AM_I = 0x0F, CTRL_REG1 = 0x20, CTRL_REG4 = 0x23, OUT_X_L = 0x28;
const uint8_t LIS3DH_ID = 0x33;
// CTRL_REG4: block update (0x80) + high resolution 12-bit (0x08), +-2 g -> 1 mg per step
const uint8_t REG4_NORMAL = 0x88;
const float G_PER_STEP = 0.001;        // +-2 g, 12-bit high-resolution mode
// LIS3DSH registers (a different chip with a similar name)
const uint8_t DSH_ID = 0x3F, DSH_REG4 = 0x20, DSH_REG5 = 0x24;
const float DSH_G_PER_STEP = 0.00006;  // +-2 g, 16-bit: 0.06 mg per step
uint8_t chipId = 0;                    // 0x33 = LIS3DH, 0x3F = LIS3DSH

SPISettings spiSet(1000000, MSBFIRST, SPI_MODE3);    // 1 MHz: safe with hand-soldered wires (chip max 10 MHz)
bool sensorOk = false;

uint8_t readReg(uint8_t reg) {
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg | 0x80);            // bit 7 = read
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  return v;
}

void writeReg(uint8_t reg, uint8_t val) {
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg & 0x3F);
  SPI.transfer(val);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  delayMicroseconds(10);
}

void readXYZ(float* g) {               // newest reading, in g
  // bit 7 = read; LIS3DH: bit 6 = next registers too; LIS3DSH: steps on by itself (bit 6 is part of the address)
  uint8_t tx[7] = {(uint8_t)(OUT_X_L | (chipId == DSH_ID ? 0x80 : 0xC0)), 0, 0, 0, 0, 0, 0};
  uint8_t rx[7];
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, 7);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  for (int a = 0; a < 3; a++) {
    int16_t raw = (int16_t)(rx[1 + 2 * a] | (rx[2 + 2 * a] << 8));
    g[a] = (chipId == DSH_ID) ? raw * DSH_G_PER_STEP     // 16-bit
                              : (raw >> 4) * G_PER_STEP; // 12-bit value, left-aligned in 16 bits
  }
}

void average(float* m, int n) {        // average of n readings (100 per second)
  m[0] = m[1] = m[2] = 0;
  float g[3];
  for (int i = 0; i < n; i++) {
    delay(12);
    readXYZ(g);
    for (int a = 0; a < 3; a++) m[a] += g[a];
  }
  for (int a = 0; a < 3; a++) m[a] /= n;
}

void selfTest() {                      // the chip pushes its own tiny mass: the readings must move
  float a[3], b[3];
  average(a, 20);
  if (chipId == DSH_ID) writeReg(DSH_REG5, 0x02);   // LIS3DSH: self-test (positive) on
  else writeReg(CTRL_REG4, REG4_NORMAL | 0x02);      // LIS3DH: self-test 0 on
  delay(100);
  average(b, 20);
  if (chipId == DSH_ID) writeReg(DSH_REG5, 0x00);   // self-test off
  else writeReg(CTRL_REG4, REG4_NORMAL);
  delay(100);
  float d[3];
  bool ok = true;
  for (int i = 0; i < 3; i++) {
    d[i] = b[i] - a[i];
    if (fabsf(d[i]) < 0.05f || fabsf(d[i]) > 1.6f) ok = false;   // datasheet: about 0.07 to 1.4 g
  }
  Serial.printf("Self-test: x %+.2f  y %+.2f  z %+.2f g -> %s\n", d[0], d[1], d[2],
                ok ? "PASSED (the chip works)" : "not clear (keep it still and press RESET; if it repeats, the chip may be damaged)");
}

bool startSensor() {
  uint8_t id = readReg(WHO_AM_I);
  if (id != LIS3DH_ID && id != DSH_ID) {
    if (readReg(0x00) == 0xE5)
      Serial.println("Chip ID 0xE5: that is an ADXL345. Use adxl345_live_test.");
    else
      Serial.printf("Chip ID 0x%02X (LIS3DH = 0x33, LIS3DSH = 0x3F): not answering. Check the 6 wires (0x00 or 0xFF = a wire is off).\n", id);
    return false;
  }
  chipId = id;
  if (id == DSH_ID) {
    Serial.println("LIS3DSH chip ID 0x3F: OK");
    writeReg(DSH_REG4, 0x67);          // 100 readings per second, X Y Z on
    writeReg(DSH_REG5, 0x00);          // +-2 g, filter 800 Hz, no self-test
  } else {
    Serial.println("LIS3DH chip ID 0x33: OK");
    writeReg(CTRL_REG1, 0x57);         // 100 readings per second, X Y Z on, normal power
    writeReg(CTRL_REG4, REG4_NORMAL);  // +-2 g, 12-bit
  }
  delay(100);
  selfTest();
  return true;
}

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);            // also runs on the battery without the USB cable
#endif
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, !LED_ON);      // LED off
  delay(1500);                         // time for the USB serial to connect
  Serial.println("\nLIS3DH / LIS3DSH live test v0.2");
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);
  delay(50);
  sensorOk = startSensor();
}

void loop() {
  if (!sensorOk) {                     // try again every 2 s, so you can fix a wire and watch
    delay(2000);
    sensorOk = startSensor();
    return;
  }
  float g[3];
  readXYZ(g);
  float total = sqrtf(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]);
  Serial.printf("X:%.3f\tY:%.3f\tZ:%.3f\ttotal:%.3f\n", g[0], g[1], g[2], total);

  static int n = 0;
  digitalWrite(PIN_LED, (++n % 10 == 0) ? LED_ON : !LED_ON);   // short blink once a second = running

  static uint32_t tCheck = 0;          // once every 5 s: is the sensor still there?
  if (millis() - tCheck > 5000) {
    tCheck = millis();
    if (readReg(WHO_AM_I) != chipId) { Serial.println("The sensor stopped answering. Check the wires."); sensorOk = false; }
  }
  delay(100);
}
