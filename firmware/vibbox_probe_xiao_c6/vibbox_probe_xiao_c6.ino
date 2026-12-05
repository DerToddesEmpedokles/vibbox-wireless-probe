// VibBox wireless probe: XIAO ESP32-C6 + ADXL345, LIS3DH or LIS3DSH (sender)   v0.6
// Reads the sensor, records 4096 readings, and sends them to the station ESP32 over ESP-NOW.
// The station tells it which packets went missing, and the probe sends those again.
// Use vibbox_station_web_test on the other ESP32 (no change).
//
// v0.6: also the LIS3DSH (the purple "LIS3DSH/LIS3DH" board, chip ID 0x3F).
// v0.5: works with an ADXL345 (GY-291) OR a LIS3DH (e.g. WCMCU-LIS3DH). It finds out
// which one is connected by itself. Same 6 wires, same pins.
//   ADXL345: 3200 readings/s (sees up to about 1600 Hz), 4096 readings = 1.3 s
//   LIS3DH:  1344 readings/s (sees up to about 670 Hz),  4096 readings = 3.0 s, range +-8 g
//   LIS3DSH: 1600 readings/s (filter at 800 Hz),         4096 readings = 2.6 s, range +-8 g
//   Both are sent as 256 steps per g, so the station needs no change.
//
// From v0.4:
//  - tries 4 SPI speeds (4, 2, 1, 0.5 MHz) and keeps the fastest one that works with your wires
//  - start-up check: chip ID, write test (SDA wire), gravity (about 1 g) and the chip's self-test
//  - no sensor? it sends a SIMULATED signal (a 40 Hz wave) so you can test the radio link and
//    the station page now. It looks for the sensor every 5 s and switches to real data by itself.
//  - runs on the battery without the USB cable (it does not wait for the Serial Monitor)
//
// Arduino IDE: Tools > Board > esp32 > XIAO_ESP32C6 (needs the esp32 boards version 3.x).
// Tools > USB CDC On Boot: Enabled. Serial Monitor at 115200.
//
// ADXL345 (GY-291 board) or LIS3DH board to the XIAO ESP32-C6 (the same for both):
//   VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9
//   (INT1, INT2 not needed)
// LiPo: red -> switch -> BAT+ pad, black -> BAT- pad (on the back of the XIAO; check the + and - marks).
// Power: USB-C, or the LiPo on the BAT pads (the XIAO charges it from USB-C).

#include <SPI.h>
#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include <esp_idf_version.h>
#include <math.h>

const int PIN_SCK = 19, PIN_MISO = 20, PIN_MOSI = 18, PIN_CS = 21;   // XIAO D8, D9, D10, D3
const int PIN_LED = 15;           // XIAO ESP32-C6 user LED (lights when LOW)
const int PIN_RF_ENABLE = 3, PIN_RF_ANT = 14;   // antenna switch: enable it, use the built-in antenna
const int CHANNEL = 1;            // must be the same on the station
const int N = 4096;               // readings per block
const int PER_PKT = 40;           // readings per packet (40 x 3 axes x 2 bytes = 240 bytes)
const int NPKT = (N + PER_PKT - 1) / PER_PKT;   // 103 packets per block

const bool SIMULATE_IF_NO_SENSOR = true;   // false: send nothing when there is no sensor
const float SIM_FS = 3200.0f;              // simulated readings per second
const float SIM_HZ = 40.0f;                // the simulated vibration: the station shows a peak here

const uint32_t SPEEDS[] = {4000000, 2000000, 1000000, 500000};   // ADXL345 up to 5 MHz, LIS3DH up to 10 MHz
SPISettings spiSet(500000, MSBFIRST, SPI_MODE3);
uint32_t spiHz = 0;

