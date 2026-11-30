// Equipo 5 · prueba de todo junto
//
// Para comprobar las conexiones antes de escribir el código de la pieza. El
// VL53L0X mide la distancia, las dos tiras pasan de rojo (cerca) a azul (lejos)
// y el servo gira con ella. En el monitor serial (115200) se ve la distancia en
// milímetros.
//
// Al encender: las dos tiras en verde medio segundo (las dos responden) y el
// servo en el centro. Si el sensor no contesta, las tiras parpadean en rojo.
//
// Conexiones (ver diagrama.png):
//   VL53L0X: VIN → +   GND → −   SDA → 2   SCL → 3
//   tira 1: DIN → 330 Ω → 10       tira 2: DIN → 330 Ω → 9
//   servo: naranja → 11; rojo y café a los rieles de 5 V y GND
//
// Placa: LilyPad Arduino USB.
// Librerías (gestor de librerías): VL53L0X de Pololu, Adafruit NeoPixel y Servo.
// La de Pololu y no Adafruit_VL53L0X: es mucho más chica, y la LilyPad tiene
// 28 KB para el programa.

#include <Wire.h>
#include <VL53L0X.h>
#include <Adafruit_NeoPixel.h>
#include <Servo.h>

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_TIRA1 = 10;
const int PIN_TIRA2 = 9;
const int PIN_SERVO = 11;
const int LEDS = 3;              // por tira

const int CERCA = 80;            // mm: de aquí para abajo, todo rojo y ANGULO_CERCA
const int LEJOS = 800;           // mm: de aquí para arriba, todo azul y ANGULO_LEJOS
const int ANGULO_CERCA = 150;    // grados, de 0 a 180
const int ANGULO_LEJOS = 30;
const int BRILLO = 40;           // de 0 a 255; más brillo gasta más pila
const float SUAVE = 0.15;        // de 0 a 1; menos = la luz y el servo siguen más despacio

// ── ─────────────────────────────────────────────────────────────────────────

VL53L0X sensor;
Adafruit_NeoPixel tira1(LEDS, PIN_TIRA1, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel tira2(LEDS, PIN_TIRA2, NEO_GRB + NEO_KHZ800);
Servo servo;

float distancia = LEJOS;         // suavizada, en mm
uint32_t colorAnterior = 0;
int anguloAnterior = -1;
unsigned long ultimoAviso = 0;

void pintar(uint32_t color) {
  for (int i = 0; i < LEDS; i++) {
    tira1.setPixelColor(i, color);
    tira2.setPixelColor(i, color);
  }
  tira1.show();
  tira2.show();
}

void setup() {
  Serial.begin(115200);          // sin esperar al monitor: también corre con la pila

  tira1.begin();
  tira2.begin();
  tira1.setBrightness(BRILLO);
  tira2.setBrightness(BRILLO);
  pintar(tira1.Color(0, 255, 0));

  servo.attach(PIN_SERVO);
  servo.write(90);
  delay(500);
  pintar(0);

  Wire.begin();
  sensor.setTimeout(500);
  if (!sensor.init()) {
    // sin sensor: revisar VIN, GND, SDA (2) y SCL (3)
    while (true) {
      Serial.println("No encuentro el VL53L0X");
      pintar(tira1.Color(255, 0, 0));
      delay(300);
      pintar(0);
      delay(300);
    }
  }
  sensor.startContinuous(50);        // una medida cada 50 ms
}

void loop() {
  int mm = sensor.readRangeContinuousMillimeters();   // espera la siguiente medida
  if (sensor.timeoutOccurred()) {
    Serial.println("El VL53L0X dejó de contestar");
    return;
  }
  if (mm > 2000) mm = LEJOS;         // nada enfrente: cuenta como lejos
  distancia += (mm - distancia) * SUAVE;

  // t: 0 cerca, 1 lejos
  float t = (distancia - CERCA) / (LEJOS - CERCA);
  t = constrain(t, 0.0, 1.0);

  uint32_t color = tira1.Color(255 * (1 - t), 0, 255 * t);
  if (color != colorAnterior) {    // mandar a las tiras solo si cambia
    pintar(color);
    colorAnterior = color;
  }

  int angulo = ANGULO_CERCA + (ANGULO_LEJOS - ANGULO_CERCA) * t;
  if (angulo != anguloAnterior) {
    servo.write(angulo);
    anguloAnterior = angulo;
  }

  if (millis() - ultimoAviso > 200) {
    Serial.print(mm);
    Serial.print(" mm  ->  ");
    Serial.print(angulo);
    Serial.println(" grados");
    ultimoAviso = millis();
  }
}
