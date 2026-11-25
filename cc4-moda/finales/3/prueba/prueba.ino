// Equipo 3 · prueba de los paneles, sin cámara
//
// Para saber cómo quedaron acomodados los cuatro paneles antes de usar la
// cámara. Repite cuatro pasos y los explica en el monitor serial (115200):
//
//   1. cada panel de un color, en el orden en que llegan los datos
//   2. un punto recorre cada panel, del primer LED al último
//   3. una línea baja y otra va a la derecha, por los cuatro paneles
//   4. una F grande: si se lee bien, la tabla PANELES está bien
//
// Conexiones (ver diagrama.png):
//   GPIO14 → resistencia de 330 Ω → DIN del panel 1
//   5 V y GND del power bank → +5V y GND del panel 1 y del panel 4
//   GND de la placa → GND del power bank
//
// Placa: ESP32S3 Dev Module, PSRAM: OPI PSRAM, Flash Size: 16MB.
// Librería: Adafruit NeoPixel (gestor de librerías).

#include <Adafruit_NeoPixel.h>

// Con 256 LEDs, la librería necesita más memoria de la que trae loop().
// Sin esta línea la placa se reinicia una y otra vez.
SET_LOOP_TASK_STACK_SIZE(48 * 1024);

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_DATOS = 14;
const int BRILLO = 25;        // 0–255. Con 25, los cuatro pasos quedan abajo de 1 A
const bool ZIGZAG = false;    // true si en el paso 2 el punto va y viene

// Un renglón por panel, en el orden en que llegan los datos, viendo de frente:
// columna (0 izquierda, 1 derecha), fila (0 arriba, 1 abajo) y giro.
// El giro sale del paso 2, según la esquina donde arranca el punto:
//   arriba izquierda: 0      arriba derecha: 90
//   abajo derecha:  180      abajo izquierda: 270
struct Panel { int columna, fila, giro; };
const Panel PANELES[4] = {
  {0, 0,  90},   // panel 1: arriba izquierda
  {0, 1,   0},   // panel 2: abajo izquierda
  {1, 1, 270},   // panel 3: abajo derecha
  {1, 0, 180},   // panel 4: arriba derecha
};

// ── ─────────────────────────────────────────────────────────────────────────

Adafruit_NeoPixel leds(256, PIN_DATOS, NEO_GRB + NEO_KHZ800);

// Una F de 10 x 12, para ver si la imagen sale girada o en espejo.
const char *LETRA[12] = {
  "##########",
  "##########",
  "##........",
  "##........",
  "##........",
  "########..",
  "########..",
  "##........",
  "##........",
  "##........",
  "##........",
  "##........",
};

void setup() {
  Serial.begin(115200);
  leds.begin();
  leds.clear();
  leds.show();
  delay(500);
}

void loop() {
  coloresPorPanel();
  recorrerPaneles();
  lineas();
  letra();
}

void coloresPorPanel() {
  Serial.println("1. Panel 1 rojo, 2 verde, 3 azul, 4 amarillo.");
  Serial.println("   Si el rojo sale verde, cambiar NEO_GRB por NEO_RGB.");
  const uint32_t colores[4] = {
    leds.Color(BRILLO, 0, 0), leds.Color(0, BRILLO, 0),
    leds.Color(0, 0, BRILLO), leds.Color(BRILLO, BRILLO, 0)};
  leds.clear();
  for (int i = 0; i < 256; i++) leds.setPixelColor(i, colores[i / 64]);
  leds.show();
  delay(5000);
}

void recorrerPaneles() {
  Serial.println("2. Un punto por panel. La esquina donde arranca da el giro.");
  for (int i = 0; i < 64; i++) {
    leds.clear();
    for (int p = 0; p < 4; p++) {
      leds.setPixelColor(p * 64, 0, BRILLO, 0);            // el primero se queda en verde
      leds.setPixelColor(p * 64 + i, BRILLO, BRILLO, BRILLO);
    }
    leds.show();
    delay(i == 0 ? 2000 : 120);
  }
}

void lineas() {
  Serial.println("3. Una línea baja de arriba abajo, completa, por los dos paneles.");
  for (int y = 0; y < 16; y++) {
    leds.clear();
    for (int x = 0; x < 16; x++) leds.setPixelColor(indice(x, y), 0, BRILLO, BRILLO);
    leds.show();
    delay(200);
  }
  Serial.println("   Otra va de izquierda a derecha.");
  for (int x = 0; x < 16; x++) {
    leds.clear();
    for (int y = 0; y < 16; y++) leds.setPixelColor(indice(x, y), BRILLO, 0, BRILLO);
    leds.show();
    delay(200);
  }
}

void letra() {
  Serial.println("4. Una F. Se tiene que leer de frente, derecha y sin espejo.");
  leds.clear();
  for (int y = 0; y < 12; y++)
    for (int x = 0; x < 10; x++)
      if (LETRA[y][x] == '#') leds.setPixelColor(indice(x + 3, y + 2), BRILLO, BRILLO, BRILLO);
  leds.show();
  delay(6000);
}

// De un punto de la imagen (0–15, desde arriba a la izquierda) al número de LED.
int indice(int x, int y) {
  for (int p = 0; p < 4; p++) {
    if (PANELES[p].columna != x / 8 || PANELES[p].fila != y / 8) continue;
    int px = x % 8, py = y % 8;
    girar(PANELES[p].giro, 8, px, py);
    if (ZIGZAG && py % 2 == 1) px = 7 - px;
    return p * 64 + py * 8 + px;
  }
  return 0;
}

// Deshace un giro en el sentido del reloj dentro de un cuadrado.
void girar(int giro, int lado, int &x, int &y) {
  int x0 = x, y0 = y;
  if (giro == 90)  { x = y0;            y = lado - 1 - x0; }
  if (giro == 180) { x = lado - 1 - x0; y = lado - 1 - y0; }
  if (giro == 270) { x = lado - 1 - y0; y = x0; }
}