// ---------------- packets (the station uses the same layout) ----------------
#define MAGIC 0xB5
enum : uint8_t { T_BEACON = 1, T_INFO = 2, T_DATA = 3, T_REPORT = 4 };
struct __attribute__((packed)) Beacon { uint8_t magic, type, channel; };
struct __attribute__((packed)) Info {
  uint8_t magic, type;
  uint16_t block, n, packets, perPkt, lsbPerG;
  float fs, rms[3];
  uint32_t sum;
};
struct __attribute__((packed)) DataPkt {
  uint8_t magic, type;
  uint16_t block, index, count;
  int16_t s[PER_PKT][3];
};
struct __attribute__((packed)) Report {
  uint8_t magic, type;
  uint16_t block, missing;
  uint8_t bits[16];               // bit i = 1: packet i is missing
};
static_assert(sizeof(DataPkt) <= 250, "ESP-NOW packets are 250 bytes at most");

int16_t buf[N][3];
float fsSensor = 3200;
const uint16_t LSB_PER_G = 256;      // sent to the station: 256 steps per g (ADXL345 full resolution)

enum Sensor { S_NONE, S_ADXL, S_LIS, S_DSH };
Sensor sensor = S_NONE;
const char* sensorName() {
  return sensor == S_ADXL ? "ADXL345" : sensor == S_LIS ? "LIS3DH" : sensor == S_DSH ? "LIS3DSH" : "none";
}
// ADXL345 registers
const uint8_t AX_DEVID = 0x00, AX_ID = 0xE5;
// LIS3DH registers
const uint8_t LIS_WHO = 0x0F, LIS_ID = 0x33, LIS_REG1 = 0x20, LIS_REG4 = 0x23, LIS_REG5 = 0x24,
              LIS_REF = 0x26, LIS_OUT = 0x28, LIS_FIFO_CTRL = 0x2E, LIS_FIFO_SRC = 0x2F;
const uint8_t LIS_REG4_FAST = 0x28;    // high resolution (12-bit), +-8 g: 4 mg per step
// LIS3DSH registers (WHO_AM_I, OUT and FIFO at the same places as the LIS3DH; the rest differs)
const uint8_t DSH_ID = 0x3F, DSH_REG4 = 0x20, DSH_REG5 = 0x24, DSH_REG6 = 0x25, DSH_OFF_X = 0x10;
float captureOnce(int& late);

enum Mode { MODE_REAL, MODE_SIM, MODE_NONE };
Mode mode = MODE_NONE;
int captureFails = 0;
uint32_t lastSensorLook = 0;

volatile bool stationNew = false;
bool haveStation = false;
uint8_t stationMac[6];
uint8_t newMac[6];
volatile bool reportReady = false;
Report lastReport;
uint16_t blockId = 0;
uint32_t totalSent = 0, totalResent = 0, blocksOk = 0, blocksFailed = 0;

// ---------------- ADXL345 over SPI ----------------
// The ADXL345 keeps its own clock (3200 readings/s) and stores readings in a 32-place
// memory (FIFO). We empty that memory fast enough and time it to find the true rate.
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

inline uint8_t fifoCount() {           // readings waiting in the sensor's memory (call inside a transaction)
  digitalWrite(PIN_CS, LOW);
  bool st = (sensor == S_LIS || sensor == S_DSH);
  SPI.transfer((st ? LIS_FIFO_SRC : 0x39) | 0x80);
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  if (st) return (v & 0x40) ? 32 : (v & 0x1F);   // OVRN = full (32)
  return v & 0x3F;
}

inline int16_t lisTo256(uint8_t lo, uint8_t hi) {   // LIS3DH 12-bit, 4 mg per step -> 256 steps per g
  int32_t v = ((int16_t)(lo | (hi << 8)) >> 4) * 1024;
  return (int16_t)((v >= 0 ? v + 500 : v - 500) / 1000);
}

inline int16_t dshTo256(uint8_t lo, uint8_t hi) {   // LIS3DSH 16-bit at +-8 g, 0.24 mg per step -> 256 per g
  int32_t v = (int16_t)(lo | (hi << 8)) * 6144;
  return (int16_t)((v >= 0 ? v + 50000 : v - 50000) / 100000);
}

