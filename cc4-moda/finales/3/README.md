# Equipo 3

Una prenda con cámara y cuatro paneles de LEDs: lo que ve la cámara aparece
dibujado en los paneles. Cada panel es de 8x8 y los cuatro forman un cuadrado
de 16x16. La prenda no está aquí, solo las conexiones y el código.

![Diagrama de conexiones](diagrama.png)

- `equipo3.md`: el caso.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `prueba_camara/prueba_camara.ino`: la cámara sola, sin paneles. Para saber si
  funciona y cómo entrega la imagen.
- `prueba/prueba.ino`: los paneles solos, sin cámara. Para saber cómo quedaron
  acomodados.
- `camara/camara.ino`: código base. Los tres compilan para ESP32-S3 (core 3.3.7
  y Adafruit NeoPixel 1.12.3). `prueba_camara` ya corrió en la placa (25 nov
  2026): cámara OV3660, 8 MB de PSRAM y unos 22 cuadros por segundo. Su
  página también. `camara` corrió en la placa con los LEDs en
  negro: 24–25 cuadros por segundo, sin reinicios. Falta probar los paneles.

## Análisis general

**Es viable.** El ESP32-S3 tiene memoria de sobra para esto y no necesita WiFi.
Cada cuadro se parte en 16 x 16 celdas y el color promedio de cada celda va a
un LED.

**El giro se resuelve en el código.** En este panel la entrada (DIN) y la
salida (DOUT) están en esquinas opuestas, sobre una diagonal de 45°. En el
prototipo, los datos entran abajo a la izquierda (panel 1), suben al 2, cruzan
al 3, arriba a la derecha, y bajan al 4. Los paneles 2 y 3 tienen el mismo
giro, así que el cable del 2 al 3 va en diagonal. Como los LEDs quedan en una
cuadrícula regular, basta decirle al programa cuánto se giró cada panel (180°,
270°, 270° y 90°); no hay que volver a soldar.

**Son 256 pixeles.** Con 16 x 16 se distinguen siluetas, movimiento, manchas de
color y una cara si llena el cuadro y tiene contraste. No se leen rasgos ni
texto. Ayuda verlo de lejos, o poner un difusor a unos milímetros de los LEDs
para que los puntos se junten.

**Lo delicado es la corriente.** 256 LEDs en blanco al máximo piden unos 15 A
(60 mA cada uno). El código calcula cuánto pide cada cuadro y lo baja para no
pasar de 1.5 A.

