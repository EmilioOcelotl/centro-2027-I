// Equipo 4 · código básico para la pantalla
//
// Para comprobar que la pantalla ST7735 de 160 x 80 está bien conectada y bien
// configurada. Dibuja un marco en la orilla, tres colores, un texto y un
// cuadro que va y viene.
//
// Conexiones (ver diagrama.png), cada señal con una resistencia de 1 kΩ:
//   SCL → D13     SDA → D11     RES → D8     DC → D9     CS → D10
//   VCC y BLK → 3V3     GND → GND
//
// Librerías: Adafruit ST7735 and ST7789 Library y Adafruit GFX Library
// (gestor de librerías).

#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>

// ── ajustes ─────────────────────────────────────────────────────────────────

const int TFT_CS = 10;
const int TFT_DC = 9;
const int TFT_RST = 8;

// Si los colores salen en negativo (el fondo blanco) o la imagen se recorre
// unos pixeles, usar INITR_MINI160x80_PLUGIN.
const uint8_t MODELO = INITR_MINI160x80;

const int GIRO = 1;        // 1 o 3: horizontal; 0 o 2: vertical
const int PAUSA = 20;      // milisegundos entre paso y paso: más = más lento

// Colores: rojo, verde y azul, de 0 a 255
#define COLOR(r, g, b) ((((r) & 0xF8) << 8) | (((g) & 0xFC) << 3) | ((b) >> 3))
const uint16_t NEGRO = COLOR(0, 0, 0);
const uint16_t BLANCO = COLOR(255, 255, 255);
const uint16_t ROJO = COLOR(255, 0, 0);
const uint16_t VERDE = COLOR(0, 255, 0);
const uint16_t AZUL = COLOR(0, 0, 255);
const uint16_t AMARILLO = COLOR(255, 220, 0);

// ── ─────────────────────────────────────────────────────────────────────────

Adafruit_ST7735 pantalla = Adafruit_ST7735(TFT_CS, TFT_DC, TFT_RST);

const int LADO = 14;       // tamaño del cuadro que se mueve
int x = 4;                 // dónde va
int paso = 1;              // hacia dónde: 1 derecha, -1 izquierda

void setup() {
  pantalla.initR(MODELO);
  pantalla.setRotation(GIRO);
  dibujarFondo();
}

void loop() {
  int anterior = x;
  x += paso;
  if (x <= 3 || x >= pantalla.width() - LADO - 3) paso = -paso;

  // Solo se borra la orilla que el cuadro deja atrás. Con fillScreen() en
  // cada vuelta la pantalla parpadearía.
  int y = pantalla.height() - LADO - 5;
  if (x > anterior) pantalla.fillRect(anterior, y, x - anterior, LADO, NEGRO);
  else pantalla.fillRect(x + LADO, y, anterior - x, LADO, NEGRO);
  pantalla.fillRect(x, y, LADO, LADO, AMARILLO);

  delay(PAUSA);
}

// Lo que no se mueve se dibuja una sola vez.
void dibujarFondo() {
  pantalla.fillScreen(NEGRO);

  // marco de un pixel: se tienen que ver sus cuatro lados
  pantalla.drawRect(0, 0, pantalla.width(), pantalla.height(), BLANCO);

  pantalla.setTextColor(BLANCO);
  pantalla.setTextSize(1);
  pantalla.setCursor(6, 5);
  pantalla.print(pantalla.width());
  pantalla.print(" x ");
  pantalla.print(pantalla.height());

  // cada color con su letra, para ver si están cambiados
  barra(0, ROJO, 'R');
  barra(1, VERDE, 'V');
  barra(2, AZUL, 'A');
}

void barra(int lugar, uint16_t color, char letra) {
  int ancho = (pantalla.width() - 12) / 3;
  int izquierda = 6 + lugar * ancho;
  pantalla.fillRect(izquierda, 17, ancho - 3, 38, color);
  pantalla.setTextColor(BLANCO);
  pantalla.setTextSize(2);
  pantalla.setCursor(izquierda + ancho / 2 - 8, 28);
  pantalla.print(letra);
}