inline void readSample(int16_t* xyz) {  // one reading (out of the FIFO when it is on), 256 steps per g
  // bit 7 = read. ADXL345 / LIS3DH: bit 6 = next registers too. LIS3DSH steps on by itself.
  uint8_t first = sensor == S_DSH ? (LIS_OUT | 0x80) : sensor == S_LIS ? (LIS_OUT | 0xC0) : (0x32 | 0xC0);
  uint8_t tx[7] = {first, 0, 0, 0, 0, 0, 0};
  uint8_t rx[7];
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, 7);
  digitalWrite(PIN_CS, HIGH);
  if (sensor == S_LIS) {
    for (int a = 0; a < 3; a++) xyz[a] = lisTo256(rx[1 + 2 * a], rx[2 + 2 * a]);
  } else if (sensor == S_DSH) {
    for (int a = 0; a < 3; a++) xyz[a] = dshTo256(rx[1 + 2 * a], rx[2 + 2 * a]);
  } else {
    xyz[0] = (int16_t)(rx[1] | (rx[2] << 8));
    xyz[1] = (int16_t)(rx[3] | (rx[4] << 8));
    xyz[2] = (int16_t)(rx[5] | (rx[6] << 8));
    delayMicroseconds(5);              // the ADXL345 FIFO needs 5 us to move the next reading up
  }
}

bool idOk(Sensor s) {                  // chip ID right 10 times in a row (tests SCL, SDO, CS, power)
  for (int i = 0; i < 10; i++) {
    if (s == S_ADXL && readReg(AX_DEVID) != AX_ID) return false;
    if (s == S_LIS && readReg(LIS_WHO) != LIS_ID) return false;
    if (s == S_DSH && readReg(LIS_WHO) != DSH_ID) return false;
  }
  return true;
}

bool writeOk(Sensor s) {               // write a register and read it back (tests SDA)
  const uint8_t reg = (s == S_LIS) ? LIS_REF : (s == S_DSH) ? DSH_OFF_X : 0x1E;   // offset/reference registers: safe to change
  bool ok = true;
  const uint8_t tests[2] = {0x5A, 0xA5};
  for (uint8_t v : tests) {
    writeReg(reg, v);
    if (readReg(reg) != v) ok = false;
  }
  writeReg(reg, 0x00);
  return ok;
}

void average(float* m, int n) {        // average of n readings at 100 readings/s
  m[0] = m[1] = m[2] = 0;
  int16_t v[3];
  for (int i = 0; i < n; i++) {
    delay(12);
    SPI.beginTransaction(spiSet);
    readSample(v);
    SPI.endTransaction();
    for (int a = 0; a < 3; a++) m[a] += v[a];
  }
  for (int a = 0; a < 3; a++) m[a] /= n;
}

void selfCheckADXL() {                 // keep the probe still for 1 second
  writeReg(0x2D, 0x00);
  writeReg(0x38, 0x00);                // FIFO off
  writeReg(0x2C, 0x0A);                // 100 readings per second
  writeReg(0x31, 0x0B);
  writeReg(0x2D, 0x08);                // measure
  delay(100);
  float a[3], b[3];
  average(a, 20);
  float g = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) / LSB_PER_G;
  bool gOk = g > 0.8f && g < 1.2f;
  Serial.printf("  Gravity: x %.2f  y %.2f  z %.2f g, total %.2f g: %s\n",
                a[0] / LSB_PER_G, a[1] / LSB_PER_G, a[2] / LSB_PER_G, g,
                gOk ? "OK" : "looks wrong (should be about 1.00)");
  writeReg(0x31, 0x8B);                // self-test on: the chip pushes its own mass
  delay(100);
  average(b, 20);
  writeReg(0x31, 0x0B);                // self-test off
  delay(50);
  float dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
  bool stOk = dx > 30 && dy < -30 && dz > 40;
  Serial.printf("  Self-test: x %+.0f  y %+.0f  z %+.0f steps: %s\n", dx, dy, dz,
                stOk ? "PASSED (the chip works)" : "not clear (keep it still; if this repeats, the chip may be damaged)");
}

