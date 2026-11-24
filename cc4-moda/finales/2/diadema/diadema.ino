// Equipo 2
//
// Arduino Nano + PCA9685 (I2C) + servos SG90. Sin sensor: cada servo va y
// viene despacio entre dos ángulos, con una curva suave (seno) para que
// arranque y frene sin golpes.
//
// Conexiones (ver diagrama.png):
//   PCA9685 SDA → A4      PCA9685 SCL → A5
//   PCA9685 VCC → 5 V     PCA9685 GND → GND
//   bornera V+ / GND del PCA9685 → 5 V del boost (corriente de los servos)
//   servo 0 → canal 0     servo 1 → canal 1  (café hacia el borde)
//
// Librería: Adafruit PWM Servo Driver Library (gestor de librerías).
//
// Para agregar servos: sumar una fila en la tabla SERVOS y conectarlo en el
// canal que diga ahí. El PCA9685 tiene 16 canales.

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pca = Adafruit_PWMServoDriver(0x40);

// Pulso del SG90 para 0° y 180°, en microsegundos.
// Si el servo no llega a los extremos o zumba ahí, ajustar.
const int PULSO_MIN = 500;
const int PULSO_MAX = 2400;

struct ServoLento {
  uint8_t canal;
  float minimo;      // ángulo de un extremo
  float maximo;      // ángulo del otro extremo
  float segundos;    // cuánto tarda en ir y volver (más = más lento)
  float desfase;     // 0–1: dónde arranca del ciclo, para que no vayan iguales
};

// canal, mínimo, máximo, segundos por ciclo, desfase
ServoLento SERVOS[] = {
  {0, 60, 120, 12.0, 0.0},
  {1, 60, 120, 16.0, 0.25},
};
const int NUM_SERVOS = sizeof(SERVOS) / sizeof(SERVOS[0]);

unsigned long ultimoPaso = 0;

void setup() {
  Serial.begin(115200);
  pca.begin();
  pca.setOscillatorFrequency(27000000);
  pca.setPWMFreq(50);                // servos: 50 Hz
  delay(10);
}

void loop() {
  unsigned long ahora = millis();
  if (ahora - ultimoPaso < 20) return;   // 50 veces por segundo
  ultimoPaso = ahora;

  float t = ahora / 1000.0;
  for (int i = 0; i < NUM_SERVOS; i++) {
    ServoLento &s = SERVOS[i];
    float fase = t / s.segundos + s.desfase;
    float k = 0.5 - 0.5 * cos(2 * PI * fase);       // 0 → 1 → 0, suave en los extremos
    float angulo = s.minimo + k * (s.maximo - s.minimo);
    mover(s.canal, angulo);
  }
}

void mover(uint8_t canal, float angulo) {
  angulo = constrain(angulo, 0, 180);
  int pulso = PULSO_MIN + (angulo / 180.0) * (PULSO_MAX - PULSO_MIN);
  pca.writeMicroseconds(canal, pulso);
}
