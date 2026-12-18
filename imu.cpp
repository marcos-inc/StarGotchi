#include "imu.h"
#include "imu_fifo.h"
#include "pin_config.h"
#include <Wire.h>

// The QMI8658 is driven by plain register access, not SensorLib. SensorLib 0.5 ships TWO classes
// named SensorQMI8658 -- the deprecated header-only one that <SensorQMI8658.hpp> still gives you,
// and a new compiled one under sensor/imu/qmi8658/ -- so the linker mixed their vtables and the
// first virtual call in qmi.begin() jumped to a garbage address: a panic 1.3 s into every boot,
// right after the splash (funpack.90). Everything below already talked to the chip raw for the
// FIFO; now the setup and the plain reads do too, so no SensorLib version can break it again.
// The registers written are exactly what SensorLib 0.4.1's begin() + configAccelerometer(4G,
// 62.5 Hz) + enableAccelerometer() wrote.
#define QMI8658_L_SLAVE_ADDRESS 0x6B
#define QMI_WHOAMI 0x00          // reads 0x05
#define QMI_CTRL1 0x02           // bit 6: register address auto-increment
#define QMI_CTRL2 0x03           // accelerometer: bits 6:4 full scale, bits 3:0 output rate
#define QMI_CTRL5 0x06           // low-pass filters: bit 0 accelerometer LPF on, bits 2:1 its mode
#define QMI_CTRL7 0x08           // bit 0: accelerometer enabled
#define QMI_CTRL8 0x09           // bit 7: STATUSINT bit 7 is the CTRL9 handshake (ctrl9() relies on it)
#define QMI_STATUS0 0x2E         // bit 0: new accelerometer data
#define QMI_AX_L 0x35            // x, y, z as little-endian int16
#define QMI_RST_RESULT 0x4D      // reads 0x80 once a soft reset has finished
#define QMI_RESET 0x60           // write 0xB0 to soft-reset
#define QMI_ACC_4G (1 << 4)
// The output rate and the low-pass filter are in imu_fifo.h (QMI_ACC_ODR, QMI_ACC_LPF_MODE), where
// power_test checks them against the walking band.

static bool imuOk = false;

// Phase 36: every sample reaches the step detector. The main loop only gets
// round once a render frame (100-300 ms), so one read a pass threw most of the
// 62.5 Hz samples away and walks came out ~25% short. The chip's FIFO looked
// like the answer but on this board it returned garbage (0..2.5 g at rest) and
// each read took about a second. So a small task polls the plain data registers
// every 10 ms -- the same read that was always clean -- and queues each new
// sample with its own time. Wire's own locking was not enough here: the task
// garbled the loop's RTC and PMU reads, so every bus user holds i2cLock().
struct ImuSample { float x, y, z; uint32_t ms; };
static QueueHandle_t imuQ = nullptr;
static SemaphoreHandle_t i2cMx = nullptr;

void i2cLock() {
  if (!i2cMx) i2cMx = xSemaphoreCreateRecursiveMutex();   // first use is in setup(), one task
  if (i2cMx) xSemaphoreTakeRecursive(i2cMx, portMAX_DELAY);
}
void i2cUnlock() { if (i2cMx) xSemaphoreGiveRecursive(i2cMx); }
static volatile uint32_t imuDropped = 0;
static TaskHandle_t imuTaskH = nullptr;
static bool fifoOn = false;                 // FIFO regime: the sensor stores the samples, the poll task is suspended
static uint8_t fifoCtrl = 0;                // FIFO_CTRL as configured, with the read-mode bit clear
static uint32_t fifoLastT = 0;              // time given to the last FIFO sample (never goes back)
static uint32_t settleUntil = 0;            // samples before this time follow a FIFO switch: dropped (IMU_SETTLE_MS)
static volatile uint32_t fifoFails = 0, fifoTotal = 0;

static bool rawReg(uint8_t reg, uint8_t *buf, uint8_t n);
static bool rawPut(uint8_t reg, uint8_t v);

// One sample in g, if a new one is ready (STATUS0 bit 0), from the plain data registers. Under i2cLock.
static bool qmiRead(float &x, float &y, float &z) {
  uint8_t st = 0, b[6];
  if (!rawReg(QMI_STATUS0, &st, 1) || !(st & 0x01)) return false;
  if (!rawReg(QMI_AX_L, b, 6)) return false;
  float xyz[3];
  imuDecodeSample(b, xyz);
  x = xyz[0]; y = xyz[1]; z = xyz[2];
  return true;
}