void lisReadG(float* g, float gPerStep) {   // newest LIS3DH / LIS3DSH reading in g (FIFO off)
  uint8_t tx[7] = {(uint8_t)(LIS_OUT | (sensor == S_DSH ? 0x80 : 0xC0)), 0, 0, 0, 0, 0, 0};
  uint8_t rx[7];
  SPI.beginTransaction(spiSet);
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, 7);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  for (int a = 0; a < 3; a++) {
    int16_t raw = (int16_t)(rx[1 + 2 * a] | (rx[2 + 2 * a] << 8));
    g[a] = (sensor == S_DSH ? raw : (raw >> 4)) * gPerStep;   // LIS3DSH 16-bit, LIS3DH 12-bit
  }
}

void lisAverage(float* m, int n) {
  m[0] = m[1] = m[2] = 0;
  float g[3];
  for (int i = 0; i < n; i++) {
    delay(12);
    lisReadG(g, sensor == S_DSH ? 0.00006f : 0.001f);     // both at +-2 g
    for (int a = 0; a < 3; a++) m[a] += g[a];
  }
  for (int a = 0; a < 3; a++) m[a] /= n;
}

void selfCheckLIS() {                  // LIS3DH or LIS3DSH; keep the probe still for 1 second
  writeReg(LIS_FIFO_CTRL, 0x00);       // FIFO off
  if (sensor == S_DSH) {
    writeReg(DSH_REG6, 0x10);          // FIFO off, registers step on by themselves
    writeReg(DSH_REG4, 0x6F);          // 100 readings per second, block update, X Y Z on
    writeReg(DSH_REG5, 0x00);          // +-2 g: 0.06 mg per step
  } else {
    writeReg(LIS_REG5, 0x00);
    writeReg(LIS_REG1, 0x57);          // 100 readings per second, X Y Z on
    writeReg(LIS_REG4, 0x88);          // block update, 12-bit, +-2 g: 1 mg per step
  }
  delay(100);
  float a[3], b[3];
  lisAverage(a, 20);
  float g = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
  Serial.printf("  Gravity: x %.2f  y %.2f  z %.2f g, total %.2f g: %s\n", a[0], a[1], a[2], g,
                (g > 0.8f && g < 1.2f) ? "OK" : "looks wrong (should be about 1.00)");
  if (sensor == S_DSH) writeReg(DSH_REG5, 0x02); else writeReg(LIS_REG4, 0x88 | 0x02);   // self-test on
  delay(100);
  lisAverage(b, 20);
  if (sensor == S_DSH) writeReg(DSH_REG5, 0x00); else writeReg(LIS_REG4, 0x88);          // self-test off
  delay(100);
  bool ok = true;
  float d[3];
  for (int i = 0; i < 3; i++) {
    d[i] = b[i] - a[i];
    if (fabsf(d[i]) < 0.05f || fabsf(d[i]) > 1.6f) ok = false;   // datasheet: about 0.07 to 1.4 g
  }
  Serial.printf("  Self-test: x %+.2f  y %+.2f  z %+.2f g: %s\n", d[0], d[1], d[2],
                ok ? "PASSED (the chip works)" : "not clear (keep it still; if this repeats, the chip may be damaged)");
}

