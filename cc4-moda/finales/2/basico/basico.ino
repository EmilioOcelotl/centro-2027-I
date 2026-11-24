// Equipo 2 · código básico
//
// Para echar a andar el proyecto: los dos servos van y vienen despacio,
// un grado a la vez, entre MINIMO y MAXIMO. El servo 1 va al revés del
// servo 0, como un espejo.
//
// Conexiones (ver diagrama.png):
//   PCA9685 SDA → A4      PCA9685 SCL → A5
//   PCA9685 VCC → 5 V     PCA9685 GND → GND
//   bornera V+ / GND del PCA9685 → 5 V del boost
//   servo 0 → canal 0     servo 1 → canal 1  (café hacia el borde)
//
// Librería: Adafruit PWM Servo Driver Library (gestor de librerías).

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pca = Adafruit_PWMServoDriver(0x40);

// ── ajustes ─────────────────────────────────────────────────────────────────

const int MINIMO = 60;     // ángulo de un extremo
const int MAXIMO = 120;    // ángulo del otro extremo
const int PAUSA = 40;      // milisegundos entre grado y grado: más = más lento
const int DESCANSO = 1000; // milisegundos quieto en cada extremo

// Pulso del SG90 para 0° y 180°, en microsegundos.
// Si el servo zumba o forcejea en un extremo, ajustar.
const int PULSO_MIN = 500;
const int PULSO_MAX = 2400;

// ── ─────────────────────────────────────────────────────────────────────────

void setup() {
  Serial.begin(115200);
  pca.begin();
  pca.setOscillatorFrequency(27000000);
  pca.setPWMFreq(50);              // servos: 50 Hz
  delay(10);

  mover(0, MINIMO);
  mover(1, MAXIMO);
  delay(DESCANSO);
  Serial.println("Listo");
}

void loop() {
  // de MINIMO a MAXIMO
  for (int angulo = MINIMO; angulo <= MAXIMO; angulo++) {
    mover(0, angulo);
    mover(1, MINIMO + MAXIMO - angulo);   // el otro, al revés
    delay(PAUSA);
  }
  delay(DESCANSO);

  // de regreso
  for (int angulo = MAXIMO; angulo >= MINIMO; angulo--) {
    mover(0, angulo);
    mover(1, MINIMO + MAXIMO - angulo);
    delay(PAUSA);
  }
  delay(DESCANSO);
}

// Mueve el servo de un canal a un ángulo (0–180).
void mover(int canal, int angulo) {
  angulo = constrain(angulo, 0, 180);
  int pulso = map(angulo, 0, 180, PULSO_MIN, PULSO_MAX);
  pca.writeMicroseconds(canal, pulso);
}