**Los datos salen a 3.3 V y los LEDs esperan 5 V.** El WS2812 reconoce un alto
a partir de 0.7 veces su voltaje: 3.5 V con 5.0 V exactos. El ESP32 da 3.3 V.
Muchas veces funciona con un cable corto, pero está fuera de la ficha. Ver
[Si parpadea](#si-parpadea).

## Qué revisar con el equipo

1. ~~Qué placa es.~~ Confirmado con `prueba_camara`: los pines de la cámara son
   los de las placas S3 CAM N16R8 más comunes.
2. Que los paneles digan CJMCU-8*8. Si son de otro modelo, el orden de los LEDs
   puede cambiar.
3. Dónde entran los datos. Hay lotes de este panel con los letreros DIN y DOUT
   intercambiados. Si no prende nada, entrar por el otro extremo.
4. Que entre panel y panel vayan tres cables (datos, 5 V y GND).
5. Si le quitaron a los paneles las tiras laterales. Con las tiras puestas
   queda un hueco en medio de la imagen.
6. De qué sale la corriente. Los LEDs no se alimentan del pin 5V ni del 3V3 de
   la placa.
7. Dónde va la cámara y hacia dónde ve: a quien está enfrente (espejo) o a otro
   lado (ventana).

## Piezas

| Pieza | Nota |
|---|---|
| ESP32-S3 CAM N16R8 con OV3660 | 16 MB de flash, 8 MB de PSRAM |
| 4 paneles CJMCU 8x8 WS2812 | 65 x 65 mm cada uno; juntos, 13 x 13 cm |
| Power bank USB de 5 V, 2.4–3 A | con salida USB-A |
| Adaptador USB-A a bornera | o un cable USB cortado: rojo 5 V, negro GND |
| Resistencia de 330 Ω | en la línea de datos, cerca del panel 1 |
| Capacitor electrolítico de 1000 µF (6.3 V o más) | entre 5 V y GND |
| Cable de hilos | más grueso para 5 V y GND (22 AWG) |

## Conexiones

| De | A | Cable |
|---|---|---|
| Bornera + / − | panel 1 +5V / GND (entrada) | rojo / negro |
| Bornera + / − | placa **5V** / GND | rojo / negro |
| Placa **GPIO14** | resistencia de 330 Ω → panel 1 DIN | verde |
| Panel 1 DOUT, +5V, GND | panel 2 DIN, +5V, GND | verde, rojo, negro |
| Panel 2 DOUT, +5V, GND | panel 3 DIN, +5V, GND | verde, rojo, negro |
| Panel 3 DOUT, +5V, GND | panel 4 DIN, +5V, GND | verde, rojo, negro |
| Panel 4 +5V, GND (salida) | panel 1 +5V, GND | rojo, negro; **sin datos** |
| Capacitor: pata + / pata − (la de la franja) | 5 V / GND | |

El orden y los giros salen de la foto del prototipo, vista por detrás (25 nov
2026). Se confirman con el paso 2 de `prueba.ino`. Si algo no coincide, el
cableado se queda como está: se ajusta la tabla `PANELES`, igual en los dos
códigos.

## Antes de conectar

1. **Para subir código, quitar el cable rojo del pin 5V de la placa.** Así la
   computadora y el power bank no alimentan el 5V al mismo tiempo. El GND se
   queda.
2. **Usar el puerto TTL** para subir código y ver el monitor serial. Con la
   cámara hacia arriba y los puertos a la izquierda, es el de abajo, del lado de
   BOOT y GND.
3. **Primero `prueba_camara.ino`**, con la placa sola y su cable USB. **Después
   `prueba.ino`**, ya con los paneles; gasta menos de 1 A.
4. **No pasar la corriente de los paneles por una protoboard.** Los contactos
   no aguantan bien 1.5 A.
5. **El cable del power bank, USB-A.** Muchos adaptadores USB-C sueltos no
   reciben corriente de un puerto USB-C.

## En el menú Herramientas

| Opción | Valor |
|---|---|
| Placa | ESP32S3 Dev Module |
| PSRAM | **OPI PSRAM** |
| Flash Size | 16MB (128Mb) |
| Partition Scheme | 16M Flash (3MB APP/9.9MB FATFS) |
| USB CDC On Boot | Disabled |

Librería: **Adafruit NeoPixel** (gestor de librerías). `prueba_camara.ino` no la
necesita.

## Código

### `prueba_camara/prueba_camara.ino`

La placa sola, sin paneles y sin power bank. Usa la misma configuración de
cámara que `camara.ino`.

1. Subir el código, abrir el monitor serial (115200) y presionar RST. Deben
   aparecer la PSRAM (8 MB) y la cámara (OV3660). Si algo falla, el mensaje dice
   qué revisar.
2. Cada dos segundos sale un dibujo de 16 x 16 hecho con letras: lo claro es `@`
   y lo oscuro es un espacio. Si el monitor es de fondo blanco, se ve en
   negativo.
3. Para ver la imagen, conectar el teléfono o la computadora a la red
   `camara-equipo3` (clave `dieciseis`) y abrir `http://192.168.4.1`. A la
   izquierda está la foto; a la derecha, lo que verían los paneles. Esa red no
   tiene internet; si el teléfono lo pregunta, seguir conectado.

Con la página abierta se revisa:

- **Cabeza arriba y sin girar**, a la derecha: si no, `GIRO_CAMARA`.
- **Espejo**: al mover la mano derecha, se mueve el lado derecho de la imagen.
  Si no es lo que se busca, `ESPEJO`.
- **Color**: algo rojo se ve rojo.
- **Foco**: la foto se ve nítida a la distancia a la que se va a usar. El lente
  trae una película que hay que quitar.
- **Que se entienda en 16 x 16**: la distancia, el fondo y la luz que funcionan.

Los ajustes de *Imagen* que queden bien se copian a `camara.ino`.

| Mensaje | Qué es |
|---|---|
| PSRAM: no aparece | falta OPI PSRAM en Herramientas |
| error 0x105 o 0x20001 | la cámara no contesta: listón o pines |
| error 0x106 o 0x20004 | falso contacto u otro modelo de cámara |
| Sin cuadro | contesta, pero no llega la imagen: listón |
| Imagen casi plana | tapa o película en el lente, o falta luz |

Aquí la imagen sí sale de la placa, por su propia red y solo mientras se prueba.
Con `PAGINA = false` no se prende el WiFi.

### `prueba/prueba.ino`

Repite cuatro pasos y los explica en el monitor serial (115200):

1. **Cada panel de un color**, en el orden en que llegan los datos: rojo, verde,
   azul y amarillo. Da el orden de los renglones de `PANELES`. Si un panel no
   prende, el problema está entre ese y el anterior.
2. **Un punto por panel**, del primer LED al último. La esquina donde arranca da
   el giro:

   | Arranca | Giro |
   |---|---|
   | arriba a la izquierda | 0 |
   | arriba a la derecha | 90 |
   | abajo a la derecha | 180 |
   | abajo a la izquierda | 270 |

   En cada renglón el punto debe empezar del mismo lado. Si va y viene,
   `ZIGZAG = true`.
3. **Una línea que baja y otra que va a la derecha.** Si se rompe, un giro está
   mal.
4. **Una F.** Si se lee bien, la tabla está lista para copiarse a `camara.ino`.

Todo se mira de frente. Por detrás, izquierda y derecha se invierten.

### `camara/camara.ino`

- **Se ve al revés o de lado:** `ESPEJO` y `GIRO_CAMARA`.
- **Muy tenue o muy fuerte:** `BRILLO`. El tope lo pone `LIMITE_MA`. Es lo que
  más cambia el consumo.
- **El fondo se queda prendido:** subir `UMBRAL`. Los puntos con menos luz se
  apagan completos. Con un fondo claro no sirve: lo que prende es el fondo.
- **Los puntos parpadean en la orilla de la figura:** subir `BORDE`.

  `BRILLO` y `UMBRAL` también se cambian desde el monitor serial, sin volver a
  subir: `b 0.2`, `u 90` (`u 0` quita el umbral). Cada dos segundos el monitor
  dice cuántos LEDs están prendidos y la corriente estimada. Al apagar se
  pierden; lo que quede bien se copia al código.
- **Tiembla o va con retraso:** `SUAVIDAD`.
- **Se lava o se ve plano:** `CONTRASTE`. Con `true`, lo más oscuro del cuadro
  se apaga y lo más claro llega al máximo.
- **Solo siluetas:** `BLANCO_Y_NEGRO`.

Si el panel 1 se queda en rojo tenue, la cámara no responde: revisar el listón
y que PSRAM esté en OPI PSRAM.

En este código la imagen no se guarda ni sale de la placa. Si el proyecto va a usarse entre
gente, vale la pena decirlo.

## Por qué así

**GPIO14.** La cámara ocupa del 4 al 13 y del 15 al 18; la PSRAM, del 35 al 37;
la microSD, del 38 al 40; el LED de la placa, el 48; el USB, el 19 y el 20. El
14 queda libre y está junto al pin 5V. También sirven el 21, el 47, el 41 y el
42.

**El anillo de 5 V y GND.** La corriente entra por los dos extremos de la
cadena y recorre la mitad de las pistas. Si solo entra por el panel 1, el 4 se
ve más oscuro o más rojo. Los datos no cierran el anillo: entran por el panel 1
y terminan en el 4.

**La resistencia y el capacitor.** La resistencia limpia la señal y protege el
primer LED. El capacitor amortigua los cambios bruscos de brillo.

**`SET_LOOP_TASK_STACK_SIZE`.** Al mandar 256 LEDs, la librería aparta 24 KB de
memoria temporal y `loop()` solo tiene 8 KB. Sin esa línea la placa se reinicia
una y otra vez.

**240 x 240 sin comprimir.** Se divide exacto entre 16: cada LED es el promedio
de 15 x 15 pixeles. Con JPEG habría que descomprimir cada cuadro.

## Si parpadea

En este orden:

1. Revisar que el GND de la placa y el de los paneles estén unidos.
2. Acortar el cable entre el GPIO14 y el panel 1 (menos de 15 cm).
3. Poner un **74AHCT125** (o 74HCT245) alimentado a 5 V entre el GPIO14 y la
   resistencia. Sube la señal de 3.3 a 5 V. El convertidor de 4 canales que se
   usa para I2C suele ser lento para estos LEDs.

Si lo que pasa es que la placa se reinicia, es la corriente: bajar `LIMITE_MA`
y revisar el power bank y el cable.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente a 5 V |
|---|---|
| ESP32-S3 con la cámara, sin WiFi | ~0.2–0.3 A |
| Paneles apagados | ~0.25 A |
| Paneles con una imagen promedio | ~0.5–1 A |
| Paneles en el tope (`LIMITE_MA`) | 1.5 A |
| Paneles en blanco, sin límite | ~15 A |

Un power bank de 10 000 mAh entrega unos 6000 mAh a 5 V: **de 3 a 8 horas**,
según la imagen y el brillo. Pesa unos 200 g.

El límite es un cálculo por software. Si un sketch distinto manda blanco al
máximo, el power bank se apaga o el cable se calienta.

## En la prenda

- **Rígido.** Son 13 x 13 cm sin flexión; necesita un respaldo para que el peso
  no cuelgue de las soldaduras.
- **Calor.** En el tope son unos 7.5 W. Separar los paneles de la piel y dejar
  que circule el aire. La placa también se calienta con la cámara encendida.
- **Cables.** Los del anillo son cortos y no se doblan si los cuatro paneles
  van sobre el mismo respaldo. El que se mueve es el que va a la placa y al
  power bank: sujetarlo cerca de cada soldadura.
- **Cámara.** El listón es frágil y se suelta. La placa tiene que ir firme y con
  el lente libre.
- **Reflejo.** Si los paneles quedan frente a un espejo o muy cerca de la
  cámara, la cámara ve sus propios LEDs.
