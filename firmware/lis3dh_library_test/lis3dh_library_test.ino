// LIS3DH test with the Adafruit library   v0.2  -  XIAO ESP32-C6 or the big ESP32 board
// A second check of the LIS3DH that uses the well-known Adafruit library instead of my own code.
// Shows X, Y, Z in g, 10 times a second:
//   Lying flat, chip side up:  Z about +1.00, X and Y about 0.00
//   Standing on an edge:       X or Y about +1.00 (that axis points up) or -1.00 (points down)
//
// 1. Arduino IDE: Sketch > Include Library > Manage Libraries... search "Adafruit LIS3DH",
//    click Install, and say "Install all" (it also needs Adafruit BusIO and Adafruit Unified Sensor).
// 2. Pick your board (it picks the pins by itself):
//      XIAO:          Tools > Board > esp32 > XIAO_ESP32C6, Tools > USB CDC On Boot: Enabled.
//      Big ESP32:     Tools > Board > esp32 > ESP32 Dev Module.
// 3. Serial Monitor or Serial Plotter at 115200.
//
// Wiring:
//   XIAO ESP32-C6:  LIS3DH VCC -> 3V3   GND -> GND   CS -> D3   SCL -> D8   SDA -> D10   SDO -> D9
//   Big ESP32:      LIS3DH VCC -> 3V3   GND -> GND   CS -> D5   SCL -> D18  SDA -> D23   SDO -> D19

#include <SPI.h>
#include <Adafruit_LIS3DH.h>
#include <Adafruit_Sensor.h>

#if CONFIG_IDF_TARGET_ESP32C6
const int PIN_SCK = 19, PIN_MISO = 20, PIN_MOSI = 18, PIN_CS = 21;   // XIAO D8, D9, D10, D3
#else                                  // big ESP32 board (ESP32 Dev Module)
const int PIN_SCK = 18, PIN_MISO = 19, PIN_MOSI = 23, PIN_CS = 5;    // D18, D19, D23, D5
#endif

Adafruit_LIS3DH lis = Adafruit_LIS3DH(PIN_CS, &SPI, 1000000);       // hardware SPI at 1 MHz

void setup() {
  Serial.begin(115200);
  delay(1500);                         // time for the USB serial to connect
  Serial.println("\nLIS3DH test with the Adafruit library v0.2");
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);   // the pins for this board

  while (!lis.begin()) {               // checks the chip ID (should be 0x33)
    Serial.printf("LIS3DH not found (chip ID 0x%02X, should be 0x33). Check the 6 wires. Trying again in 2 s...\n",
                  lis.getDeviceID());
    delay(2000);
  }
  Serial.println("LIS3DH found (chip ID 0x33)");
  lis.setRange(LIS3DH_RANGE_2_G);                     // +-2 g: best for the gravity test
  lis.setPerformanceMode(LIS3DH_MODE_HIGH_RESOLUTION); // 12-bit
  lis.setDataRate(LIS3DH_DATARATE_100_HZ);
  delay(100);
}

void loop() {
  sensors_event_t event;
  lis.getEvent(&event);                // acceleration in m/s2
  float x = event.acceleration.x / SENSORS_GRAVITY_STANDARD;
  float y = event.acceleration.y / SENSORS_GRAVITY_STANDARD;
  float z = event.acceleration.z / SENSORS_GRAVITY_STANDARD;
  float total = sqrtf(x * x + y * y + z * z);
  Serial.printf("X:%.3f\tY:%.3f\tZ:%.3f\ttotal:%.3f\n", x, y, z, total);
  delay(100);
}
