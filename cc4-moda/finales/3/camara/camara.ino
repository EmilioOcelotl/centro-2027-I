// Equipo 3 · la cámara en cuatro paneles de 8x8
//
// ESP32-S3 con cámara OV3660 y cuatro paneles WS2812 que forman una imagen de
// 16 x 16. Cada cuadro de la cámara (240 x 240) se divide en 16 x 16 celdas;
// el color promedio de cada celda va a un LED. Sin WiFi: la imagen no se
// guarda ni sale de la placa.
//
// Para gastar menos, el brillo es bajo y lo oscuro se apaga (UMBRAL). Los dos
// se pueden cambiar desde el monitor serial (115200), sin volver a subir:
//   b 0.2   brillo (0–1)
//   u 90    umbral (0–255; 0 = sin umbral)
// Se pierden al apagar: cuando queden bien, copiarlos aquí abajo.
//
// Antes de este código, usar prueba_camara.ino y copiar aquí los ajustes de
// Imagen; luego prueba.ino y copiar aquí la tabla PANELES.
//
// Conexiones (ver diagrama.png):
//   GPIO14 → resistencia de 330 Ω → DIN del panel 1
//   5 V y GND del power bank → +5V y GND del panel 1 y del panel 4
//   5 V y GND del power bank → 5V y GND de la placa
//
// Placa: ESP32S3 Dev Module, PSRAM: OPI PSRAM, Flash Size: 16MB,
//        Partition Scheme: 16M Flash (3MB APP/9.9MB FATFS).
// Librería: Adafruit NeoPixel (gestor de librerías).

#include "esp_camera.h"
#include <Adafruit_NeoPixel.h>

// Con 256 LEDs, la librería necesita más memoria de la que trae loop().
// Sin esta línea la placa se reinicia una y otra vez.
SET_LOOP_TASK_STACK_SIZE(48 * 1024);

// ── ajustes ─────────────────────────────────────────────────────────────────

const int PIN_DATOS = 14;

// Imagen
const bool ESPEJO = true;       // true: quien se mira se ve como en un espejo
const int GIRO_CAMARA = 0;      // 0, 90, 180 o 270, si la imagen sale girada
const bool CONTRASTE = true;    // estira la imagen de lo más oscuro a lo más claro
const bool BLANCO_Y_NEGRO = false;
const float SUAVIDAD = 0.5;     // 0 = cada cuadro tal cual; 0.9 = cambia lento

// Luz y corriente
float BRILLO = 0.12;            // 0–1
float UMBRAL = 60;              // 0–255: lo que tenga menos luz se apaga; 0 = sin umbral
const float BORDE = 40;         // qué tan gradual es el apagado; con 0 parpadea
const int LIMITE_MA = 1500;     // los LEDs nunca piden más que esto (estimado)
const bool ZIGZAG = false;

// Un renglón por panel, en el orden en que llegan los datos, viendo de frente:
// columna, fila y giro. Se averigua con prueba.ino.
struct Panel { int columna, fila, giro; };
const Panel PANELES[4] = {
  {0, 1, 180},   // panel 1: abajo izquierda
  {0, 0, 270},   // panel 2: arriba izquierda
  {1, 0, 270},   // panel 3: arriba derecha
  {1, 1,  90},   // panel 4: abajo derecha
};

// ── ─────────────────────────────────────────────────────────────────────────

Adafruit_NeoPixel leds(256, PIN_DATOS, NEO_GRB + NEO_KHZ800);

float imagen[16][16][3];        // la imagen que se ve, 0–255 por color
float oscuro = 0, claro = 255;  // extremos para el contraste
float tablaGamma[256];
int prendidos = 0;              // LEDs prendidos en el último cuadro

unsigned long ultimoAviso = 0;
int cuadros = 0;

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);
  leds.begin();
  leds.clear();
  leds.show();

  for (int i = 0; i < 256; i++) tablaGamma[i] = 255.0 * pow(i / 255.0, 2.2);

  while (!iniciarCamara()) {
    // panel 1 en rojo tenue: la cámara no responde
    for (int i = 0; i < 64; i++) leds.setPixelColor(i, 8, 0, 0);
    leds.show();
    delay(3000);
  }
  leds.clear();
  leds.show();
  Serial.println("Listo");
}

void loop() {
  leerAjustes();
  if (!leerCamara()) return;
  int mA = mostrar();

  cuadros++;
  if (millis() - ultimoAviso >= 2000) {
    Serial.printf("%.1f cuadros por segundo · %d de 256 LEDs · unos %d mA · b %.2f u %.0f\n",
                  cuadros * 1000.0 / (millis() - ultimoAviso), prendidos, mA, BRILLO, UMBRAL);
    ultimoAviso = millis();
    cuadros = 0;
  }
}

// Una letra y un número en el monitor serial: b 0.2, u 90
void leerAjustes() {
  if (!Serial.available()) return;
  String renglon = Serial.readStringUntil('\n');
  renglon.trim();
  if (renglon.length() < 2) return;
  float valor = renglon.substring(1).toFloat();
  if (renglon[0] == 'b') BRILLO = constrain(valor, 0.0f, 1.0f);
  if (renglon[0] == 'u') UMBRAL = constrain(valor, 0.0f, 255.0f);
}

// ── cámara ──────────────────────────────────────────────────────────────────

