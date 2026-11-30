# Equipo 4

Una mascota virtual en una pantalla chica a color. Los componentes se dedujeron
del código del equipo, así que hay cosas por confirmar.

![Diagrama de conexiones](diagrama.png)

- `equipo4.md`: el caso.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `basico/basico.ino`: un ejemplo genérico para la pantalla, no el código del
  equipo. Compila para Arduino Uno; falta probarlo en la placa.

## De dónde sale cada cosa

| En el código | Qué dice |
|---|---|
| `Adafruit_ST7735`, `INITR_MINI160x80` | pantalla ST7735 de 160x80; casi siempre la de 0.96" |
| `TFT_CS 10`, `TFT_DC 9`, `TFT_RST 8` | los tres pines de control |
| `Adafruit_ST7735(CS, DC, RST)`, sin más pines | usa el SPI de la placa: en el Uno, 11 (datos) y 13 (reloj) |
| `setRotation(1)` | horizontal |
| `loop()` vacío, ninguna entrada | no hay botones, sensor ni sonido todavía |

La placa es un Arduino Uno, confirmado. Lo que el código no dice: el modelo
exacto de la pantalla y la alimentación. El diagrama supone USB.

## Piezas

| Pieza | Nota |
|---|---|
| Arduino Uno | 69 x 53 mm |
| Pantalla ST7735 de 0.96", 160x80, SPI | 8 pines; 3.3/5 V y 20 mA según uelectronics |
| 5 resistencias de 1 kΩ | una por señal |
| Cables | |

## Conexiones

| De | A | Cable |
|---|---|---|
| Uno 3V3 | pantalla VCC y BLK | rojo |
| Uno GND (junto al 13) | pantalla GND | negro |
| Uno **D13** | 1 kΩ → SCL | verde |
| Uno **D11** | 1 kΩ → SDA | azul |
| Uno **D8** | 1 kΩ → RES | blanco |
| Uno **D9** | 1 kΩ → DC | amarillo |
| Uno **D10** | 1 kΩ → CS | naranja |

Los letreros cambian de un módulo a otro:

| Aquí | También |
|---|---|
| SCL | SCK, CLK |
| SDA | MOSI, DIN |
| RES | RST |
| DC | A0, RS |
| BLK | BL, LED |

## Qué revisar con el equipo

1. **DC y RST.** Su código usa DC en 9 y RST en 8. El ejemplo de la tienda
   (uelectronics) y el de la librería (`graphicstest`) los usan al revés: DC en
   8 y RST en 9. Si conectaron siguiendo alguno de esos, la pantalla se queda
   en blanco. Que el código y los cables digan lo mismo.
2. **SCL y SDA son de SPI, no de I2C.** Van a 13 y 11, no a A5 y A4.
3. **Cómo se alimenta la pantalla** y si pusieron algo en las señales (ver
   abajo).
4. **Con qué batería** va a ir en la prenda.
5. **Cómo se interactúa.** El código dibuja tres iconos (comer, jugar, dormir),
   pero nada los activa. Faltan los botones o el sensor, y decidir qué cambia
   en la pantalla con cada uno.

## Por qué así

**Las resistencias.** El ST7735 trabaja a 3.3 V y el Uno saca 5 V por sus
pines. Conectada directo, la pantalla suele funcionar, pero fuera de su ficha.
Con 1 kΩ en cada señal la corriente que entra de más queda en uno o dos
miliamperes. Si su módulo ya trae un convertidor de nivel (algunos de Adafruit
lo tienen), sobran.

**VCC a 3V3.** Sirve para cualquier versión del módulo: hay unas que aceptan
5 V y otras que no. La pantalla pide 20 mA y el 3V3 del Uno da hasta 50. Si se
ve tenue o se apaga, y el módulo dice que acepta 5 V, pasar VCC al pin 5V. Las
señales no cambian.

**BLK es la luz de fondo.** Unida a VCC queda siempre encendida. Con un pin PWM
(D3, D5 o D6) se puede bajar el brillo, si el módulo lo permite.

## Código

`basico/basico.ino` necesita **Adafruit ST7735 and ST7789 Library** y **Adafruit
GFX Library** (gestor de librerías). Dibuja un marco en la orilla, tres colores
con su letra y un cuadro que va y viene.

| Se ve | Qué es |
|---|---|
| el marco completo, R roja, V verde y A azul | todo bien |
| el fondo blanco y los colores en negativo | cambiar `MODELO` a `INITR_MINI160x80_PLUGIN` |
| la imagen recorrida o una orilla con basura | lo mismo |
| la R azul y la A roja | lo mismo; si con los dos modelos pasa, cambiar rojo por azul en `COLOR` |
| blanco o negro todo el tiempo | DC y RST cambiados, o un cable suelto |
| nada, ni luz | VCC, GND o BLK |

- **Más lento:** subir `PAUSA`.
- **De cabeza:** `GIRO = 3`.

Para que algo se mueva sin parpadear, se borra solo la parte que cambia. Si se
llama a `fillScreen()` en cada vuelta, se ve cómo se vuelve a dibujar la
pantalla.

### Para agregar botones

Un botón entre un pin y GND, sin resistencia, con `pinMode(pin, INPUT_PULLUP)`:
se lee `LOW` al presionar. Quedan libres D2 a D7 y A0 a A5. Para tres botones,
D2, D3 y D4. D12 no conviene: es parte del SPI.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente a 5 V |
|---|---|
| Uno | ~50 mA |
| Pantalla con la luz de fondo | 20 mA (ficha) |

Son unos 70 mA. Es poco, y eso decide la batería:

- **Power bank:** muchos se apagan solos con menos de 50–100 mA. Probar antes
  el que vayan a usar.
- **LiPo de 500 mAh con el TP4056 + boost a 5.0 V**, como el equipo 2: unas 4
  horas. El boost entra por el pin 5V del Uno, no por VIN ni por el jack (piden
  7 V o más), y la batería se desconecta al subir código.

## En la prenda

El Uno mide 69 x 53 mm y los cables se salen fácil de sus conectores: sujetarlos
cerca de la placa. Si hace falta que sea más chico, un Nano usa los mismos pines
y el mismo código.
