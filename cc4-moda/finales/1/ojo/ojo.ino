// Equipo 1
//
// Arduino Nano + SEN0626 (I2C) + dos servos SG90.
// Motor 1 (ojo): si el sensor detecta a una persona, la sigue de izquierda
// a derecha. Motor 2 (párpado): 🤚 abierto, puño cerrado, 🤚 abierto otra vez.
//
// El sensor no reconoce el puño. Sólo da cinco gestos, y cualquier otra cosa
// (un puño o ninguna mano) es 0. Por eso el puño es "había 🤚 y ya no está".
// También busca gestos sólo si ve una cara: cara y mano van juntas, entre
// 0.5 y 3 m, sin que la mano tape la cara.
//
// Conexiones (ver diagrama.png):
//   SEN0626 D/T → A4 (SDA)     SEN0626 C/R → A5 (SCL)
//   SEN0626 VCC → 5V           SEN0626 GND → GND
//   4.7 kΩ de 3V3 a A4 y de 3V3 a A5
//   motor 1, ojo     → D9   (servo X en el diagrama)
//   motor 2, párpado → D10  (servo Y en el diagrama)
//   servos: + y − directo del módulo TP4056 + boost (5 V)
//
// Librería: DFRobot_GestureFaceDetection (gestor de librerías de Arduino).
// El selector del sensor tiene que estar del lado I2C.

#include <Wire.h>
#include <Servo.h>
#include "DFRobot_GestureFaceDetection.h"

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_OJO = 9;
const int PIN_PARPADO = 10;

// Motor 1: cuánto puede girar sin forzar el mecanismo.
// Si el servo zumba o se calienta en un extremo, chocó: cerrar el rango.
const int OJO_MIN = 20, OJO_MAX = 160;
const bool INVERTIR_OJO = true;      // si el ojo se va al lado contrario, cambiar

// Qué parte de la imagen (0–640) recorre todo el giro del ojo. Entre más
// angosta, más se mueve el ojo con el mismo paso de la persona.
const int CARA_MIN = 160, CARA_MAX = 480;

// Motor 2: los dos ángulos del párpado. Probar con el mecanismo puesto.
const int PARPADO_ABIERTO = 45;
const int PARPADO_CERRADO = 135;

// Qué fracción del camino recorre cada motor en cada paso (0–1).
// 1.0 es de golpe: lo más rápido y lo más fuerte. El servo empuja según lo
// lejos que esté de su ángulo; con pasos chicos se mueve lento y sin fuerza.
const float SUAVIDAD_OJO = 0.50;
const float SUAVIDAD_PARPADO = 1.0;

// El ojo no responde a cambios menores que esto (grados), para no temblar
// con el ruido del sensor.
const float ZONA_MUERTA = 4;

// Lecturas seguidas para creer que la 🤚 apareció o desapareció.
// Con 1 responde antes, pero parpadea solo si el sensor falla una lectura.
const int LECTURAS_SEGUIDAS = 2;

// Si la 🤚 no regresa en este tiempo, la persona bajó la mano: se abre solo.
const unsigned long MAX_CERRADO_MS = 1500;

// Si no hay cara durante este tiempo, el ojo regresa al centro.
const unsigned long SIN_CARA_MS = 3000;

const int CONFIANZA_CARA = 60;       // 60–100
const int CONFIANZA_GESTO = 60;      // 60–100

const unsigned long LEER_CADA_MS = 80;
const unsigned long MOVER_CADA_MS = 20;

// ── ─────────────────────────────────────────────────────────────────────────

const uint16_t CAM_MAX = 640;        // rango de X, según la ficha
const uint16_t MAX_CARAS = 10;
const uint16_t GESTO_MAX = 5;        // 1 👍  2 👌  3 🤚  4 ✌  5 🤙
const uint16_t PALMA = 3;

DFRobot_GestureFaceDetection_I2C sensor(0x72);
Servo ojo, parpado;

const float OJO_CENTRO = (OJO_MIN + OJO_MAX) / 2.0;
float angOjo = OJO_CENTRO, metaOjo = OJO_CENTRO;
float angParpado = PARPADO_ABIERTO;

bool manoActiva = false;             // ya vimos una 🤚
bool cerrado = false;
int conPalma = 0, sinPalma = 0;      // lecturas seguidas de cada una

unsigned long cerradoDesde = 0;
unsigned long ultimaCara = 0;
unsigned long ultimaLectura = 0;
unsigned long ultimoPaso = 0;

