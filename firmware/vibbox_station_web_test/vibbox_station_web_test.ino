// VibBox wireless test: STATION with a web page   v0.2
// Works with vibbox_probe_test (v0.1) on the other ESP32, no change there.
//
// This ESP32 makes its own Wi-Fi:  name  VibTest   password  vibration123
// Join it with the iPad, phone or laptop and open  http://192.168.4.1
// The page updates every second: packets, signal, data check, level, waveform, spectrum.
// The Serial Monitor (115200) still prints the same results.
//
// Arduino IDE: Tools > Board > ESP32 Dev Module. Nothing to wire: just USB or a charger.

#include <WiFi.h>
#include <WebServer.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include <esp_idf_version.h>
#include <math.h>
#include "page.h"

const char* AP_NAME = "VibTest";
const char* AP_PASS = "vibration123";
const int PIN_LED = 2;
const int CHANNEL = 1;            // must be the same on the probe
const int NMAX = 4096;
const int PER_PKT = 40;
const int MAXPKT = 128;
const int NSPEC = 512;            // spectrum points sent to the page
const int NWAVE = 512;            // waveform points sent to the page
const int NHIST = 60;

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
  uint8_t bits[16];
};

WebServer server(80);
const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
int16_t rx[NMAX][3];
float re[NMAX], im[NMAX];

// filled by the receive callback
volatile bool blockActive = false;
volatile uint16_t curBlock = 0, nPackets = 0, gotCount = 0;
volatile uint32_t lastPktMs = 0, lastAnyMs = 0;
volatile int8_t lastRssi = 0;
volatile bool probeNew = false;
uint8_t gotBits[16];
Info info;
uint8_t probeMac[6], newMac[6];
bool haveProbe = false;

// used by loop()
uint16_t countAtLastReport = 0xFFFF;
int lostFirst = -1;
uint32_t blocksOk = 0, blocksFailed = 0, pktsExpected = 0, pktsLostFirst = 0, badChecks = 0;

// results of the last good block, for the page
struct Result {
  bool valid;
  uint16_t block, got, total, lsb;
  int lostFirst, rssi, peakAxis;
  float fs, rmsHere[3], rmsProbe[3], peakF, peakA, df;
  bool match;
} res;
float spec[3][NSPEC];
int16_t wave[3][NWAVE];
struct Hist { int8_t rssi; int16_t lost; bool ok; } hist[NHIST];
int histCount = 0;

void addHist(int rssi, int lost, bool ok) {
  if (histCount == NHIST) { memmove(hist, hist + 1, sizeof(Hist) * (NHIST - 1)); histCount--; }
  hist[histCount].rssi = (int8_t)rssi;
  hist[histCount].lost = (int16_t)lost;
  hist[histCount].ok = ok;
  histCount++;
}

// ---------------- ESP-NOW receive ----------------
void handlePacket(const uint8_t* mac, const uint8_t* data, int len, int rssi) {
  if (len < 2 || data[0] != MAGIC) return;
  lastAnyMs = millis();
  if (rssi) lastRssi = rssi;
  if (!haveProbe || memcmp(probeMac, mac, 6) != 0) { memcpy(newMac, mac, 6); probeNew = true; }
  if (data[1] == T_INFO && len >= (int)sizeof(Info)) {
    const Info* in = (const Info*)data;
    if (blockActive && in->block == curBlock) return;
    memcpy(&info, data, sizeof(Info));
    if (info.n > NMAX) info.n = NMAX;
    curBlock = info.block;
    nPackets = info.packets > MAXPKT ? MAXPKT : info.packets;
    memset(gotBits, 0, sizeof(gotBits));
    gotCount = 0;
    lastPktMs = millis();
    blockActive = true;
  } else if (data[1] == T_DATA && len >= 8) {
    const DataPkt* d = (const DataPkt*)data;
    if (!blockActive || d->block != curBlock || d->index >= nPackets) return;
    if (gotBits[d->index >> 3] & (1 << (d->index & 7))) { lastPktMs = millis(); return; }
    int first = d->index * PER_PKT;
    int cnt = d->count;
    if (cnt > PER_PKT || len < 8 + cnt * 6 || first + cnt > NMAX) return;
    memcpy(rx[first], d->s, cnt * 6);
    gotBits[d->index >> 3] |= (1 << (d->index & 7));
    gotCount = gotCount + 1;
    lastPktMs = millis();
  }
}

