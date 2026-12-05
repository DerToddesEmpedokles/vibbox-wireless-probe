// I2C sensor finder   v0.1  -  big ESP32 board or XIAO ESP32-C6
// The simplest check: is the sensor chip alive at all? Uses I2C (4 wires) instead of SPI (6 wires).
// It looks at every I2C address every 3 s and names what it finds:
//   0x18 / 0x19 -> LIS3DH (checks its ID: 0x33)
//   0x53 / 0x1D -> ADXL345 (checks its ID: 0xE5)
//   0x68 / 0x69 -> MPU6050 (checks its ID: 0x68)
// If it finds the chip here, the chip works and the problem was the SPI wiring.
//
// Serial Monitor at 115200. Press the EN / RESET button once after opening it.
// Board: "ESP32 Dev Module" (big board) or "XIAO_ESP32C6" (USB CDC On Boot: Enabled).
//
// Wiring for a LIS3DH (or ADXL345) board, I2C mode:
//                 big ESP32      XIAO ESP32-C6
//   VCC      ->   3V3            3V3
//   GND      ->   GND            GND
//   SDA      ->   D21            D4
//   SCL      ->   D22            D5
//   CS       ->   3V3            3V3        (CS high = I2C mode; important)
//   SDO      ->   GND            GND        (sets the address; it also works if left open)
// MPU6050: only VCC, GND, SDA, SCL.

#include <Wire.h>

#if CONFIG_IDF_TARGET_ESP32C6
const int PIN_SDA = 22, PIN_SCL = 23;  // XIAO D4, D5
#else
const int PIN_SDA = 21, PIN_SCL = 22;  // big ESP32 D21, D22
#endif

int readReg(uint8_t addr, uint8_t reg) {   // -1 = no answer
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom((int)addr, 1) != 1) return -1;
  return Wire.read();
}

void name(uint8_t a) {
  int id;
  if (a == 0x18 || a == 0x19) {
    id = readReg(a, 0x0F);
    Serial.printf("  0x%02X: LIS3DH? chip ID 0x%02X -> %s\n", a, id & 0xFF, id == 0x33 ? "YES, LIS3DH alive" : "not a LIS3DH");
  } else if (a == 0x53 || a == 0x1D) {
    id = readReg(a, 0x00);
    Serial.printf("  0x%02X: ADXL345? chip ID 0x%02X -> %s\n", a, id & 0xFF, id == 0xE5 ? "YES, ADXL345 alive" : "not an ADXL345");
  } else if (a == 0x68 || a == 0x69) {
    id = readReg(a, 0x75);
    Serial.printf("  0x%02X: MPU6050? chip ID 0x%02X -> %s\n", a, id & 0xFF, (id & 0x7E) == 0x68 ? "YES, MPU6050 alive" : "an MPU-family chip");
  } else {
    Serial.printf("  0x%02X: something else answers\n", a);
  }
}

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);
#endif
  delay(1500);
  Serial.println("\nI2C sensor finder v0.1");
  Serial.printf("SDA = GPIO%d, SCL = GPIO%d\n", PIN_SDA, PIN_SCL);
  pinMode(PIN_SDA, INPUT_PULLUP);      // the ESP32's own weak pull-ups, in case the board has none
  pinMode(PIN_SCL, INPUT_PULLUP);
  Wire.begin(PIN_SDA, PIN_SCL, 100000);   // slow (100 kHz): forgiving with long wires
}

void loop() {
  Serial.println("Looking...");
  int found = 0;
  for (uint8_t a = 0x08; a <= 0x77; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { name(a); found++; }
  }
  if (!found) {
    Serial.println("  Nothing answers. Check: VCC and GND (measure 3.3 V between them on the sensor),");
    Serial.println("  SDA and SCL not swapped, CS to 3V3, and the sensor's header pins SOLDERED.");
  }
  delay(3000);
}
