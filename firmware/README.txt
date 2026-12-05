VibBox wireless test (ESP-NOW), v0.4  -  results on a web page
==============================================================

Upload one sketch to each ESP32:
  vibbox_station_web_test  -> the station ESP32 (no wires). It makes its own Wi-Fi with the page.
  vibbox_probe_test        -> the probe ESP32 with the MPU on 6 jumper wires.
  vibbox_probe_adxl345_test -> the probe ESP32 with the ADXL345 (for the built probe).
                              Same pins: VCC->3V3 GND->GND CS->D5 SCL->D18 SDA->D23 SDO->D19
                              It reads 3200 times a second, so one block is about 1.3 s.
  vibbox_probe_xiao_c6     -> the wireless probe: XIAO ESP32-C6 + ADXL345, LIS3DH or LIS3DSH (v0.6, finds which).
                              Board XIAO_ESP32C6, USB CDC On Boot: Enabled.
                              No sensor answering? It sends a SIMULATED 40 Hz wave so you can
                              test the radio link and the page. It switches to real data by itself.
  (vibbox_station_test is the old Serial Monitor version. You don't need it.)

Quick sensor checks (no station needed, Serial Monitor 115200):
  adxl345_live_test        -> XIAO ESP32-C6 or the big ESP32 board: shows X, Y, Z in g live.
  lis3dh_live_test         -> the same for a LIS3DH or LIS3DSH board (finds which): same 6 wires and pins.
  lis3dh_library_test      -> LIS3DH check with the Adafruit LIS3DH library (install it first); XIAO or big ESP32.
  i2c_sensor_finder        -> the simplest check (I2C, same 6 wires as SPI): finds a LIS3DH, ADXL345 or MPU6050.
                              Flat, chip up: Z about +1.00. It picks the pins for the board you choose.
  xiao_adxl345_wire_finder -> XIAO ESP32-C6: if the chip ID is 0x00 or 0xFF, it tries every way
                              the 4 signal wires could be plugged in and tells you which wire is wrong.
  xiao_adxl345_doctor      -> XIAO ESP32-C6: pin check, SPI at 3 speeds, slow hand-made SPI, I2C.
  xiao_adxl345_doctor2     -> XIAO ESP32-C6: 4-wire SPI, 3-wire SPI and an I2C scan, with a verdict.
  Header pins only pushed into the XIAO (not soldered) do not connect: chip ID 0x00.

MPU wiring on the probe ESP32 (same pins as the VibBox v1.4 box):
  MPU VCC -> 3V3     MPU GND -> GND
  MPU SCL -> D18     MPU SDA -> D23
  MPU AD0 -> D19     MPU NCS -> D5
  (leave EDA, ECL, INT, FSYNC unconnected)

Steps
1. Arduino IDE: Tools > Board > ESP32 Dev Module.
2. Station ESP32: open vibbox_station_web_test (keep page.h in the same folder), Upload.
3. Probe ESP32: open vibbox_probe_test, Upload. Power it from USB, a charger or a power bank.
4. On the iPad, phone or laptop: join the Wi-Fi  VibTest  (password  vibration123)
   and open  http://192.168.4.1
   The page shows, every second:
     last block: packets received, how many were lost and sent again
     signal in dBm (good, weak, very weak)
     data check: MATCH means the data arrived exactly as recorded
     vibration level (RMS) worked out on both sides: the two rows must be the same
     biggest peak, a chart of the last 60 blocks, the waveform and the spectrum
5. Try: tap the sensor, hold it on a fan, walk away with the probe on a power bank.

What good looks like
   MATCH on every block, no red bars, signal -40 to -70 dBm.
   About -80 dBm is weak, below -90 it drops out.

The station still prints the same results on the Serial Monitor (115200).
If it won't compile, send the exact error and your ESP32 board version
(Tools > Board > Boards Manager > esp32).

Note: this test replaces whatever is on the station ESP32. If that board runs
VibBox v1.4, upload v1.4 again after the test.