// Find the sensor (ADXL345 or LIS3DH), pick the SPI speed, start fast recording. loud = print the details.
bool sensorStart(bool loud) {
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  spiHz = 0;
  sensor = S_NONE;
  uint8_t firstAx = 0, firstLis = 0;
  bool idSeen = false, writeBad = false;
  for (uint32_t hz : SPEEDS) {
    spiSet = SPISettings(hz, MSBFIRST, SPI_MODE3);
    // (no writes before the chip is known: ST chips must not have reserved registers written)
    uint8_t ax = readReg(AX_DEVID), lis = readReg(LIS_WHO);
    if (hz == SPEEDS[0]) { firstAx = ax; firstLis = lis; }
    Sensor s = idOk(S_ADXL) ? S_ADXL : idOk(S_LIS) ? S_LIS : idOk(S_DSH) ? S_DSH : S_NONE;
    if (s == S_NONE) continue;
    idSeen = true;
    if (!writeOk(s)) { writeBad = true; continue; }
    spiHz = hz;
    sensor = s;
    break;
  }
  if (!spiHz) {
    spiSet = SPISettings(500000, MSBFIRST, SPI_MODE3);
    if (loud) {
      if (idSeen && writeBad)
        Serial.println("The sensor answers, but it cannot be written to: check the SDA wire (D10).");
      else
        Serial.printf("No sensor answering (ADXL345 ID 0x%02X should be 0xE5; LIS3DH / LIS3DSH ID 0x%02X should be 0x33 / 0x3F).\n"
                      "  0x00 or 0xFF: no answer. Check VCC, GND, CS (D3), SCL (D8), SDO (D9).\n", firstAx, firstLis);
    }
    return false;
  }
  if (loud) {
    Serial.printf("%s found, SPI at %.1f MHz\n", sensorName(), spiHz / 1e6);
    if (sensor == S_ADXL) selfCheckADXL(); else selfCheckLIS();
  }
  if (sensor == S_DSH) {
    writeReg(LIS_FIFO_CTRL, 0x00);     // FIFO bypass (empties it)
    writeReg(DSH_REG6, 0x10);
    writeReg(DSH_REG4, 0x97);          // 1600 readings per second, X Y Z on
    writeReg(DSH_REG5, 0x18);          // +-8 g, filter 800 Hz
    writeReg(DSH_REG6, 0x50);          // FIFO on, registers step on by themselves
    writeReg(LIS_FIFO_CTRL, 0x40);     // stream mode
  } else if (sensor == S_LIS) {
    writeReg(LIS_FIFO_CTRL, 0x00);     // FIFO bypass (empties it)
    writeReg(LIS_REG1, 0x97);          // 1344 readings per second, X Y Z on
    writeReg(LIS_REG4, LIS_REG4_FAST); // 12-bit, +-8 g
    writeReg(LIS_REG5, 0x40);          // FIFO on
    writeReg(LIS_FIFO_CTRL, 0x80);     // stream mode
  } else {
    writeReg(0x2D, 0x00);              // standby while setting up
    writeReg(0x31, 0x0B);
    writeReg(0x2C, 0x0F);              // 3200 readings per second
    writeReg(0x38, 0x00);              // FIFO off (empties it)
    writeReg(0x38, 0x80);              // FIFO on, stream mode
    writeReg(0x2D, 0x08);              // measure
  }
  delay(50);
  int late = 0;
  float r = captureOnce(late);
  if (r < 500) {
    if (loud) Serial.println("  The sensor answers but gives no readings. Press RESET to try again.");
    return false;
  }
  fsSensor = r;
  if (loud) Serial.printf("  %.1f readings per second%s\n", r, late ? " (FIFO overflowed)" : "");
  return true;
}