static void imuTask(void *) {
  for (;;) {
    float x, y, z;
    i2cLock();
    bool got = qmiRead(x, y, z);
    i2cUnlock();
    if (got) {
      ImuSample s = { x, y, z, (uint32_t)millis() };
      if (xQueueSend(imuQ, &s, 0) != pdTRUE) imuDropped++;   // the loop stalled for ~2 s: drop, do not block
    }
    vTaskDelay(pdMS_TO_TICKS(10));
  }
}

// Soft reset, check it is a QMI8658, then the accelerometer alone at +-4 g and 62.5 Hz. Under i2cLock.
static bool qmiStart() {
  if (!rawPut(QMI_RESET, 0xB0)) return false;
  delay(2);                                   // the chip NACKs while it resets
  bool reset = false;
  uint8_t v = 0;
  for (uint32_t t0 = millis(); !reset && millis() - t0 < 500;) {
    if (rawReg(QMI_RST_RESULT, &v, 1) && v == 0x80) reset = true;
    else delay(10);
  }
  if (!reset) return false;
  if (!rawReg(QMI_CTRL1, &v, 1) || !rawPut(QMI_CTRL1, v | 0x40)) return false;
  if (!rawReg(QMI_WHOAMI, &v, 1) || v != 0x05) return false;
  if (!rawPut(QMI_CTRL8, 0x80)) return false;
  // 62.5 Hz is plenty for a walking gait (~2 Hz). 4 g covers a heavy footfall.
  if (!rawReg(QMI_CTRL2, &v, 1) || !rawPut(QMI_CTRL2, (v & 0x80) | QMI_ACC_4G | QMI_ACC_ODR)) return false;
  // The filter's corner is a share of the output rate. Mode 0 (2.66%) at the 31.25 Hz this used to
  // set cut off at 0.8 Hz, below walking pace: a shake on the board came through as a slow 0.07 g
  // wave, so the step detector never fired and the tilt games lagged.
  if (!rawReg(QMI_CTRL5, &v, 1) || !rawPut(QMI_CTRL5, (v & 0xF9) | (QMI_ACC_LPF_MODE << 1) | 0x01)) return false;
  if (!rawReg(QMI_CTRL7, &v, 1) || !rawPut(QMI_CTRL7, v | 0x01)) return false;
  return true;
}

bool imuBegin() {
  i2cLock();                      // creates the lock before the task exists
  imuOk = qmiStart();
  i2cUnlock();
  if (!imuOk) {
    Serial.println("QMI8658 not detected");
    return false;
  }
  imuQ = xQueueCreate(IMU_BATCH_MAX, sizeof(ImuSample));
  if (imuQ) xTaskCreatePinnedToCore(imuTask, "imu", 3072, nullptr, 1, &imuTaskH, 0);
  return true;
}

bool imuReadAccel(float &x, float &y, float &z) {
  if (!imuOk) return false;
  i2cLock();
  bool ok = qmiRead(x, y, z);
  i2cUnlock();
  return ok;
}

// ---- the sensor's FIFO (all of it under i2cLock) ----
// Raw register access: the library's reads are too long for the I2C controller's 32-byte FIFO.
static bool rawReg(uint8_t reg, uint8_t *buf, uint8_t n) {
  Wire.beginTransmission(QMI8658_L_SLAVE_ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)QMI8658_L_SLAVE_ADDRESS, (int)n) != n) return false;
  for (uint8_t k = 0; k < n; k++) buf[k] = Wire.read();
  return true;
}
static bool rawPut(uint8_t reg, uint8_t v) {
  Wire.beginTransmission(QMI8658_L_SLAVE_ADDRESS);
  Wire.write(reg);
  Wire.write(v);
  return Wire.endTransmission() == 0;
}
// a CTRL9 command with its handshake: STATUSINT bit 7 says done, then ACK
static bool ctrl9(uint8_t cmd) {
  if (!rawPut(0x0A, cmd)) return false;
  bool done = false;
  uint8_t st;
  for (int k = 0; k < 50 && !done; k++) {
    if (rawReg(0x2D, &st, 1) && (st & 0x80)) done = true;
    else delayMicroseconds(100);
  }
  rawPut(0x0A, 0x00);
  for (int k = 0; k < 50; k++) {
    if (rawReg(0x2D, &st, 1) && !(st & 0x80)) break;
    delayMicroseconds(100);
  }
  return done;
}

bool imuFifoActive() { return fifoOn; }
uint32_t imuFifoFailCount() { return fifoFails; }
uint32_t imuFifoSampleCount() { return fifoTotal; }

