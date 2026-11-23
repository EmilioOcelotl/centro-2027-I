// Equipo 1 · ojo que sigue la cara
//
// Arduino Nano + SEN0626 (I2C) + dos servos SG90.
// El sensor da la posición de la cara (X y Y); cada eje se convierte en
// un ángulo y los servos se acercan a ese ángulo poco a poco.
//
// Conexiones (ver diagrama.png):
//   SEN0626 D/T → A4 (SDA)     SEN0626 C/R → A5 (SCL)
//   SEN0626 VCC → 5V           SEN0626 GND → GND
//   4.7 kΩ de 3V3 a A4 y de 3V3 a A5
//   servo X (izquierda/derecha) → D9
//   servo Y (arriba/abajo)      → D10
//   servos: + y − directo del módulo TP4056 + boost (5 V)
//
// Librería: DFRobot_GestureFaceDetection (gestor de librerías de Arduino).
// El selector del sensor tiene que estar del lado I2C.

#include <Wire.h>
#include <Servo.h>
#include "DFRobot_GestureFaceDetection.h"

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_SERVO_X = 9;
const int PIN_SERVO_Y = 10;

// Rango de la cámara. La ficha dice 0–640 para la posición.
// Y no está claro: revisar en el monitor serial y corregir.
const int CAM_X_MIN = 0, CAM_X_MAX = 640;
const int CAM_Y_MIN = 0, CAM_Y_MAX = 480;

// Cuánto puede girar cada servo sin forzar el mecanismo del ojo.
const int X_MIN = 40, X_MAX = 140;
const int Y_MIN = 60, Y_MAX = 120;

// Si el ojo se va al lado contrario, cambiar a true.
const bool INVERTIR_X = true;    // la cámara ve en espejo
const bool INVERTIR_Y = false;

// Suavizado: qué fracción del camino recorre el ojo en cada paso (0–1).
const float SUAVIDAD = 0.12;

// Si no hay cara durante este tiempo, el ojo regresa al centro.
const unsigned long SIN_CARA_MS = 3000;

// ── ─────────────────────────────────────────────────────────────────────────

DFRobot_GestureFaceDetection_I2C sensor(0x72);
Servo servoX, servoY;

float angX = 90, angY = 90;          // dónde está el ojo
float metaX = 90, metaY = 90;        // a dónde quiere ir
unsigned long ultimaCara = 0;
unsigned long ultimaLectura = 0;
unsigned long ultimoPaso = 0;

void setup() {
  Serial.begin(115200);

  servoX.attach(PIN_SERVO_X);
  servoY.attach(PIN_SERVO_Y);
  servoX.write(90);
  servoY.write(90);

  delay(5000);                       // el sensor tarda en arrancar

  while (!sensor.begin(&Wire)) {
    Serial.println("No encuentro el sensor: revisar cables y selector I2C");
    delay(1000);
  }

  // Wire.begin() enciende resistencias internas hacia 5 V en A4 y A5.
  // Las apagamos: el bus queda en 3.3 V con las dos de 4.7 kΩ.
  digitalWrite(SDA, LOW);
  digitalWrite(SCL, LOW);

  sensor.setFaceDetectThres(60);
  Serial.println("Sensor listo");
}

void loop() {
  unsigned long ahora = millis();

  // leer el sensor 10 veces por segundo
  if (ahora - ultimaLectura >= 100) {
    ultimaLectura = ahora;

    if (sensor.getFaceNumber() > 0) {
      int x = sensor.getFaceLocationX();
      int y = sensor.getFaceLocationY();
      ultimaCara = ahora;

      metaX = convertir(x, CAM_X_MIN, CAM_X_MAX, X_MIN, X_MAX, INVERTIR_X);
      metaY = convertir(y, CAM_Y_MIN, CAM_Y_MAX, Y_MIN, Y_MAX, INVERTIR_Y);

      Serial.print("cara x=");  Serial.print(x);
      Serial.print(" y=");      Serial.print(y);
      Serial.print("  ángulos "); Serial.print((int)metaX);
      Serial.print(", ");       Serial.println((int)metaY);
    } else if (ahora - ultimaCara > SIN_CARA_MS) {
      metaX = (X_MIN + X_MAX) / 2;
      metaY = (Y_MIN + Y_MAX) / 2;
    }
  }

  // mover los servos 50 veces por segundo, un poco cada vez
  if (ahora - ultimoPaso >= 20) {
    ultimoPaso = ahora;
    angX += (metaX - angX) * SUAVIDAD;
    angY += (metaY - angY) * SUAVIDAD;
    servoX.write((int)angX);
    servoY.write((int)angY);
  }
}

float convertir(int valor, int camMin, int camMax, int angMin, int angMax, bool invertir) {
  valor = constrain(valor, camMin, camMax);
  float t = (float)(valor - camMin) / (camMax - camMin);
  if (invertir) t = 1.0 - t;
  return angMin + t * (angMax - angMin);
}
