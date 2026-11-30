// VibBox wireless probe: XIAO ESP32-C6 + ADXL345 (sender)   v0.3
// Reads the ADXL345, records 4096 readings (1.3 seconds at 3200/s), and sends them to the
// station ESP32 over ESP-NOW. The station tells it which packets went missing,
// and the probe sends those again. Use vibbox_station_web_test on the other ESP32 (no change).
//
// Arduino IDE: Tools > Board > esp32 > XIAO_ESP32C6 (needs the esp32 boards version 3.x).
// Tools > USB CDC On Boot: Enabled. Serial Monitor at 115200.
//
// ADXL345 (GY-291 board) to the XIAO ESP32-C6:
//   VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9
//   (INT1, INT2 not needed)
// LiPo: red -> switch -> BAT+ pad, black -> BAT- pad (on the back of the XIAO; check the + and - marks).
// Power: USB-C, or the LiPo on the BAT pads (the XIAO charges it from USB-C).

#include <SPI.h>
#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include <esp_idf_version.h>

const int PIN_SCK = 19, PIN_MISO = 20, PIN_MOSI = 18, PIN_CS = 21;   // XIAO D8, D9, D10, D3
const int PIN_LED = 15;           // XIAO ESP32-C6 user LED (lights when LOW)
const int PIN_RF_ENABLE = 3, PIN_RF_ANT = 14;   // antenna switch: enable it, use the built-in antenna
const int CHANNEL = 1;            // must be the same on the station
const int N = 4096;               // readings per block
const int PER_PKT = 40;           // readings per packet (40 x 3 axes x 2 bytes = 240 bytes)
const int NPKT = (N + PER_PKT - 1) / PER_PKT;   // 103 packets per block

SPISettings spiSet(4000000, MSBFIRST, SPI_MODE3);    // ADXL345: up to 5 MHz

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
int rangeG = 16;
const uint16_t LSB_PER_G = 256;      // ADXL345 full resolution: 3.9 mg per step
float captureOnce(int& late);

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

inline uint8_t fifoCount() {           // call inside a transaction
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(0x39 | 0x80);
  uint8_t v = SPI.transfer(0x00) & 0x3F;
  digitalWrite(PIN_CS, HIGH);
  return v;
}

inline void readSample(int16_t* xyz) {  // one reading out of the FIFO
  uint8_t tx[7] = {0x32 | 0xC0, 0, 0, 0, 0, 0, 0};
  uint8_t rx[7];
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, 7);
  digitalWrite(PIN_CS, HIGH);
  xyz[0] = (int16_t)(rx[1] | (rx[2] << 8));
  xyz[1] = (int16_t)(rx[3] | (rx[4] << 8));
  xyz[2] = (int16_t)(rx[5] | (rx[6] << 8));
  delayMicroseconds(5);                // the FIFO needs 5 us to move the next reading up
}

bool setupSensor() {
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);
  delay(50);
  writeReg(0x31, 0x0B);                // 4-wire SPI, full resolution, +-16 g (256 per g)
  uint8_t id = readReg(0x00);
  bool ok = (id == 0xE5);
  Serial.printf("ADXL345 chip ID 0x%02X: %s\n", id, ok ? "OK" : "not answering (check the 6 wires)");
  if (!ok) return false;
  rangeG = 16;
  writeReg(0x2D, 0x00);                // standby while setting up
  writeReg(0x2C, 0x0F);                // 3200 readings per second
  writeReg(0x38, 0x00);                // FIFO off (empties it)
  writeReg(0x38, 0x80);                // FIFO on, stream mode
  writeReg(0x2D, 0x08);                // measure
  delay(50);
  int late = 0;
  float r = captureOnce(late);
  Serial.printf("  %.1f readings per second%s\n", r, late ? " (FIFO overflowed)" : "");
  if (r > 500) fsSensor = r;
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

void setup() {
  Serial.begin(115200);
  delay(300);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, HIGH);
  pinMode(PIN_RF_ENABLE, OUTPUT);
  digitalWrite(PIN_RF_ENABLE, LOW);
  pinMode(PIN_RF_ANT, OUTPUT);
  digitalWrite(PIN_RF_ANT, LOW);        // LOW = built-in antenna, HIGH = U.FL connector
  delay(1500);                          // time for the USB serial to connect
  Serial.println("\nVibBox wireless probe: XIAO ESP32-C6 + ADXL345 v0.3");
  if (!setupSensor()) Serial.println("Carrying on: the station will still see the link.");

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
  if (!haveStation) {
    static uint32_t t = 0;
    if (millis() - t > 2000) { t = millis(); Serial.println("Waiting for the station (is it on and running the station test?)"); }
    delay(10);
    return;
  }

  // 1. record one block
  int late = 0;
  float fs = capture(late);
  if (fs <= 0) { Serial.println("The sensor stopped answering. Check the 6 wires."); delay(1000); return; }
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

  Serial.printf("Block %u: %s | %.0f readings/s%s | sent in %lu ms | lost %d of %d, resent %d\n",
                blockId, ok ? "station got it all" : "NOT complete (no answer from station)", fs,
                late ? " (FIFO overflowed)" : "", (unsigned long)tDone, lostFirst < 0 ? 0 : lostFirst, NPKT, resent);
  Serial.printf("   RMS x %.4f  y %.4f  z %.4f g   | so far: %lu ok, %lu failed\n",
                info.rms[0], info.rms[1], info.rms[2], (unsigned long)blocksOk, (unsigned long)blocksFailed);
  delay(200);
}