bool imuFifoEnter() {
  if (fifoOn) return true;
  if (!imuOk || !imuTaskH || fifoFails >= 8) return false;   // too many failures: stay on the poll task
  i2cLock();
  vTaskSuspend(imuTaskH);            // it cannot hold the lock while we do: it takes it only for a read
  // Set the FIFO mode straight in its register with the accelerometer left running: the library's
  // configFIFO() switches the accelerometer off and on, and its output rings for about a second after.
  bool ok = ctrl9(0x04) && rawPut(0x14, 0x0E);          // CTRL_CMD_RST_FIFO, then stream mode with 128 samples
  uint8_t c = 0;
  if (ok) ok = rawReg(0x14, &c, 1) && ((c & 0x03) == 0x02);
  if (ok) {
    fifoCtrl = c & 0x7F;
    fifoOn = true;
    fifoLastT = millis();
    settleUntil = fifoLastT + IMU_SETTLE_MS;
  } else {
    fifoFails++;
    rawPut(0x14, 0x00);
    vTaskResume(imuTaskH);
  }
  i2cUnlock();
  return fifoOn;
}

void imuFifoExit() {
  if (!fifoOn) return;
  i2cLock();
  rawPut(0x14, 0x00);                                // bypass: the plain data registers again
  vTaskResume(imuTaskH);
  fifoOn = false;
  settleUntil = millis() + IMU_SETTLE_MS;
  i2cUnlock();
}

// Everything the sensor stored since the last drain, oldest first. A failed read counts and returns
// what was decoded so far; the loop keeps going.
static uint8_t fifoDrain(float *xyz, uint32_t *ms, uint8_t max) {
  uint32_t now = millis();
  uint8_t got = 0;
  bool ok = true;
  i2cLock();
  uint8_t c[2];
  uint16_t n = 0;
  if (rawReg(0x15, c, 2)) n = imuFifoSamples(c[0], c[1]); else ok = false;
  if (n > max) n = max;
  if (ok && n) {
    ok = ctrl9(0x05);                                   // CTRL_CMD_REQ_FIFO: read mode (no samples enter meanwhile)
    uint8_t buf[IMU_FIFO_CHUNK_SAMPLES * 6];
    for (uint16_t i = 0; ok && i < n;) {
      uint8_t k = (n - i > IMU_FIFO_CHUNK_SAMPLES) ? IMU_FIFO_CHUNK_SAMPLES : (uint8_t)(n - i);
      if (!rawReg(0x17, buf, (uint8_t)(k * 6))) { ok = false; break; }
      for (uint8_t j = 0; j < k; j++, i++) {
        imuDecodeSample(buf + j * 6, xyz + got * 3);
        ms[got] = imuSampleTime(now, n, i, fifoLastT);
        fifoLastT = ms[got];
        got++;
      }
    }
    rawPut(0x14, fifoCtrl);                             // out of read mode: samples enter again
  }
  i2cUnlock();
  if (!ok) fifoFails++;
  fifoTotal += got;
  return got;
}

// drops the samples taken before settleUntil (a FIFO switch can make the output ring for a moment)
static uint8_t settleFilter(float *xyz, uint32_t *ms, uint8_t n) {
  if (!IMU_SETTLE_MS) return n;
  uint8_t w = 0;
  for (uint8_t i = 0; i < n; i++) {
    if ((int32_t)(ms[i] - settleUntil) < 0) continue;
    if (w != i) { xyz[w * 3] = xyz[i * 3]; xyz[w * 3 + 1] = xyz[i * 3 + 1]; xyz[w * 3 + 2] = xyz[i * 3 + 2]; ms[w] = ms[i]; }
    w++;
  }
  return w;
}

uint8_t imuReadBatch(float *xyz, uint32_t *ms, uint8_t max) {
  if (!imuOk || !max) return 0;
  if (fifoOn) return settleFilter(xyz, ms, fifoDrain(xyz, ms, max));
  if (!imuQ) {                                     // no task: one sample a pass, as before
    float x, y, z;
    if (!imuReadAccel(x, y, z)) return 0;
    xyz[0] = x; xyz[1] = y; xyz[2] = z; ms[0] = millis();
    return 1;
  }
  uint8_t n = 0;
  ImuSample s;
  while (n < max && xQueueReceive(imuQ, &s, 0) == pdTRUE) {
    xyz[n * 3] = s.x; xyz[n * 3 + 1] = s.y; xyz[n * 3 + 2] = s.z; ms[n] = s.ms;
    n++;
  }
  return settleFilter(xyz, ms, n);
}

bool imuFifoOn() { return imuQ != nullptr; }
uint32_t imuDroppedCount() { return imuDropped; }