// Fill buf with N readings. Returns readings per second, 0 if the sensor stopped.
float captureOnce(int& late) {
  late = 0;
  int16_t junk[3];
  SPI.beginTransaction(spiSet);
  for (int i = 0; i < 33; i++) readSample(junk);        // throw away old readings
  // start: wait for a new reading to land, note the time
  uint8_t e0 = fifoCount(), e;
  uint32_t tw = micros();
  while ((e = fifoCount()) == e0) { if (micros() - tw > 5000) { SPI.endTransaction(); return 0; } }
  uint32_t t0 = micros();
  int eStart = e;
  int got = 0;
  uint32_t lastData = micros();
  while (got < N) {
    int n = fifoCount();
    if (n >= 32) late++;                // memory was full: some readings may be lost
    if (n == 0) {
      if (micros() - lastData > 5000) { SPI.endTransaction(); return 0; }
      continue;
    }
    lastData = micros();
    for (int k = 0; k < n && got < N; k++) readSample(buf[got++]);
  }
  // end: wait for the next new reading, note the time
  e0 = fifoCount();
  tw = micros();
  while ((e = fifoCount()) == e0) { if (micros() - tw > 5000) break; }
  uint32_t t1 = micros();
  int eEnd = e;
  SPI.endTransaction();
  float arrived = (float)(N + eEnd - eStart);
  return arrived * 1000000.0f / (float)(t1 - t0);
}

float capture(int& late) {
  UBaseType_t oldPrio = uxTaskPriorityGet(NULL);
  vTaskPrioritySet(NULL, 20);
  float fs = 0;
  for (int attempt = 0; attempt < 3; attempt++) {
    fs = captureOnce(late);
    if (fs <= 0 || late == 0) break;
  }
  vTaskPrioritySet(NULL, oldPrio);
  return fs;
}

// ---------------- simulated signal (no sensor) ----------------
// x: 0.5 g at 40 Hz, y: 0.2 g at 120 Hz, z: 1 g (gravity) + 0.1 g at 40 Hz, plus a little noise.
uint32_t rng = 12345;
double simCycles = 0;                  // where the 40 Hz wave is, in turns (0..1)

float noise() {                        // -0.5 .. 0.5
  rng = rng * 1664525u + 1013904223u;
  return ((rng >> 8) & 0xFFFF) / 65535.0f - 0.5f;
}

float simulate() {
  uint32_t t0 = millis();
  for (int i = 0; i < N; i++) {
    float w = (float)(2.0 * PI * (simCycles + i * (double)SIM_HZ / SIM_FS));
    float x = 0.50f * sinf(w) + 0.02f * noise();
    float y = 0.20f * sinf(3 * w + 0.5f) + 0.02f * noise();
    float z = 1.00f + 0.10f * sinf(w) + 0.02f * noise();
    buf[i][0] = (int16_t)lroundf(x * LSB_PER_G);
    buf[i][1] = (int16_t)lroundf(y * LSB_PER_G);
    buf[i][2] = (int16_t)lroundf(z * LSB_PER_G);
  }
  simCycles = fmod(simCycles + N * (double)SIM_HZ / SIM_FS, 1.0);
  uint32_t need = (uint32_t)(N * 1000.0f / SIM_FS);    // as long as a real recording takes
  while (millis() - t0 < need) delay(5);
  return SIM_FS;
}

void lookForSensor() {                 // while simulating: is the sensor there now?
  if (millis() - lastSensorLook < 5000) return;
  lastSensorLook = millis();
  spiSet = SPISettings(500000, MSBFIRST, SPI_MODE3);
  uint8_t who = readReg(LIS_WHO);
  if (readReg(AX_DEVID) != AX_ID && who != LIS_ID && who != DSH_ID) return;
  Serial.println("The sensor answered! Checking it...");
  if (sensorStart(true)) {
    mode = MODE_REAL;
    captureFails = 0;
    Serial.println("Now sending REAL data.");
  }
}

// ---------------- ESP-NOW ----------------
void handlePacket(const uint8_t* mac, const uint8_t* data, int len) {
  if (len < 2 || data[0] != MAGIC) return;
  if (data[1] == T_BEACON && len >= (int)sizeof(Beacon)) {
    if (!haveStation || memcmp(stationMac, mac, 6) != 0) {
      memcpy(newMac, mac, 6);
      stationNew = true;
    }
  } else if (data[1] == T_REPORT && len >= (int)sizeof(Report)) {
    memcpy(&lastReport, data, sizeof(Report));
    reportReady = true;
  }
}