#if ESP_IDF_VERSION_MAJOR >= 5
void onRecv(const esp_now_recv_info_t* inf, const uint8_t* data, int len) {
  handlePacket(inf->src_addr, data, len, inf->rx_ctrl ? inf->rx_ctrl->rssi : 0);
}
#else
void onRecv(const uint8_t* mac, const uint8_t* data, int len) { handlePacket(mac, data, len, 0); }
#endif

void addPeer(const uint8_t* mac) {
  esp_now_peer_info_t peer;
  memset(&peer, 0, sizeof(peer));
  memcpy(peer.peer_addr, mac, 6);
  peer.channel = 0;
  peer.ifidx = WIFI_IF_STA;
  peer.encrypt = false;
  esp_now_add_peer(&peer);
}

void sendReport() {
  Report r;
  memset(&r, 0, sizeof(r));
  r.magic = MAGIC;
  r.type = T_REPORT;
  r.block = curBlock;
  uint16_t miss = 0;
  for (int p = 0; p < nPackets; p++)
    if (!(gotBits[p >> 3] & (1 << (p & 7)))) { r.bits[p >> 3] |= (1 << (p & 7)); miss++; }
  r.missing = miss;
  if (lostFirst < 0) lostFirst = miss;
  esp_now_send(probeMac, (const uint8_t*)&r, sizeof(r));
}

// ---------------- maths ----------------
void fft(float* xr, float* xi, int n) {
  for (int i = 1, j = 0; i < n; i++) {
    int bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { float t = xr[i]; xr[i] = xr[j]; xr[j] = t; t = xi[i]; xi[i] = xi[j]; xi[j] = t; }
  }
  for (int len = 2; len <= n; len <<= 1) {
    float ang = -2.0f * (float)M_PI / len;
    float wr = cosf(ang), wi = sinf(ang);
    for (int i = 0; i < n; i += len) {
      float cr = 1, ci = 0;
      for (int k = 0; k < len / 2; k++) {
        int a = i + k, b = i + k + len / 2;
        float tr = xr[b] * cr - xi[b] * ci, ti = xr[b] * ci + xi[b] * cr;
        xr[b] = xr[a] - tr; xi[b] = xi[a] - ti;
        xr[a] += tr; xi[a] += ti;
        float nc = cr * wr - ci * wi;
        ci = cr * wi + ci * wr;
        cr = nc;
      }
    }
  }
}

// spectrum of one axis into spec[axis] (peak g, NSPEC points), returns the biggest peak above 5 Hz
float spectrumOf(int axis, int n, float fs, float lsb, float& amp) {
  double m = 0;
  for (int i = 0; i < n; i++) m += rx[i][axis];
  m /= n;
  float wsum = 0;
  for (int i = 0; i < n; i++) {
    float w = 0.5f - 0.5f * cosf(2.0f * (float)M_PI * i / (n - 1));
    re[i] = (float)(rx[i][axis] - m) / lsb * w;
    im[i] = 0;
    wsum += w;
  }
  fft(re, im, n);
  int half = n / 2, group = half / NSPEC;
  if (group < 1) group = 1;
  int kmin = (int)(5.0f * n / fs) + 1, best = kmin;
  float bestA = 0;
  for (int j = 0; j < NSPEC; j++) spec[axis][j] = 0;
  for (int k = 1; k < half; k++) {
    float a = 2.0f * sqrtf(re[k] * re[k] + im[k] * im[k]) / wsum;
    int j = k / group;
    if (j < NSPEC && a > spec[axis][j]) spec[axis][j] = a;
    if (k >= kmin && a > bestA) { bestA = a; best = k; }
  }
  res.df = group * fs / n;
  amp = bestA;
  return best * fs / n;
}

