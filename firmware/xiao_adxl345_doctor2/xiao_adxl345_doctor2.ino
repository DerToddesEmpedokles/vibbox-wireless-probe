// XIAO ESP32-C6 + ADXL345 deep test   v0.1   (USB only, no radio)
// Tells "the chip is dead" apart from "one connection is broken". Runs once a reset (press R on the XIAO).
//   A. pin check on all 4 signal wires
//   B. normal 4-wire SPI read (needs the SDO wire): chip ID + a 2nd register with a known value
//   C. 3-wire SPI read: the chip answers on SDA, so it works WITHOUT the SDO wire
//   D. I2C search with CS held HIGH by the XIAO (works without CS and SDO)
// Arduino IDE: Board XIAO_ESP32C6, USB CDC On Boot: Enabled. Serial Monitor 115200.
// Wiring: VCC->3V3 GND->GND CS->D3 SCL->D8 SDA->D10 SDO->D9

#include <Wire.h>

const int P_CS = 21, P_SCK = 19, P_SDO = 20, P_SDA = 18;     // D3, D8, D9, D10
const uint32_t HALF = 20;                                     // us: about 25 kHz, very slow on purpose

void releaseAll() {
  pinMode(P_CS, INPUT); pinMode(P_SCK, INPUT); pinMode(P_SDO, INPUT); pinMode(P_SDA, INPUT);
}

void idle() {
  pinMode(P_CS, OUTPUT);  digitalWrite(P_CS, HIGH);
  pinMode(P_SCK, OUTPUT); digitalWrite(P_SCK, HIGH);          // SPI mode 3: clock idles HIGH
  pinMode(P_SDA, OUTPUT); digitalWrite(P_SDA, HIGH);
  pinMode(P_SDO, INPUT);
  delayMicroseconds(50);
}

void clockOut(uint8_t b) {
  for (int i = 7; i >= 0; i--) {
    digitalWrite(P_SCK, LOW);
    digitalWrite(P_SDA, (b >> i) & 1);
    delayMicroseconds(HALF);
    digitalWrite(P_SCK, HIGH);                                 // the chip reads on the rising edge
    delayMicroseconds(HALF);
  }
}

uint8_t clockIn(int pin) {
  uint8_t v = 0;
  for (int i = 7; i >= 0; i--) {
    digitalWrite(P_SCK, LOW);                                  // the chip sets the bit on the falling edge
    delayMicroseconds(HALF);
    digitalWrite(P_SCK, HIGH);
    v |= (digitalRead(pin) & 1) << i;
    delayMicroseconds(HALF);
  }
  return v;
}

uint8_t read4(uint8_t reg) {                                   // 4-wire: answer comes back on SDO
  idle();
  digitalWrite(P_CS, LOW); delayMicroseconds(HALF);
  clockOut(reg | 0x80);
  uint8_t v = clockIn(P_SDO);
  digitalWrite(P_CS, HIGH);
  return v;
}

void write4(uint8_t reg, uint8_t val) {                        // a write only needs CS, SCL, SDA
  idle();
  digitalWrite(P_CS, LOW); delayMicroseconds(HALF);
  clockOut(reg & 0x3F);
  clockOut(val);
  digitalWrite(P_CS, HIGH);
  delayMicroseconds(100);
}

uint8_t read3(uint8_t reg) {                                   // 3-wire: answer comes back on SDA
  idle();
  digitalWrite(P_CS, LOW); delayMicroseconds(HALF);
  clockOut(reg | 0x80);
  pinMode(P_SDA, INPUT);                                       // let go of SDA, the chip drives it now
  uint8_t v = clockIn(P_SDA);
  digitalWrite(P_CS, HIGH);
  pinMode(P_SDA, OUTPUT); digitalWrite(P_SDA, HIGH);
  return v;
}