#if ESP_IDF_VERSION_MAJOR >= 5
void onRecv(const esp_now_recv_info_t* info, const uint8_t* data, int len) { handlePacket(info->src_addr, data, len); }
#else
void onRecv(const uint8_t* mac, const uint8_t* data, int len) { handlePacket(mac, data, len); }
#endif

bool sendRaw(const void* p, size_t len) {
  for (int tries = 0; tries < 50; tries++) {
    esp_err_t e = esp_now_send(stationMac, (const uint8_t*)p, len);
    if (e == ESP_OK) return true;
    delay(2);                          // the send queue is full: wait a moment
  }
  return false;
}

void sendData(int p) {
  DataPkt d;
  d.magic = MAGIC;
  d.type = T_DATA;
  d.block = blockId;
  d.index = p;
  int first = p * PER_PKT;
  d.count = (first + PER_PKT <= N) ? PER_PKT : (N - first);
  memcpy(d.s, buf[first], d.count * 6);
  sendRaw(&d, 8 + d.count * 6);
  totalSent++;
}

void printMac(const uint8_t* m) {
  Serial.printf("%02X:%02X:%02X:%02X:%02X:%02X", m[0], m[1], m[2], m[3], m[4], m[5]);
}

const char* modeName() {
  return mode == MODE_REAL ? (sensor == S_DSH ? "REAL LIS3DSH" : sensor == S_LIS ? "REAL LIS3DH" : "REAL ADXL345")
                           : mode == MODE_SIM ? "SIMULATED" : "NO SENSOR";
}

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);             // on battery (no USB): never wait for the Serial Monitor
#endif
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, HIGH);
  pinMode(PIN_RF_ENABLE, OUTPUT);
  digitalWrite(PIN_RF_ENABLE, LOW);
  pinMode(PIN_RF_ANT, OUTPUT);
  digitalWrite(PIN_RF_ANT, LOW);        // LOW = built-in antenna, HIGH = U.FL connector
  delay(1800);                          // time for the USB serial to connect
  Serial.println("\nVibBox wireless probe: XIAO ESP32-C6 + ADXL345, LIS3DH or LIS3DSH v0.6");

  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);
  delay(50);
  if (sensorStart(true)) mode = MODE_REAL;
  else if (SIMULATE_IF_NO_SENSOR) {
    mode = MODE_SIM;
    Serial.printf("No sensor: sending a SIMULATED %.0f Hz signal to test the radio link.\n"
                  "  (Looking for the sensor again every 5 s.)\n", SIM_HZ);
  } else {
    mode = MODE_NONE;
    Serial.println("No sensor: nothing will be sent (SIMULATE_IF_NO_SENSOR is false).");
  }
  lastSensorLook = millis();

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  esp_wifi_set_ps(WIFI_PS_NONE);
  esp_wifi_set_channel(CHANNEL, WIFI_SECOND_CHAN_NONE);
  if (esp_now_init() != ESP_OK) { Serial.println("ESP-NOW did not start. Press RESET to restart."); return; }
  Serial.print("This probe: ");
  Serial.println(WiFi.macAddress());
  esp_now_register_recv_cb(onRecv);
  Serial.println("Waiting for the station...");
}