bool iniciarCamara() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  // pines de la cámara (los mismos de CAMERA_MODEL_ESP32S3_EYE)
  c.pin_d0 = 11;  c.pin_d1 = 9;   c.pin_d2 = 8;   c.pin_d3 = 10;
  c.pin_d4 = 12;  c.pin_d5 = 18;  c.pin_d6 = 17;  c.pin_d7 = 16;
  c.pin_xclk = 15;
  c.pin_pclk = 13;
  c.pin_vsync = 6;
  c.pin_href = 7;
  c.pin_sccb_sda = 4;
  c.pin_sccb_scl = 5;
  c.pin_pwdn = -1;
  c.pin_reset = -1;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_RGB565;      // color directo, sin comprimir
  c.frame_size = FRAMESIZE_240X240;       // 15 x 15 pixeles por LED
  c.fb_location = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  c.fb_count = psramFound() ? 2 : 1;
  c.grab_mode = psramFound() ? CAMERA_GRAB_LATEST : CAMERA_GRAB_WHEN_EMPTY;

  esp_err_t error = esp_camera_init(&c);
  if (error != ESP_OK) {
    Serial.printf("La cámara no responde (0x%x). Revisar el listón y, en el "
                  "menú, PSRAM: OPI PSRAM.\n", error);
    esp_camera_deinit();
    return false;
  }
  sensor_t *s = esp_camera_sensor_get();
  if (s->id.PID == OV3660_PID) s->set_vflip(s, 1);   // el OV3660 entrega la imagen de cabeza
  return true;
}

// Toma un cuadro y deja el promedio de cada celda en imagen[][][].
bool leerCamara() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Sin cuadro de la cámara");
    delay(100);
    return false;
  }

  int celda = min(fb->width, fb->height) / 16;       // pixeles por LED
  int x0 = (fb->width - celda * 16) / 2;             // recorte al centro
  int y0 = (fb->height - celda * 16) / 2;
  float n = celda * celda;

  static float nueva[16][16][3];
  float minimo = 255, maximo = 0;

  for (int y = 0; y < 16; y++) {
    for (int x = 0; x < 16; x++) {
      int cx = x, cy = y;
      if (ESPEJO) cx = 15 - cx;
      girar(GIRO_CAMARA, 16, cx, cy);

      uint32_t r = 0, g = 0, b = 0;
      for (int j = 0; j < celda; j++) {
        const uint8_t *p = fb->buf + 2 * ((y0 + cy * celda + j) * fb->width + x0 + cx * celda);
        for (int i = 0; i < celda; i++, p += 2) {
          uint16_t v = (p[0] << 8) | p[1];           // RGB565, byte alto primero
          r += (v >> 11) << 3;
          g += ((v >> 5) & 63) << 2;
          b += (v & 31) << 3;
        }
      }
      float R = r / n, G = g / n, B = b / n;
      float luz = 0.299 * R + 0.587 * G + 0.114 * B;
      minimo = min(minimo, luz);
      maximo = max(maximo, luz);
      if (BLANCO_Y_NEGRO) R = G = B = luz;
      nueva[y][x][0] = R;
      nueva[y][x][1] = G;
      nueva[y][x][2] = B;
    }
  }
  esp_camera_fb_return(fb);

  // los extremos cambian despacio, para que el brillo no salte
  oscuro += (minimo - oscuro) * 0.1;
  claro += (maximo - claro) * 0.1;
  // y tienen tope, para que una pared blanca no salga negra
  float piso = CONTRASTE ? min(oscuro, 80.0f) : 0;
  float rango = CONTRASTE ? max(claro - piso, 100.0f) : 255;

  for (int y = 0; y < 16; y++)
    for (int x = 0; x < 16; x++)
      for (int k = 0; k < 3; k++) {
        float v = constrain((nueva[y][x][k] - piso) * 255 / rango, 0.0f, 255.0f);
        imagen[y][x][k] += (v - imagen[y][x][k]) * (1 - SUAVIDAD);
      }
  return true;
}

// ── LEDs ────────────────────────────────────────────────────────────────────

// Manda la imagen a los paneles sin pasar de LIMITE_MA. Devuelve los mA estimados.
int mostrar() {
  static float salida[16][16][3];
  float suma = 0;
  for (int y = 0; y < 16; y++)
    for (int x = 0; x < 16; x++) {
      float *c = imagen[y][x];
      float deja = pasaUmbral(0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]);
      for (int k = 0; k < 3; k++) {
        salida[y][x][k] = tablaGamma[(int)c[k]] * deja * BRILLO;
        suma += salida[y][x][k];
      }
    }

  const float reposo = 256;                // 1 mA por LED, aunque esté apagado
  float mA = suma * 20 / 255;              // 20 mA por color al máximo
  float baja = (reposo + mA > LIMITE_MA) ? (LIMITE_MA - reposo) / mA : 1;

  prendidos = 0;
  for (int y = 0; y < 16; y++)
    for (int x = 0; x < 16; x++) {
      float *s = salida[y][x];
      uint32_t color = leds.Color(s[0] * baja + 0.5f, s[1] * baja + 0.5f, s[2] * baja + 0.5f);
      if (color) prendidos++;
      leds.setPixelColor(indice(x, y), color);
    }
  leds.show();
  return reposo + mA * baja;
}

// Cuánto se deja pasar un punto según su luz: 0 apagado, 1 completo. El pixel
// se apaga entero, no color por color, para que no cambie de tono.
float pasaUmbral(float luz) {
  if (UMBRAL <= 0) return 1;
  if (BORDE <= 0) return luz >= UMBRAL;
  float t = constrain((luz - UMBRAL) / BORDE + 0.5f, 0.0f, 1.0f);
  return t * t * (3 - 2 * t);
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
