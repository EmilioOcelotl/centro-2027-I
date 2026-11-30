// Equipo 6 · pulsera
//
// Lee el pulso, calcula las pulsaciones por minuto y cambia el color de la
// tira. La alerta no es un número fijo: es una subida respecto al ritmo de la
// persona que la trae puesta, que se mide al principio (calibración).
//
//   blanco tenue   sin señal: el sensor no toca la piel o se movió
//   azul           calibrando: midiendo el ritmo de la persona (30 s)
//   verde → ámbar  normal; se acerca al ámbar mientras más sube el ritmo
//   rojo           alerta: SUBIDA pulsaciones arriba del ritmo de la persona
//
// Con cada latido la tira brilla un poco más (LATIDO_VISIBLE).
// El botón BOOT de la placa vuelve a calibrar, por ejemplo al pasarle la
// pulsera a otra persona. También se recalibra sola si pasa SIN_PERSONA_MS
// sin señal.
//
// No es un aparato médico: es un indicador del cambio, no un diagnóstico.
//
// Antes de este código, usar prueba_sensor.ino para decidir dónde va el
// sensor y qué AMPLITUD_MIN usar.
//
// Conexiones (ver diagrama.png):
//   sensor: S → A3 (GPIO3)    + → 3V3    - → GND
//   tira: DIN → 330 Ω → D4 (GPIO10); + directo de la pila; GND → GND
//
// Placa: ESP32H2 Dev Module, con USB CDC On Boot: Enabled.
// Librería: Adafruit NeoPixel (gestor de librerías).

#include <Adafruit_NeoPixel.h>

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_SENSOR = 3;            // A3 = GPIO3
const int PIN_TIRA = 10;             // D4 = GPIO10
const int PIN_BOTON = 9;             // BOOT = GPIO9
const int LEDS = 6;
const int BRILLO = 40;               // 0–255; más brillo gasta más pila

// La alerta
const float SUBIDA = 15;             // pulsaciones arriba del ritmo de la persona
const float HISTERESIS = 5;          // regresa a normal cuando baja 5 de ese límite
const unsigned long CALIBRAR_MS = 30000;   // cuánto se mide el ritmo de la persona

// La señal (ajustar con prueba_sensor)
const int AMPLITUD_MIN = 25;         // menos que esto: sin señal
const float FILTRO = 0.1;            // 0–1; menos = señal más lisa (quita ruido)
const float DECAE = 0.3;             // qué tan rápido alto y bajo regresan a la señal
const unsigned long SIN_LATIDO_MS = 2500;  // sin latidos por más de esto: sin señal
const unsigned long SIN_PERSONA_MS = 10000; // sin señal por más de esto: recalibrar

// La tira
const bool LATIDO_VISIBLE = true;
const float SUAVE = 0.08;            // 0–1; menos = el color cambia más despacio

// ── ─────────────────────────────────────────────────────────────────────────

Adafruit_NeoPixel tira(LEDS, PIN_TIRA, NEO_GRB + NEO_KHZ800);

enum Estado { SIN_SENAL, CALIBRANDO, NORMAL, ALERTA };
Estado estado = SIN_SENAL;

// señal
float senal = 2000;                  // la lectura filtrada
float alto = 0, bajo = 4095;
bool arriba = false;
unsigned long ultimaLectura = 0, ultimoLatido = 0, sinSenalDesde = 0;

// pulsaciones: promedio de los últimos 8 intervalos entre latidos
const int N = 8;
unsigned long intervalos[N];
int cuantos = 0, siguiente = 0;
float ppm = 0;

// la persona
float base = 0;                      // su ritmo; 0 = todavía no se mide
float suma = 0;
int muestras = 0;
unsigned long calibrandoDesde = 0;

// la tira
float r = 0, g = 0, b = 0;           // color que se ve
float latido = 0;                    // 1 al latir, baja a 0
unsigned long ultimoCuadro = 0;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(PIN_BOTON, INPUT_PULLUP);
  tira.begin();
  tira.setBrightness(BRILLO);
  tira.show();
}

void loop() {
  unsigned long ahora = millis();

  if (digitalRead(PIN_BOTON) == LOW) recalibrar("botón BOOT");

  // 500 lecturas por segundo
  if (ahora - ultimaLectura >= 2) {
    ultimaLectura = ahora;
    leer(ahora);
  }

  // 50 cuadros por segundo
  if (ahora - ultimoCuadro >= 20) {
    ultimoCuadro = ahora;
    actualizarEstado(ahora);
    pintar();
  }
}

// ── señal ───────────────────────────────────────────────────────────────────

