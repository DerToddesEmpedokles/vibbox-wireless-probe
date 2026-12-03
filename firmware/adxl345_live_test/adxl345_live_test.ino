// ADXL345 live test (no station needed)   v0.3  -  XIAO ESP32-C6 or the big ESP32 board
// Use it to check the sensor and the 6 wires before cutting the pins.
// At the start: chip ID and the chip's own self-test (keep it still for 1 s).
// Then shows X, Y, Z in g, 10 times a second.
//   Lying flat, chip side up:  Z about +1.00, X and Y about 0.00
//   Upside down:               Z about -1.00
//   On a side:                 X or Y about +1.00 or -1.00
//   Tap the board:             the numbers jump
// (0.9 to 1.1 g is normal before calibration.)
//
// Serial Monitor or Serial Plotter at 115200. It picks the pins for the board you choose:
//
// XIAO ESP32-C6: Tools > Board > esp32 > XIAO_ESP32C6, Tools > USB CDC On Boot: Enabled.
//   ADXL VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9
// Big ESP32 board: Tools > Board > esp32 > ESP32 Dev Module.
//   ADXL VCC -> 3V3   GND -> GND   CS -> D5   SCL -> D18  SDA -> D23   SDO -> D19
// (INT1, INT2 not needed. The pins must be soldered: pins only pushed in don't connect.)

#include <SPI.h>

#if CONFIG_IDF_TARGET_ESP32C6
const int PIN_SCK = 19, PIN_MISO = 20, PIN_MOSI = 18, PIN_CS = 21;   // XIAO D8, D9, D10, D3
const int PIN_LED = 15;                // XIAO ESP32-C6 user LED (lights when LOW)
const bool LED_ON = LOW;
#else                                  // big ESP32 board (ESP32 Dev Module): same pins as the old probe
const int PIN_SCK = 18, PIN_MISO = 19, PIN_MOSI = 23, PIN_CS = 5;    // D18, D19, D23, D5
const int PIN_LED = 2;                 // blue LED on most ESP32 boards (lights when HIGH)
const bool LED_ON = HIGH;
#endif
const float LSB_PER_G = 256.0;         // full resolution: 3.9 mg per step

SPISettings spiSet(1000000, MSBFIRST, SPI_MODE3);    // 1 MHz: safe with hand-soldered wires (chip max 5 MHz)
bool sensorOk = false;

uint8_t readReg(uint8_t reg) {
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg | 0x80);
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

void readXYZ(int16_t* xyz) {
  uint8_t tx[7] = {0x32 | 0xC0, 0, 0, 0, 0, 0, 0};   // read 6 bytes from register 0x32
  uint8_t rx[7];
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, 7);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  xyz[0] = (int16_t)(rx[1] | (rx[2] << 8));
  xyz[1] = (int16_t)(rx[3] | (rx[4] << 8));
  xyz[2] = (int16_t)(rx[5] | (rx[6] << 8));
}

void average(float* m, int n) {        // average of n readings (100 per second)
  m[0] = m[1] = m[2] = 0;
  int16_t v[3];
  for (int i = 0; i < n; i++) {
    delay(12);
    readXYZ(v);
    for (int a = 0; a < 3; a++) m[a] += v[a];
  }
  for (int a = 0; a < 3; a++) m[a] /= n;
}

void selfTest() {                      // the chip pushes its own tiny mass: the readings must move
  float a[3], b[3];
  average(a, 20);
  writeReg(0x31, 0x8B);                // self-test on
  delay(100);
  average(b, 20);
  writeReg(0x31, 0x0B);                // self-test off
  delay(50);
  float dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
  bool ok = dx > 30 && dy < -30 && dz > 40;
  Serial.printf("Self-test: x %+.0f  y %+.0f  z %+.0f steps -> %s\n", dx, dy, dz,
                ok ? "PASSED (the chip works)" : "not clear (keep it still and press RESET; if it repeats, the chip may be damaged)");
}

bool startSensor() {
  writeReg(0x31, 0x0B);                // 4-wire SPI, full resolution, +-16 g
  uint8_t id = readReg(0x00);
  if (id != 0xE5) {
    Serial.printf("ADXL345 chip ID 0x%02X: not answering. Check the 6 wires (0x00 or 0xFF = a wire is off).\n", id);
    return false;
  }
  Serial.println("ADXL345 chip ID 0xE5: OK");
  writeReg(0x2D, 0x00);                // standby while setting up
  writeReg(0x2C, 0x0A);                // 100 readings per second is plenty for this test
  writeReg(0x38, 0x00);                // FIFO off: always read the newest reading
  writeReg(0x2D, 0x08);                // measure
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
  Serial.println("\nADXL345 live test v0.3");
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
  int16_t v[3];
  readXYZ(v);
  float x = v[0] / LSB_PER_G, y = v[1] / LSB_PER_G, z = v[2] / LSB_PER_G;
  float total = sqrtf(x * x + y * y + z * z);
  Serial.printf("X:%.3f\tY:%.3f\tZ:%.3f\ttotal:%.3f\n", x, y, z, total);

  static int n = 0;
  digitalWrite(PIN_LED, (++n % 10 == 0) ? LED_ON : !LED_ON);   // short blink once a second = running

  static uint32_t tCheck = 0;          // once every 5 s: is the sensor still there?
  if (millis() - tCheck > 5000) {
    tCheck = millis();
    if (readReg(0x00) != 0xE5) { Serial.println("The sensor stopped answering. Check the wires."); sensorOk = false; }
  }
  delay(100);
}