void setup() {
  Serial.begin(115200);

  // el ángulo va antes de attach() para que no salten a 90
  ojo.write((int)OJO_CENTRO);
  parpado.write(PARPADO_ABIERTO);
  ojo.attach(PIN_OJO);
  parpado.attach(PIN_PARPADO);

  delay(5000);                       // el sensor tarda en arrancar

  // sin esto, una falla del bus congela el programa
  Wire.setWireTimeout(25000, true);

  while (!sensor.begin(&Wire)) {
    Serial.println("No encuentro el sensor: revisar cables y selector I2C");
    delay(1000);
  }
  apagarResistencias();

  sensor.setFaceDetectThres(CONFIANZA_CARA);
  sensor.setGestureDetectThres(CONFIANZA_GESTO);
  Serial.println("Sensor listo");
}

void loop() {
  unsigned long ahora = millis();

  if (ahora - ultimaLectura >= LEER_CADA_MS) {
    ultimaLectura = ahora;
    leerSensor(ahora);
  }

  // la persona bajó la mano (o dejó el puño mucho tiempo)
  if (cerrado && ahora - cerradoDesde > MAX_CERRADO_MS) soltarMano();

  // no hay nadie: ojo al centro, párpado abierto
  if (ahora - ultimaCara > SIN_CARA_MS) {
    metaOjo = OJO_CENTRO;
    soltarMano();
  }

  if (ahora - ultimoPaso >= MOVER_CADA_MS) {
    ultimoPaso = ahora;
    float metaParpado = cerrado ? PARPADO_CERRADO : PARPADO_ABIERTO;
    angOjo = acercar(angOjo, metaOjo, SUAVIDAD_OJO);
    angParpado = acercar(angParpado, metaParpado, SUAVIDAD_PARPADO);
    ojo.write(round(angOjo));
    parpado.write(round(angParpado));
  }
}

// La librería devuelve 65535 si falla la lectura: todo valor fuera de rango
// se descarta y cada motor se queda con lo último que sabía.
void leerSensor(unsigned long ahora) {
  uint16_t caras = sensor.getFaceNumber();

  if (caras >= 1 && caras <= MAX_CARAS) {
    ultimaCara = ahora;

    uint16_t x = sensor.getFaceLocationX();
    if (x <= CAM_MAX) {
      float nueva = anguloOjo(x);
      if (abs(nueva - metaOjo) >= ZONA_MUERTA) metaOjo = nueva;
    }

    uint16_t gesto = sensor.getGestureType();
    if (gesto <= GESTO_MAX) actualizarParpado(gesto == PALMA, ahora);

    Serial.print("x=");        Serial.print(x);
    Serial.print("  gesto=");  Serial.print(gesto);
    Serial.print("  párpado "); Serial.println(cerrado ? "cerrado" : "abierto");
  }

  // si el bus se reinició por una falla, Wire volvió a encenderlas
  if (Wire.getWireTimeoutFlag()) {
    Wire.clearWireTimeoutFlag();
    apagarResistencias();
    Serial.println("Falla de I2C: revisar cables");
  }
}

void actualizarParpado(bool palma, unsigned long ahora) {
  if (palma) { conPalma++; sinPalma = 0; }
  else       { sinPalma++; conPalma = 0; }

  if (conPalma >= LECTURAS_SEGUIDAS) {          // 🤚: abierto
    conPalma = LECTURAS_SEGUIDAS;
    manoActiva = true;
    cerrado = false;
  }
  if (sinPalma >= LECTURAS_SEGUIDAS) {          // había 🤚 y ya no: puño
    sinPalma = LECTURAS_SEGUIDAS;
    if (manoActiva && !cerrado) {
      cerrado = true;
      cerradoDesde = ahora;
    }
  }
}

// Abre el párpado y espera otra 🤚 antes de volver a cerrarlo.
void soltarMano() {
  cerrado = false;
  manoActiva = false;
  conPalma = 0;
  sinPalma = 0;
}

// Un paso hacia la meta. El último tramo va de golpe, para no llegar a gatas.
float acercar(float ang, float meta, float fraccion) {
  if (abs(meta - ang) < 5) return meta;
  return ang + (meta - ang) * fraccion;
}

float anguloOjo(uint16_t x) {
  float t = (float)((int)x - CARA_MIN) / (CARA_MAX - CARA_MIN);
  t = constrain(t, 0.0, 1.0);
  if (INVERTIR_OJO) t = 1.0 - t;
  return OJO_MIN + t * (OJO_MAX - OJO_MIN);
}

// Wire enciende resistencias internas hacia 5 V en A4 y A5.
// Apagadas, el bus queda en 3.3 V con las dos de 4.7 kΩ.
void apagarResistencias() {
  digitalWrite(SDA, LOW);
  digitalWrite(SCL, LOW);
}
