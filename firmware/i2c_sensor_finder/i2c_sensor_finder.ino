// I2C sensor finder   v0.4  -  big ESP32 board or XIAO ESP32-C6
// The simplest check: is the sensor chip alive at all? Uses I2C (4 wires) instead of SPI (6 wires).
// It looks at every I2C address every 3 s and names what it finds:
//   0x18 / 0x19 -> LIS3DH (checks its ID: 0x33)
//   0x53 / 0x1D -> ADXL345 (checks its ID: 0xE5)
//   0x68 / 0x69 -> MPU6050 (checks its ID: 0x68)
//   0x1D / 0x1E -> LIS3DSH accelerometer (checks its ID: 0x3F)
//   0x1C / 0x1E -> otherwise a magnetometer (compass): LIS3MDL (ID 0x3D) or HMC5883L ("H43")
// If it finds the chip here, the chip works and the problem was the SPI wiring.
//
// Serial Monitor at 115200. Press the EN / RESET button once after opening it.
// Board: "ESP32 Dev Module" (big board) or "XIAO_ESP32C6" (USB CDC On Boot: Enabled).
//
// Wiring: the SAME 6 wires as the SPI tests. Nothing to change. The code sets CS high (= I2C mode)
// and SDO low (= address) through those wires, and talks I2C on the SCL and SDA wires.
//                 big ESP32      XIAO ESP32-C6
//   VCC      ->   3V3            3V3
//   GND      ->   GND            GND
//   CS       ->   D5             D3         (the code makes it HIGH)
//   SCL      ->   D18            D8
//   SDA      ->   D23            D10
//   SDO      ->   D19            D9         (the code makes it LOW)
// MPU6050: only VCC, GND, SCL, SDA (same pins).

#include <Wire.h>

#if CONFIG_IDF_TARGET_ESP32C6
const int PIN_SCL = 19, PIN_SDA = 18, PIN_CS = 21, PIN_SDO = 20;   // XIAO D8, D10, D3, D9
#else
const int PIN_SCL = 18, PIN_SDA = 23, PIN_CS = 5, PIN_SDO = 19;    // big ESP32 D18, D23, D5, D19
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
  } else if ((a == 0x1D || a == 0x1E) && readReg(a, 0x0F) == 0x3F) {
    Serial.printf("  0x%02X: LIS3DSH chip ID 0x3F -> YES, LIS3DSH accelerometer alive\n", a);
  } else if (a == 0x53 || a == 0x1D) {
    id = readReg(a, 0x00);
    Serial.printf("  0x%02X: ADXL345? chip ID 0x%02X -> %s\n", a, id & 0xFF, id == 0xE5 ? "YES, ADXL345 alive" : "not an ADXL345");
  } else if (a == 0x68 || a == 0x69) {
    id = readReg(a, 0x75);
    Serial.printf("  0x%02X: MPU6050? chip ID 0x%02X -> %s\n", a, id & 0xFF, (id & 0x7E) == 0x68 ? "YES, MPU6050 alive" : "an MPU-family chip");
  } else if (a == 0x1C || a == 0x1E) {
    id = readReg(a, 0x0F);
    int h = readReg(a, 0x0A), h2 = readReg(a, 0x0B), h3 = readReg(a, 0x0C);
    if (id == 0x3D)
      Serial.printf("  0x%02X: LIS3MDL (chip ID 0x3D) = a MAGNETOMETER (compass), not an accelerometer!\n", a);
    else if (h == 0x48 && h2 == 0x34 && h3 == 0x33)
      Serial.printf("  0x%02X: HMC5883L (ID \"H43\") = a MAGNETOMETER (compass), not an accelerometer!\n", a);
    else
      Serial.printf("  0x%02X: a magnetometer address (reg 0x0F = 0x%02X, 0x0A = 0x%02X): not an accelerometer\n",
                    a, id & 0xFF, h & 0xFF);
  } else {
    Serial.printf("  0x%02X: something else answers (reg 0x0F = 0x%02X)\n", a, readReg(a, 0x0F) & 0xFF);
  }
}

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);
#endif
  delay(1500);
  Serial.println("\nI2C sensor finder v0.4");
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);          // CS high = I2C mode
  pinMode(PIN_SDO, OUTPUT);
  digitalWrite(PIN_SDO, LOW);          // SDO low = address 0x18 (LIS3DH) / 0x53 (ADXL345)
  delay(10);
  Serial.printf("SCL = GPIO%d, SDA = GPIO%d, CS = GPIO%d (high), SDO = GPIO%d (low)\n", PIN_SCL, PIN_SDA, PIN_CS, PIN_SDO);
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
    Serial.println("  SDA and SCL not swapped, and the sensor's header pins SOLDERED.");
  }
  delay(3000);
}
