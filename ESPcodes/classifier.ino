#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <ai_boss_fight_inferencing.h>
#include <string.h>
Adafruit_MPU6050 mpu;
static float features[EI_CLASSIFIER_DSP_INPUT_FRAME_SIZE];
int raw_feature_get_data(size_t offset, size_t length, float *out_ptr)
{
  memcpy(out_ptr, features + offset, length * sizeof(float));
  return 0;
}
void setup()
{
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  if (!mpu.begin(0x68, &Wire))
  {
    Serial.println("ERROR: Sensor initialization failed!");
    while (1)
      delay(100);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  Serial.println("AI BOSS FIGHT - LIVE GESTURE RECOGNITION");
  Serial.println("PUNCH / DODGE / BLOCK / SPECIAL / IDLE");
}
void loop()
{
  const size_t sample_count = EI_CLASSIFIER_RAW_SAMPLE_COUNT;
  const size_t axes = EI_CLASSIFIER_RAW_SAMPLES_PER_FRAME;
  if (axes != 6 ||
      sample_count * axes != EI_CLASSIFIER_DSP_INPUT_FRAME_SIZE)
  {
    Serial.println("ERROR: Model input size mismatch.");
    delay(1000);
    return;
  }
  Serial.println("Collecting gesture...");
  for (size_t i = 0; i < sample_count; i++)
  {
    sensors_event_t accel, gyro, temp;
    mpu.getEvent(&accel, &gyro, &temp);
    size_t k = i * axes;
    features[k] = accel.acceleration.x;
    features[k + 1] = accel.acceleration.y;
    features[k + 2] = accel.acceleration.z;
    features[k + 3] = gyro.gyro.x;
    features[k + 4] = gyro.gyro.y;
    features[k + 5] = gyro.gyro.z;
    delay(EI_CLASSIFIER_INTERVAL_MS);
  }
  signal_t signal;
  signal.total_length = EI_CLASSIFIER_DSP_INPUT_FRAME_SIZE;
  signal.get_data = &raw_feature_get_data;
  ei_impulse_result_t result = {0};
  EI_IMPULSE_ERROR err = run_classifier(&signal, &result, false);
  if (err != EI_IMPULSE_OK)
  {
    Serial.print("Classification error: ");
    Serial.println((int)err);
    delay(500);
    return;
  }
  Serial.println("Predictions:");
  float best_score = 0.0f;
  const char *best_label = "uncertain";
  for (size_t i = 0; i < EI_CLASSIFIER_LABEL_COUNT; i++)
  {
    float score = result.classification[i].value;
    Serial.print(result.classification[i].label);
    Serial.print(": ");
    Serial.println(score, 4);
    if (score > best_score)
    {
      best_score = score;
      best_label = result.classification[i].label;
    }
  }
  Serial.println("----------------------------------------");
  if (best_score >= 0.40f)
  {
    if (strcmp(best_label, "punch") == 0)
      Serial.println("PUNCH");
    else if (strcmp(best_label, "dodge") == 0)
      Serial.println("DODGE");
    else if (strcmp(best_label, "block") == 0)
      Serial.println("BLOCK");
    else if (strcmp(best_label, "special") == 0)
      Serial.println("SPECIAL");
    else
      Serial.println("IDLE");
  }
  else
  {
    Serial.println("IDLE");
  }
  Serial.print("Best class: ");
  Serial.println(best_label);
  Serial.print("Confidence: ");
  Serial.println(best_score, 4);
  Serial.println("======================");
  delay(100);
}