void leer(unsigned long ahora) {
  senal += (analogRead(PIN_SENSOR) - senal) * FILTRO;
  alto = max(senal, alto - DECAE);
  bajo = min(senal, bajo + DECAE);
  float amplitud = alto - bajo;
  if (amplitud < AMPLITUD_MIN) return;

  // un latido es cuando la señal cruza hacia arriba el 65 % entre bajo y alto;
  // para volver a contar tiene que bajar del 35 %
  if (!arriba && senal > bajo + amplitud * 0.65) {
    arriba = true;
    // muy pronto después del anterior es ruido: menos de 300 ms (más de 200
    // por minuto) o menos del 60 % del intervalo de siempre
    if (ahora - ultimoLatido > max(300.0f, 0.6f * intervaloPromedio())) contarLatido(ahora);
  } else if (arriba && senal < bajo + amplitud * 0.35) {
    arriba = false;
  }
}

void contarLatido(unsigned long ahora) {
  unsigned long intervalo = ahora - ultimoLatido;
  ultimoLatido = ahora;
  if (intervalo > 1500) return;      // menos de 40 por minuto: el primero después de una pausa

  intervalos[siguiente] = intervalo;
  siguiente = (siguiente + 1) % N;
  if (cuantos < N) cuantos++;
  if (cuantos < 4) return;           // con menos de 4 todavía no hay promedio

  ppm = 60000.0 / intervaloPromedio();
  latido = 1;

  if (estado == CALIBRANDO) {
    suma += ppm;
    muestras++;
  }
  Serial.printf("%.0f por minuto · base %.0f · %s\n", ppm, base, nombre(estado));
}

float intervaloPromedio() {
  if (cuantos < 4) return 0;
  unsigned long total = 0;
  for (int i = 0; i < cuantos; i++) total += intervalos[i];
  return (float)total / cuantos;
}

// ── estados ─────────────────────────────────────────────────────────────────

void actualizarEstado(unsigned long ahora) {
  bool hayLatidos = cuantos >= 4 && ahora - ultimoLatido < SIN_LATIDO_MS;

  if (!hayLatidos) {
    if (estado != SIN_SENAL) {
      estado = SIN_SENAL;
      sinSenalDesde = ahora;
      vaciar();
      Serial.println("sin señal");
    }
    if (base > 0 && ahora - sinSenalDesde > SIN_PERSONA_MS) recalibrar("sin señal mucho tiempo");
    return;
  }

  if (base == 0) {
    if (estado != CALIBRANDO) {
      estado = CALIBRANDO;
      calibrandoDesde = ahora;
      suma = 0;
      muestras = 0;
      Serial.println("calibrando: quieta, 30 segundos");
    }
    if (ahora - calibrandoDesde >= CALIBRAR_MS && muestras > 0) {
      base = suma / muestras;
      estado = NORMAL;
      Serial.printf("listo: su ritmo es %.0f por minuto; alerta arriba de %.0f\n", base, base + SUBIDA);
    }
    return;
  }

  // la alerta entra en base + SUBIDA y sale en base + SUBIDA - HISTERESIS
  if (estado != ALERTA && ppm >= base + SUBIDA) estado = ALERTA;
  else if (estado == ALERTA && ppm <= base + SUBIDA - HISTERESIS) estado = NORMAL;
  else if (estado == SIN_SENAL) estado = NORMAL;
}

void recalibrar(const char *porque) {
  if (base == 0 && estado != NORMAL && estado != ALERTA) return;
  base = 0;
  estado = SIN_SENAL;
  vaciar();
  Serial.printf("recalibrar (%s)\n", porque);
}

// Olvida los intervalos: el promedio vuelve a empezar.
void vaciar() {
  cuantos = 0;
  siguiente = 0;
}

const char *nombre(Estado e) {
  switch (e) {
    case SIN_SENAL:  return "sin señal";
    case CALIBRANDO: return "calibrando";
    case NORMAL:     return "normal";
    default:         return "alerta";
  }
}

// ── tira ────────────────────────────────────────────────────────────────────

void pintar() {
  float mr, mg, mb;                  // color meta, 0–255
  if (estado == SIN_SENAL) {
    mr = 40; mg = 40; mb = 40;
  } else if (estado == CALIBRANDO) {
    mr = 0; mg = 60; mb = 255;
  } else if (estado == ALERTA) {
    mr = 255; mg = 0; mb = 0;
  } else {
    // de verde a ámbar según qué tanto ha subido respecto a la base
    float t = constrain((ppm - base) / SUBIDA, 0.0f, 1.0f);
    mr = 255 * t; mg = 255 - 120 * t; mb = 0;
  }

  r += (mr - r) * SUAVE;
  g += (mg - g) * SUAVE;
  b += (mb - b) * SUAVE;

  float k = 1;
  if (LATIDO_VISIBLE && estado != SIN_SENAL) k = 0.6 + 0.4 * latido;
  latido *= 0.85;                    // en unos 200 ms ya casi no se nota

  uint32_t color = tira.Color(r * k, g * k, b * k);
  for (int i = 0; i < LEDS; i++) tira.setPixelColor(i, color);
  tira.show();
}