void pinCheck() {
  const int pins[4] = {P_CS, P_SCK, P_SDO, P_SDA};
  const char* names[4] = {"D3  (CS) ", "D8  (SCL)", "D9  (SDO)", "D10 (SDA)"};
  Serial.println("A. Pin check (HIGH/HIGH = the sensor board holds the line up):");
  for (int i = 0; i < 4; i++) {
    pinMode(pins[i], INPUT_PULLDOWN); delay(3); int lo = digitalRead(pins[i]);
    pinMode(pins[i], INPUT_PULLUP);   delay(3); int hi = digitalRead(pins[i]);
    pinMode(pins[i], INPUT);
    Serial.printf("   %s  pull-down -> %s, pull-up -> %s\n", names[i], lo ? "HIGH" : "low", hi ? "HIGH" : "low");
  }
}

int i2cScan(bool sdoHigh) {
  pinMode(P_CS, OUTPUT);  digitalWrite(P_CS, HIGH);           // CS HIGH = I2C mode
  pinMode(P_SDO, OUTPUT); digitalWrite(P_SDO, sdoHigh);        // SDO picks the address: LOW 0x53, HIGH 0x1D
  delay(5);
  Wire.begin(P_SDA, P_SCK, 100000);
  int found = 0;
  for (uint8_t a = 0x08; a < 0x78; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("   something answers at 0x%02X", a);
      Wire.beginTransmission(a); Wire.write(0x00);
      if (Wire.endTransmission(false) == 0 && Wire.requestFrom((int)a, 1) == 1) {
        uint8_t id = Wire.read();
        Serial.printf(", register 0 = 0x%02X%s", id, id == 0xE5 ? "  <- ADXL345" : "");
        if (id == 0xE5) found = a;
      }
      Serial.println();
    }
  }
  Wire.end();
  releaseAll();
  return found;
}

void setup() {
  Serial.begin(115200);
  delay(2000);
  Serial.println("\nADXL345 deep test v0.1 (XIAO ESP32-C6, USB only)");
  releaseAll();
  delay(50);
  pinCheck();

  Serial.println("B. 4-wire SPI (needs SDO): chip ID should be 0xE5, register 0x2C should be 0x0A");
  uint8_t id4 = read4(0x00), bw4 = read4(0x2C);
  Serial.printf("   chip ID 0x%02X, reg 0x2C 0x%02X\n", id4, bw4);

  Serial.println("C. 3-wire SPI (works without SDO): chip ID should be 0xE5");
  write4(0x31, 0x40);                                          // DATA_FORMAT: SPI bit = 1 -> 3-wire
  uint8_t id3 = read3(0x00), bw3 = read3(0x2C);
  Serial.printf("   chip ID 0x%02X, reg 0x2C 0x%02X\n", id3, bw3);
  write4(0x31, 0x00);                                          // back to 4-wire (a write works in both modes)
  releaseAll();

  Serial.println("D. I2C search with CS held HIGH (works without CS and SDO):");
  int a1 = i2cScan(false);
  int a2 = a1 ? 0 : i2cScan(true);
  if (!a1 && !a2) Serial.println("   nothing answers");

  Serial.print("\nVERDICT: ");
  if (id4 == 0xE5) {
    Serial.println("the sensor works with all 6 wires. Run the probe sketch.");
  } else if (id3 == 0xE5) {
    Serial.println("the CHIP IS ALIVE. Only the SDO line is broken (wire D9, its joint, or the SDO pin to the board).");
    Serial.println("         Re-solder SDO. Or tell Claude: the probe code can run in 3-wire mode without SDO.");
  } else if (a1 || a2) {
    Serial.println("the CHIP IS ALIVE (it answers on I2C). The SPI path is broken: check CS (D3) and SDO (D9) joints.");
  } else {
    Serial.println("the chip answers no way at all (SPI 4-wire, 3-wire, I2C), while the board has power.");
    Serial.println("         If SCL and SDA beep through to the board, the ADXL345 chip itself is damaged.");
  }
  Serial.println("Press R on the XIAO to run again.");
}

void loop() {}
