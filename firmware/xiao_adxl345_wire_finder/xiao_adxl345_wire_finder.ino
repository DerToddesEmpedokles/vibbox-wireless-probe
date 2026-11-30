// XIAO ESP32-C6 + ADXL345: wire finder   v0.1
// Use it when the probe says "chip ID 0x00" or "0xFF".
// Leave your 6 wires as they are. This sketch tries every way the 4 signal wires
// (CS, SCL, SDA, SDO) could be plugged into D3, D8, D9, D10, and tells you which way works.
// It also checks if the sensor is stuck in I2C mode (the CS wire is not reaching D3).
//
// Arduino IDE: Tools > Board > esp32 > XIAO_ESP32C6, Tools > USB CDC On Boot: Enabled.
// Serial Monitor at 115200. Press R (reset) on the XIAO to run it again.
// When done, unplug the USB for 2 s (this resets the sensor), then upload the probe sketch.

#include <SPI.h>
#include <Wire.h>

const int PINS[4] = {21, 19, 20, 18};
const char* PIN_NAME[4] = {"D3", "D8", "D9", "D10"};
SPISettings slowSpi(500000, MSBFIRST, SPI_MODE3);   // slow, so long jumper wires don't matter

int idx(int gpio) { for (int i = 0; i < 4; i++) if (PINS[i] == gpio) return i; return 0; }

void releasePins() {
  for (int i = 0; i < 4; i++) pinMode(PINS[i], INPUT);
}

// read the ADXL345 chip ID over SPI with this wiring (only reads: it never changes the sensor)
uint8_t spiId(int sck, int miso, int mosi, int cs) {
  releasePins();
  pinMode(cs, OUTPUT);
  digitalWrite(cs, HIGH);
  SPI.begin(sck, miso, mosi, -1);
  delay(2);
  uint8_t v = 0;
  for (int k = 0; k < 2; k++) {
    SPI.beginTransaction(slowSpi);
    digitalWrite(cs, LOW);
    SPI.transfer(0x00 | 0x80);
    v = SPI.transfer(0x00);
    digitalWrite(cs, HIGH);
    SPI.endTransaction();
    delayMicroseconds(50);
  }
  SPI.end();
  releasePins();
  return v;
}

// read the ADXL345 chip ID over I2C (works only if the sensor is in I2C mode, CS high)
uint8_t i2cId(int sda, int scl, uint8_t& addrFound) {
  releasePins();
  Wire.begin(sda, scl, 100000);
  uint8_t id = 0;
  const uint8_t addrs[2] = {0x53, 0x1D};
  for (int a = 0; a < 2 && !id; a++) {
    Wire.beginTransmission(addrs[a]);
    Wire.write(0x00);
    if (Wire.endTransmission(false) == 0 && Wire.requestFrom((int)addrs[a], 1) == 1) {
      uint8_t v = Wire.read();
      if (v == 0xE5) { id = v; addrFound = addrs[a]; }
    }
  }
  Wire.end();
  releasePins();
  return id;
}

void setup() {
  Serial.begin(115200);
  delay(2000);                          // time for the USB serial to connect
  Serial.println("\nADXL345 wire finder v0.1 (XIAO ESP32-C6)");

  // 1. which XIAO pins have something on them? (a hint only)
  Serial.println("1. Pin check (HIGH = a wire to a powered sensor line, usually):");
  for (int i = 0; i < 4; i++) {
    pinMode(PINS[i], INPUT_PULLDOWN);
    delay(5);
    Serial.printf("   %-3s : %s\n", PIN_NAME[i], digitalRead(PINS[i]) ? "HIGH" : "low");
  }
  releasePins();

  // 2. SPI: try all 24 ways
  Serial.println("2. Trying all 24 ways the 4 wires could be plugged in (SPI)...");
  int found = 0;
  int a[4];
  for (a[0] = 0; a[0] < 4; a[0]++)
    for (a[1] = 0; a[1] < 4; a[1]++)
      for (a[2] = 0; a[2] < 4; a[2]++)
        for (a[3] = 0; a[3] < 4; a[3]++) {
          if (a[0] == a[1] || a[0] == a[2] || a[0] == a[3] || a[1] == a[2] || a[1] == a[3] || a[2] == a[3]) continue;
          int cs = PINS[a[0]], sck = PINS[a[1]], mosi = PINS[a[2]], miso = PINS[a[3]];
          uint8_t id = spiId(sck, miso, mosi, cs);
          if (id == 0xE5) {
            found++;
            Serial.println("   FOUND the sensor. Your wires go like this:");
            Serial.printf("     ADXL CS  -> %s   (should be D3)\n", PIN_NAME[a[0]]);
            Serial.printf("     ADXL SCL -> %s   (should be D8)\n", PIN_NAME[a[1]]);
            Serial.printf("     ADXL SDA -> %s   (should be D10)\n", PIN_NAME[a[2]]);
            Serial.printf("     ADXL SDO -> %s   (should be D9)\n", PIN_NAME[a[3]]);
            if (a[0] == 0 && a[1] == 1 && a[2] == 3 && a[3] == 2)
              Serial.println("   That is already right. Unplug USB for 2 s, then run the probe sketch again.");
            else
              Serial.println("   Move the wires that differ from 'should be', then run the probe sketch.");
          }
        }

  // 3. I2C: is the sensor answering, but in I2C mode (CS wire not reaching D3)?
  if (!found) {
    Serial.println("   Not found over SPI.");
    Serial.println("3. Checking I2C mode (CS wire not connected?)...");
    for (int s = 0; s < 4 && !found; s++)
      for (int c = 0; c < 4 && !found; c++) {
        if (s == c) continue;
        uint8_t addr = 0;
        if (i2cId(PINS[s], PINS[c], addr) == 0xE5) {
          found++;
          Serial.printf("   FOUND in I2C mode (address 0x%02X), on SDA %s and SCL %s.\n", addr, PIN_NAME[s], PIN_NAME[c]);
          Serial.println("   The sensor is alive, but its CS wire is not reaching D3.");
          Serial.println("   Check the CS wire and its solder joint, then run this again.");
        }
      }
  }

  if (!found) {
    Serial.println("   Not found over I2C either.");
    Serial.println("RESULT: the sensor does not answer on any wiring. Most likely:");
    Serial.println("   - the header pins are not soldered (pushed in only), on the ADXL or on the XIAO");
    Serial.println("   - VCC is not on 3V3, or GND is not on GND (no power to the sensor)");
    Serial.println("   - a jumper wire is broken or loose (try other wires)");
  }
  Serial.println("Done. Press R on the XIAO to run again.");
}

void loop() {}