void loop() {
  if (stationNew) {
    stationNew = false;
    if (haveStation) esp_now_del_peer(stationMac);
    memcpy(stationMac, newMac, 6);
    esp_now_peer_info_t peer;
    memset(&peer, 0, sizeof(peer));
    memcpy(peer.peer_addr, stationMac, 6);
    peer.channel = 0;
    peer.encrypt = false;
    haveStation = (esp_now_add_peer(&peer) == ESP_OK);
    Serial.print("Found the station: ");
    printMac(stationMac);
    Serial.println();
  }
  if (mode != MODE_REAL) lookForSensor();
  if (!haveStation) {
    static uint32_t t = 0;
    digitalWrite(PIN_LED, (millis() % 1000) < 50 ? LOW : HIGH);   // short blink: waiting
    if (millis() - t > 2000) {
      t = millis();
      Serial.printf("[%s] Waiting for the station (is it on and running the station test?)\n", modeName());
    }
    delay(10);
    return;
  }
  digitalWrite(PIN_LED, HIGH);

  // 1. record one block (or make a simulated one)
  int late = 0;
  float fs = 0;
  if (mode == MODE_REAL) {
    fs = capture(late);
    if (fs <= 0) {
      captureFails++;
      Serial.println("The sensor stopped answering. Check the 6 wires.");
      if (captureFails >= 3 && SIMULATE_IF_NO_SENSOR) {
        mode = MODE_SIM;
        lastSensorLook = millis();
        Serial.println("Switching to SIMULATED data until the sensor answers again.");
      }
      delay(500);
      return;
    }
    captureFails = 0;
  } else if (mode == MODE_SIM) {
    fs = simulate();
  } else {
    static uint32_t t = 0;
    if (millis() - t > 5000) { t = millis(); Serial.println("[NO SENSOR] Nothing to send."); }
    delay(10);
    return;
  }
  blockId++;
  digitalWrite(PIN_LED, LOW);

  // 2. numbers the station will check against
  Info info;
  memset(&info, 0, sizeof(info));
  info.magic = MAGIC;
  info.type = T_INFO;
  info.block = blockId;
  info.n = N;
  info.packets = NPKT;
  info.perPkt = PER_PKT;
  info.lsbPerG = LSB_PER_G;
  info.fs = fs;
  for (int a = 0; a < 3; a++) {
    double m = 0, q = 0;
    for (int i = 0; i < N; i++) m += buf[i][a];
    m /= N;
    for (int i = 0; i < N; i++) { double d = buf[i][a] - m; q += d * d; }
    info.rms[a] = (float)(sqrt(q / N) / info.lsbPerG);
  }
  uint32_t sum = 0;
  for (int i = 0; i < N; i++) for (int a = 0; a < 3; a++) sum += (uint16_t)buf[i][a];
  info.sum = sum;

  // 3. send it
  reportReady = false;
  uint32_t tSend = millis();
  sendRaw(&info, sizeof(info));
  for (int p = 0; p < NPKT; p++) sendData(p);

  // 4. the station answers with the packets it missed; send those again (3 tries)
  int lostFirst = -1, resent = 0;
  bool ok = false;
  for (int round = 0; round < 4; round++) {
    uint32_t t0 = millis();
    while (!reportReady && millis() - t0 < 600) delay(1);
    if (!reportReady) break;
    reportReady = false;
    if (lastReport.block != blockId) continue;     // an old answer: wait for the next one
    if (lostFirst < 0) lostFirst = lastReport.missing;
    if (lastReport.missing == 0) { ok = true; break; }
    for (int p = 0; p < NPKT && p < 128; p++)
      if (lastReport.bits[p >> 3] & (1 << (p & 7))) { sendData(p); resent++; }
  }
  uint32_t tDone = millis() - tSend;
  digitalWrite(PIN_LED, HIGH);
  totalResent += resent;
  if (ok) blocksOk++; else blocksFailed++;

  Serial.printf("[%s] Block %u: %s | %.0f readings/s%s | sent in %lu ms | lost %d of %d, resent %d\n",
                modeName(), blockId, ok ? "station got it all" : "NOT complete (no answer from station)", fs,
                late ? " (FIFO overflowed)" : "", (unsigned long)tDone, lostFirst < 0 ? 0 : lostFirst, NPKT, resent);
  Serial.printf("   RMS x %.4f  y %.4f  z %.4f g   | so far: %lu ok, %lu failed\n",
                info.rms[0], info.rms[1], info.rms[2], (unsigned long)blocksOk, (unsigned long)blocksFailed);
  delay(200);
}