void processBlock() {
  int n = info.n;
  float lsb = info.lsbPerG ? info.lsbPerG : 4096;
  for (int a = 0; a < 3; a++) {
    double m = 0, q = 0;
    for (int i = 0; i < n; i++) m += rx[i][a];
    m /= n;
    for (int i = 0; i < n; i++) { double d = rx[i][a] - m; q += d * d; }
    res.rmsHere[a] = (float)(sqrt(q / n) / lsb);
    res.rmsProbe[a] = info.rms[a];
    for (int i = 0; i < NWAVE && i < n; i++) wave[a][i] = (int16_t)(rx[i][a] - m);
  }
  uint32_t sum = 0;
  for (int i = 0; i < n; i++) for (int a = 0; a < 3; a++) sum += (uint16_t)rx[i][a];
  res.match = (sum == info.sum);
  if (!res.match) badChecks++;
  res.peakA = 0;
  if ((n & (n - 1)) == 0) {
    for (int a = 0; a < 3; a++) {
      float amp;
      float f = spectrumOf(a, n, info.fs, lsb, amp);
      if (amp > res.peakA) { res.peakA = amp; res.peakF = f; res.peakAxis = a; }
    }
  }
  pktsExpected += nPackets;
  pktsLostFirst += (lostFirst > 0 ? lostFirst : 0);
  res.valid = true;
  res.block = curBlock;
  res.got = gotCount;
  res.total = nPackets;
  res.lostFirst = lostFirst;
  res.rssi = lastRssi;
  res.fs = info.fs;
  res.lsb = (uint16_t)lsb;
  addHist(lastRssi, lostFirst > 0 ? lostFirst : 0, true);

  Serial.printf("Block %u: %u/%u packets OK", curBlock, gotCount, nPackets);
  if (lostFirst > 0) Serial.printf(" (%d lost, sent again)", lostFirst);
  if (lastRssi) Serial.printf(" | signal %d dBm", lastRssi);
  Serial.printf(" | %.0f readings/s | %s\n", info.fs, res.match ? "MATCH" : "DIFFERENT");
  Serial.printf("   RMS x %.4f  y %.4f  z %.4f g | peak %.1f Hz %.4f g\n",
                res.rmsHere[0], res.rmsHere[1], res.rmsHere[2], res.peakF, res.peakA);
}

// ---------------- web page ----------------
void handleData() {
  String s;
  s.reserve(2600);
  float lostPct = pktsExpected ? 100.0f * pktsLostFirst / pktsExpected : 0;
  char b[420];
  snprintf(b, sizeof(b),
           "{\"haveProbe\":%s,\"ageMs\":%lu,\"valid\":%s,\"block\":%u,\"got\":%u,\"total\":%u,\"lostFirst\":%d,"
           "\"rssi\":%d,\"fs\":%.1f,\"match\":%s,\"ok\":%lu,\"failed\":%lu,\"lostPct\":%.3f,\"badChecks\":%lu,"
           "\"peakF\":%.2f,\"peakA\":%.5f,\"peakAxis\":%d,",
           haveProbe ? "true" : "false", (unsigned long)(millis() - lastAnyMs), res.valid ? "true" : "false",
           res.block, res.got, res.total, res.lostFirst, res.rssi, res.fs, res.match ? "true" : "false",
           (unsigned long)blocksOk, (unsigned long)blocksFailed, lostPct, (unsigned long)badChecks,
           res.peakF, res.peakA, res.peakAxis);
  s += b;
  snprintf(b, sizeof(b), "\"rmsHere\":[%.5f,%.5f,%.5f],\"rmsProbe\":[%.5f,%.5f,%.5f],\"hist\":[",
           res.rmsHere[0], res.rmsHere[1], res.rmsHere[2], res.rmsProbe[0], res.rmsProbe[1], res.rmsProbe[2]);
  s += b;
  for (int i = 0; i < histCount; i++) {
    snprintf(b, sizeof(b), "%s{\"rssi\":%d,\"lost\":%d,\"ok\":%s}", i ? "," : "", hist[i].rssi, hist[i].lost,
             hist[i].ok ? "true" : "false");
    s += b;
  }
  s += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", s);
}

