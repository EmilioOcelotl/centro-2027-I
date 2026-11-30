// Equipo 6 · prueba del sensor de pulso
//
// Solo el sensor, sin la tira. Para ver la onda del pulso antes de todo lo
// demás y decidir dónde va el sensor: en la muñeca o en un dedo.
//
// Abrir Herramientas → Serial Plotter (115200). Se ven tres líneas:
//   senal: lo que lee el sensor (0–4095), filtrado como en pulsera.ino
//   alto y bajo: hasta dónde sube y baja la señal en los últimos segundos
// Con el sensor bien puesto, la señal sube y baja una vez por latido, con un
// pico claro. La distancia entre alto y bajo es la amplitud: también se
// escribe en el monitor serial cada dos segundos. AMPLITUD_MIN de
// pulsera.ino tiene que quedar abajo de la amplitud con el sensor puesto.
//
// Conexiones (ver diagrama.png):
//   S → A3 (GPIO3)    + → 3V3    - → GND
//
// Placa: ESP32H2 Dev Module, con USB CDC On Boot: Enabled (si no, el monitor
// serial no muestra nada por el USB-C).

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_SENSOR = 3;      // A3 = GPIO3
const int CADA_MS = 2;         // 500 lecturas por segundo, como pulsera.ino
const int DIBUJAR_CADA = 5;    // al plotter va una de cada 5 (100 por segundo)
const float FILTRO = 0.1;      // igual que en pulsera.ino
const float DECAE = 0.3;       // igual que en pulsera.ino

// ── ─────────────────────────────────────────────────────────────────────────

float senal = 2000, alto = 0, bajo = 4095;
unsigned long ultimaLectura = 0, ultimoAviso = 0;
int lecturas = 0;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);    // 0–4095
}

void loop() {
  unsigned long ahora = millis();
  if (ahora - ultimaLectura < CADA_MS) return;
  ultimaLectura = ahora;

  senal += (analogRead(PIN_SENSOR) - senal) * FILTRO;

  // alto y bajo siguen a los picos y a los valles, y poco a poco regresan
  alto = max(senal, alto - DECAE);
  bajo = min(senal, bajo + DECAE);

  if (++lecturas % DIBUJAR_CADA == 0)
    Serial.printf("senal:%.0f alto:%.0f bajo:%.0f\n", senal, alto, bajo);

  if (ahora - ultimoAviso >= 2000) {
    ultimoAviso = ahora;
    // para leerla, el monitor serial; en el plotter puede salir como un punto suelto
    Serial.printf("# amplitud: %.0f\n", alto - bajo);
  }
}
