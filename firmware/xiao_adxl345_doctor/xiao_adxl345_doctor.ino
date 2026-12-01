// XIAO ESP32-C6 + ADXL345 wiring doctor   v0.1
// USB only: no Wi-Fi, no ESP-NOW, no station. It checks the wires 4 different ways and
// prints a verdict, then repeats every 3 s, so you can wiggle a wire and watch.
//
// Arduino IDE: Tools > Board > esp32 > XIAO_ESP32C6, Tools > USB CDC On Boot: Enabled.
// Serial Monitor at 115200.
//
// Wiring (the same as the probe):
//   ADXL VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9

#include <SPI.h>
#include <Wire.h>

const int P_CS = 21, P_SCK = 19, P_MISO = 20, P_MOSI = 18;   // XIAO D3, D8, D9, D10
const int P_LED = 15;                                         // lights when LOW

struct Line { int pin; const char* xiao; const char* adxl; };
const Line LINES[4] = {{P_CS, "D3 ", "CS "}, {P_SCK, "D8 ", "SCL"}, {P_MISO, "D9 ", "SDO"}, {P_MOSI, "D10", "SDA"}};

void releaseAll() {
  for (int i = 0; i < 4; i++) pinMode(LINES[i].pin, INPUT);
}

// 1. Is something on each wire? Pull the pin down, then up, and see if the sensor board holds it.
void pinCheck() {
  Serial.println("1. Pin check (a wire to a powered GY-291 usually stays HIGH on CS, SCL, SDA):");
  for (int i = 0; i < 4; i++) {
    int p = LINES[i].pin;
    pinMode(p, INPUT_PULLDOWN); delay(3); int lo = digitalRead(p);
    pinMode(p, INPUT_PULLUP);   delay(3); int hi = digitalRead(p);
    pinMode(p, INPUT);
    const char* note;
    if (lo && hi)        note = "held HIGH by the sensor board (wire OK, sensor powered)";
    else if (!lo && !hi) note = "held LOW (wire to GND? or a pull-down on the board)";
    else                 note = "follows our pull (nothing holding it: normal for SDO, suspicious for the others)";
    Serial.printf("   %s (ADXL %s): pull-down -> %s, pull-up -> %s : %s\n",
                  LINES[i].xiao, LINES[i].adxl, lo ? "HIGH" : "low", hi ? "HIGH" : "low", note);
  }
}

// 2. Read the chip ID with the hardware SPI at three speeds (SPI mode 3)
uint8_t hwRead(uint32_t hz) {
  SPISettings st(hz, MSBFIRST, SPI_MODE3);
  SPI.beginTransaction(st);
  digitalWrite(P_CS, LOW);
  SPI.transfer(0x00 | 0x80);
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(P_CS, HIGH);
  SPI.endTransaction();
  return v;
}

// 3. Read the chip ID by hand, very slowly (software SPI, mode 3): no SPI hardware involved
uint8_t bbRead(uint8_t reg, uint32_t halfUs) {
  pinMode(P_CS, OUTPUT); pinMode(P_SCK, OUTPUT); pinMode(P_MOSI, OUTPUT); pinMode(P_MISO, INPUT);
  digitalWrite(P_SCK, HIGH); digitalWrite(P_CS, HIGH); delayMicroseconds(20);
  digitalWrite(P_CS, LOW); delayMicroseconds(halfUs);
  uint8_t out = reg | 0x80, in = 0;
  for (int i = 7; i >= 0; i--) {                 // address out: change on falling edge, sensor reads on rising
    digitalWrite(P_SCK, LOW);
    digitalWrite(P_MOSI, (out >> i) & 1);
    delayMicroseconds(halfUs);
    digitalWrite(P_SCK, HIGH);
    delayMicroseconds(halfUs);
  }
  for (int i = 7; i >= 0; i--) {                 // data in: sensor changes on falling edge, we read on rising
    digitalWrite(P_SCK, LOW);
    delayMicroseconds(halfUs);
    digitalWrite(P_SCK, HIGH);
    in |= (digitalRead(P_MISO) & 1) << i;
    delayMicroseconds(halfUs);
  }
  digitalWrite(P_CS, HIGH);
  releaseAll();
  return in;
}

// 4. Is the sensor answering in I2C mode instead (CS not reaching D3)? SDA = D10, SCL = D8
int i2cFind() {
  Wire.begin(P_MOSI, P_SCK, 100000);
  int found = 0;
  const uint8_t addrs[2] = {0x53, 0x1D};
  for (int a = 0; a < 2 && !found; a++) {
    Wire.beginTransmission(addrs[a]);
    Wire.write(0x00);
    if (Wire.endTransmission(false) == 0 && Wire.requestFrom((int)addrs[a], 1) == 1 && Wire.read() == 0xE5) found = addrs[a];
  }
  Wire.end();
  releaseAll();
  return found;
}

void runAll() {
  Serial.println("\n--------------------------------------------------");
  releaseAll();
  pinCheck();

  Serial.println("2. Chip ID with the SPI hardware (should be 0xE5):");
  pinMode(P_CS, OUTPUT); digitalWrite(P_CS, HIGH);
  SPI.begin(P_SCK, P_MISO, P_MOSI, -1);
  delay(5);
  uint32_t speeds[3] = {100000, 1000000, 4000000};
  bool hwOk = false;
  for (int i = 0; i < 3; i++) {
    uint8_t v = hwRead(speeds[i]); hwRead(speeds[i]);
    v = hwRead(speeds[i]);
    Serial.printf("   %7lu Hz: 0x%02X %s\n", (unsigned long)speeds[i], v, v == 0xE5 ? "OK" : "");
    if (v == 0xE5) hwOk = true;
  }
  SPI.end();
  releaseAll();

  Serial.println("3. Chip ID by hand, slow (should be 0xE5):");
  uint8_t b = bbRead(0x00, 50);
  Serial.printf("   0x%02X %s\n", b, b == 0xE5 ? "OK" : "");

  Serial.println("4. Looking for the sensor in I2C mode (CS not reaching D3?):");
  int a = i2cFind();
  if (a) Serial.printf("   found at 0x%02X\n", a); else Serial.println("   not found");

  Serial.print("VERDICT: ");
  if (hwOk) {
    Serial.println("the sensor and the 6 wires are OK. Run adxl345_live_test or the probe sketch.");
  } else if (b == 0xE5) {
    Serial.println("works only slowly: a joint or a female end is loose. Press each one, re-solder dull joints.");
  } else if (a) {
    Serial.println("the sensor is alive, but CS (D3) or SDO (D9) is not connecting. Check those two.");
  } else if (b == 0x00) {
    Serial.println("always 0: SDO (D9) not connecting, or the sensor has no power (VCC -> 3V3, GND -> GND).");
  } else if (b == 0xFF) {
    Serial.println("always 0xFF: SDO (D9) not connecting, or SDA and SDO swapped (D10 / D9).");
  } else {
    Serial.println("wrong number: two wires swapped (most often D9 / D10 or D8 / D10). Run xiao_adxl345_wire_finder.");
  }
  digitalWrite(P_LED, (hwOk ? LOW : HIGH));     // LED on = OK
}

void setup() {
  Serial.begin(115200);
  pinMode(P_LED, OUTPUT);
  digitalWrite(P_LED, HIGH);
  delay(2000);
  Serial.println("\nADXL345 wiring doctor v0.1 (XIAO ESP32-C6, USB only, no radio)");
}

void loop() {
  runAll();
  delay(3000);
}
