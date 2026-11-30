// Equipo 3 · prueba de la cámara, sin paneles
//
// Para saber si la cámara funciona y cómo entrega la imagen, antes de conectar
// los LEDs. Solo hace falta la placa con su cable USB. Hace tres cosas:
//
//   1. al arrancar revisa la memoria y la cámara, y dice qué encontró
//   2. dibuja en el monitor serial (115200) los 16 x 16 puntos que verían
//      los paneles
//   3. abre una red WiFi propia con una página: a la izquierda la foto, a la
//      derecha los 16 x 16 puntos a color
//
// Para ver la página: conectarse a la red RED con la clave CLAVE y abrir
// http://192.168.4.1
//
// La cámara se configura igual que en camara.ino. Los ajustes de "Imagen" que
// funcionen aquí se copian tal cual allá.
//
// Placa: ESP32S3 Dev Module, PSRAM: OPI PSRAM, Flash Size: 16MB,
//        Partition Scheme: 16M Flash (3MB APP/9.9MB FATFS).
// Sin librerías: todo viene con el core de ESP32.

#include "esp_camera.h"
#include "esp_http_server.h"
#include <WiFi.h>
#include "pagina.h"

// ── ajustes ─────────────────────────────────────────────────────────────────

// Imagen (los mismos de camara.ino)
const bool ESPEJO = true;       // true: quien se mira se ve como en un espejo
const int GIRO_CAMARA = 0;      // 0, 90, 180 o 270, si la imagen sale girada
const bool CONTRASTE = true;    // estira la imagen de lo más oscuro a lo más claro
const bool BLANCO_Y_NEGRO = false;
const float SUAVIDAD = 0.5;     // 0 = cada cuadro tal cual; 0.9 = cambia lento

// Cómo verla
const bool DIBUJO = true;       // el dibujo en el monitor serial
const bool PAGINA = true;       // la página por WiFi
const char *RED = "camara-equipo3";
const char *CLAVE = "dieciseis";   // 8 letras o más

// ── ─────────────────────────────────────────────────────────────────────────

float imagen[16][16][3];        // la imagen que verían los paneles, 0–255 por color
float oscuro = 0, claro = 255;  // extremos para el contraste
float minimo, maximo;           // luz del último cuadro, sin contraste

unsigned long ultimoAviso = 0;
int cuadros = 0;

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n── Prueba de la cámara ──");
  revisarMemoria();
  while (!iniciarCamara()) delay(3000);
  if (PAGINA) iniciarPagina();
  Serial.println();
  ultimoAviso = millis();
}

void loop() {
  if (!leerCamara()) return;

  cuadros++;
  if (millis() - ultimoAviso >= 2000) {
    if (DIBUJO) dibujar();
    Serial.printf("%.1f cuadros por segundo · luz de %.0f a %.0f\n",
                  cuadros * 1000.0 / (millis() - ultimoAviso), minimo, maximo);
    if (maximo - minimo < 15)
      Serial.println("Imagen casi plana: ¿el lente trae tapa o película? "
                     "Si no, apuntar a algo con contraste.");
    ultimoAviso = millis();
    cuadros = 0;
  }
}

// ── revisión ────────────────────────────────────────────────────────────────

void revisarMemoria() {
  Serial.printf("Placa: %s, flash de %u MB\n", ESP.getChipModel(),
                (unsigned)(ESP.getFlashChipSize() / (1024 * 1024)));
  if (psramFound())
    Serial.printf("PSRAM: bien, %u MB\n", (unsigned)((ESP.getPsramSize() + 512 * 1024) / (1024 * 1024)));
  else
    Serial.println("PSRAM: no aparece. En Herramientas, PSRAM: OPI PSRAM.");
}

void explicarError(esp_err_t error) {
  Serial.printf("Cámara: error 0x%x. ", error);
  switch (error) {
    case ESP_ERR_NOT_FOUND:
    case ESP_ERR_CAMERA_NOT_DETECTED:
      Serial.println("No contesta. Desconectar el USB, volver a meter el listón "
                     "y cerrar el broche; si sigue igual, los pines de la placa "
                     "son otros.");
      break;
    case ESP_ERR_NOT_SUPPORTED:
    case ESP_ERR_CAMERA_NOT_SUPPORTED:
      Serial.println("Contesta algo que el driver no reconoce. Puede ser un falso "
                     "contacto del listón u otro modelo de cámara.");
      break;
    case ESP_ERR_NO_MEM:
      Serial.println("Falta memoria. En Herramientas, PSRAM: OPI PSRAM.");
      break;
    default:
      Serial.println("Revisar el listón, los pines y, en Herramientas, PSRAM: OPI PSRAM.");
  }
}