void handlePlot() {
  if (!res.valid) { server.send(200, "application/json", "{}"); return; }
  String s;
  s.reserve(30000);
  char b[48];
  snprintf(b, sizeof(b), "{\"fs\":%.2f,\"lsb\":%u,\"df\":%.4f,\"wave\":[", res.fs, res.lsb, res.df);
  s += b;
  for (int a = 0; a < 3; a++) {
    s += a ? ",[" : "[";
    for (int i = 0; i < NWAVE; i++) { s += (int)wave[a][i]; if (i < NWAVE - 1) s += ','; }
    s += ']';
  }
  s += "],\"spec\":[";
  for (int a = 0; a < 3; a++) {
    s += a ? ",[" : "[";
    for (int j = 0; j < NSPEC; j++) {
      snprintf(b, sizeof(b), "%.5f", spec[a][j]);
      s += b;
      if (j < NSPEC - 1) s += ',';
    }
    s += ']';
  }
  s += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", s);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  pinMode(PIN_LED, OUTPUT);
  Serial.println("\nVibBox wireless test: STATION with web page v0.2");
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAP(AP_NAME, AP_PASS, CHANNEL);
  esp_wifi_set_ps(WIFI_PS_NONE);
  Serial.printf("Wi-Fi: %s / %s  ->  open http://%s\n", AP_NAME, AP_PASS, WiFi.softAPIP().toString().c_str());
  Serial.print("This station (for ESP-NOW): ");
  Serial.println(WiFi.macAddress());
  if (esp_now_init() != ESP_OK) { Serial.println("ESP-NOW did not start. Press EN to restart."); return; }
  esp_now_register_recv_cb(onRecv);
  addPeer(BROADCAST);
  server.on("/", []() { server.send_P(200, "text/html", PAGE); });
  server.on("/data", handleData);
  server.on("/plot", handlePlot);
  server.begin();
  Serial.println("Calling the probe...");
}

void loop() {
  server.handleClient();
  static uint32_t tBeacon = 0, tHint = 0;
  if (millis() - tBeacon > 500) {
    tBeacon = millis();
    Beacon b = {MAGIC, T_BEACON, (uint8_t)CHANNEL};
    esp_now_send(BROADCAST, (const uint8_t*)&b, sizeof(b));
  }
  if (probeNew) {
    probeNew = false;
    if (haveProbe) esp_now_del_peer(probeMac);
    memcpy(probeMac, newMac, 6);
    addPeer(probeMac);
    haveProbe = true;
    Serial.printf("Probe found: %02X:%02X:%02X:%02X:%02X:%02X\n",
                  probeMac[0], probeMac[1], probeMac[2], probeMac[3], probeMac[4], probeMac[5]);
  }
  if (blockActive) {
    static uint16_t lastBlockSeen = 0;
    if (curBlock != lastBlockSeen) {
      lastBlockSeen = curBlock;
      countAtLastReport = 0xFFFF;
      lostFirst = -1;
    }
    bool complete = (gotCount == nPackets);
    uint32_t quiet = millis() - lastPktMs;
    if (complete) {
      sendReport();
      digitalWrite(PIN_LED, HIGH);
      blocksOk++;
      processBlock();
      blockActive = false;
      digitalWrite(PIN_LED, LOW);
    } else if (quiet > 150 && gotCount != countAtLastReport) {
      countAtLastReport = gotCount;
      sendReport();
    } else if (quiet > 3000) {
      blocksFailed++;
      addHist(lastRssi, nPackets - gotCount, false);
      Serial.printf("Block %u FAILED: got %u of %u packets\n", curBlock, gotCount, nPackets);
      blockActive = false;
    }
  }
  if (millis() - lastAnyMs > 5000 && millis() - tHint > 5000) {
    tHint = millis();
    Serial.println(haveProbe ? "No data from the probe for 5 s" : "Still waiting for the probe");
  }
  delay(1);
}