const char *nombreCamara(uint16_t pid) {
  switch (pid) {
    case OV2640_PID: return "OV2640";
    case OV3660_PID: return "OV3660";
    case OV5640_PID: return "OV5640";
    case GC2145_PID: return "GC2145";
    default: return "otro modelo";
  }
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
    explicarError(error);
    esp_camera_deinit();
    return false;
  }
  sensor_t *s = esp_camera_sensor_get();
  Serial.printf("Cámara: %s (0x%x)\n", nombreCamara(s->id.PID), s->id.PID);
  if (s->id.PID == OV3660_PID) s->set_vflip(s, 1);   // el OV3660 entrega la imagen de cabeza
  return true;
}

// Toma un cuadro y deja el promedio de cada celda en imagen[][][].
bool leerCamara() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Sin cuadro: la cámara contesta, pero no llega la imagen. "
                   "Revisar el listón.");
    delay(100);
    return false;
  }

  int celda = min(fb->width, fb->height) / 16;       // pixeles por LED
  int x0 = (fb->width - celda * 16) / 2;             // recorte al centro
  int y0 = (fb->height - celda * 16) / 2;
  float n = celda * celda;

  static float nueva[16][16][3];
  float menor = 255, mayor = 0;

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
      menor = min(menor, luz);
      mayor = max(mayor, luz);
      if (BLANCO_Y_NEGRO) R = G = B = luz;
      nueva[y][x][0] = R;
      nueva[y][x][1] = G;
      nueva[y][x][2] = B;
    }
  }
  esp_camera_fb_return(fb);
  minimo = menor;
  maximo = mayor;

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

// Deshace un giro en el sentido del reloj dentro de un cuadrado.
void girar(int giro, int lado, int &x, int &y) {
  int x0 = x, y0 = y;
  if (giro == 90)  { x = y0;            y = lado - 1 - x0; }
  if (giro == 180) { x = lado - 1 - x0; y = lado - 1 - y0; }
  if (giro == 270) { x = lado - 1 - y0; y = x0; }
}

// ── monitor serial ──────────────────────────────────────────────────────────

// Cada punto son dos letras. Lo claro es @, lo oscuro es un espacio.
void dibujar() {
  const char letras[] = " .:-=+*#%@";
  Serial.println("+--------------------------------+");
  for (int y = 0; y < 16; y++) {
    char renglon[33];
    for (int x = 0; x < 16; x++) {
      float *c = imagen[y][x];
      int luz = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2];
      renglon[2 * x] = renglon[2 * x + 1] = letras[constrain(luz * 10 / 256, 0, 9)];
    }
    renglon[32] = 0;
    Serial.printf("|%s|\n", renglon);
  }
  Serial.println("+--------------------------------+");
}

// ── página ──────────────────────────────────────────────────────────────────

void iniciarPagina() {
  WiFi.softAP(RED, CLAVE);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);     // poca potencia: menos calor y corriente

  httpd_config_t conf = HTTPD_DEFAULT_CONFIG();
  conf.stack_size = 8192;
  httpd_handle_t servidor = NULL;
  if (httpd_start(&servidor, &conf) != ESP_OK) {
    Serial.println("Página: no se pudo abrir");
    return;
  }
  httpd_uri_t inicio = {"/", HTTP_GET, darInicio, NULL};
  httpd_uri_t foto = {"/foto.jpg", HTTP_GET, darFoto, NULL};
  httpd_uri_t puntos = {"/puntos", HTTP_GET, darPuntos, NULL};
  httpd_register_uri_handler(servidor, &inicio);
  httpd_register_uri_handler(servidor, &foto);
  httpd_register_uri_handler(servidor, &puntos);

  Serial.printf("Página: red \"%s\", clave \"%s\", http://%s\n", RED, CLAVE,
                WiFi.softAPIP().toString().c_str());
}

esp_err_t darInicio(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html; charset=utf-8");
  return httpd_resp_send(req, HTML, HTTPD_RESP_USE_STRLEN);
}

// El cuadro tal como sale de la cámara, sin ESPEJO ni GIRO_CAMARA.
esp_err_t darFoto(httpd_req_t *req) {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) return httpd_resp_send_500(req);
  uint8_t *jpg = NULL;
  size_t largo = 0;
  bool bien = frame2jpg(fb, 80, &jpg, &largo);
  esp_camera_fb_return(fb);
  if (!bien) return httpd_resp_send_500(req);

  httpd_resp_set_type(req, "image/jpeg");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  esp_err_t error = httpd_resp_send(req, (const char *)jpg, largo);
  free(jpg);
  return error;
}

// Los 256 puntos, seis letras por punto (rrggbb), por renglones.
esp_err_t darPuntos(httpd_req_t *req) {
  static char texto[256 * 6 + 1];
  int i = 0;
  for (int y = 0; y < 16; y++)
    for (int x = 0; x < 16; x++)
      for (int k = 0; k < 3; k++, i += 2)
        snprintf(texto + i, 3, "%02x", (int)imagen[y][x][k]);
  httpd_resp_set_type(req, "text/plain");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  return httpd_resp_send(req, texto, i);
}
