# Equipo 5

Un sensor de distancia que mueve un servo y dos tiras de luz, con una LilyPad.

![Diagrama de conexiones](diagrama.png)

- `equipo5.md`: el caso.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `prueba/prueba.ino`: prueba de todo junto (distancia → color y giro). Compila
  para LilyPad Arduino USB; falta probarlo en la placa.

## Piezas

| Pieza | Nota |
|---|---|
| LilyPad Arduino USB (ATmega32U4, 3.3 V, 8 MHz) | 50 mm; pines 2, 3, 9, 10, 11 y A2–A5 |
| VL53L0X (módulo GY-VL53L0XV2 o parecido) | I2C; mide hasta ~1.2 m |
| 2 tiras de 3 WS2812B | 5 V |
| Servo SG90 | |
| TP4056 2A con boost 4.5–27 V (HW-357 V3.0, verde) | carga a 1 A por micro USB; salida ajustable |
| **LiPo de 3.7 V y 1200 mAh, con placa de protección** | por comprar; ver [La pila](#la-pila) |
| Cable micro USB de dos hilos | uno viejo cortado sirve; ver [Cómo entra la LilyPad](#cómo-entra-la-lilypad) |
| Interruptor deslizable (SS12D00) | apaga todo menos la carga |
| Diodo 1N4007 | **opcional**; ver [El diodo](#el-diodo-opcional) |
| 2 resistencias de 330 Ω | una por tira, en la línea de datos |
| Capacitor electrolítico de 1000 µF (6.3 V o más) | **opcional**; ver [El capacitor](#el-capacitor-opcional) |

## Conexiones

| De | A | Cable |
|---|---|---|
| LiPo | BAT+ y BAT− del módulo | rojo, negro |
| OUT+ del módulo | interruptor (pata del centro) → riel de 5 V | rojo |
| OUT− del módulo | riel de GND | negro |
| Rieles de 5 V y GND | cable micro USB → LilyPad | rojo, negro |
| − de la LilyPad | riel de GND | negro |
| Rieles de 5 V y GND | servo (rojo y café) | rojo, café |
| Riel de 5 V | +5V de las dos tiras | rojo |
| Riel de GND | GND de las dos tiras | negro |
| LilyPad **11** | servo, cable naranja | naranja |
| LilyPad **10** | 330 Ω → DIN de la tira 1 | verde |
| LilyPad **9** | 330 Ω → DIN de la tira 2 | amarillo |
| LilyPad **+** (3.3 V) | VIN del sensor | rojo |
| LilyPad **−** | GND del sensor | negro |
| LilyPad **2** | SDA del sensor | azul |
| LilyPad **3** | SCL del sensor | morado |

GPIO1 y XSHUT del sensor quedan sin conectar. El diodo y el capacitor, si hacen
falta, se agregan después; ver abajo.

## Antes de conectar

1. **Medir la salida del boost con multímetro y ajustarla a 5.0 V**, con el
   tornillo del potenciómetro y sin nada conectado. Si sale más alta, quema la
   LilyPad, las tiras y el servo.
2. **Nada en el conector JST de la LilyPad.** Ese conector es la entrada de su
   propio cargador. La pila va al módulo, no a la placa.
3. **El interruptor de la LilyPad en ON.** En CHG solo carga y no corre el
   programa.
4. **+ de la LilyPad es una salida de 3.3 V**, no una entrada. Solo alimenta
   el sensor.
5. **Quitar la película del sensor** si trae una (amarilla o naranja).

## Por qué así

### Cómo entra la LilyPad

La LilyPad Arduino USB no tiene pin de 5 V ni de batería: solo tiene `+` y `−`,
y `+` es la salida de su regulador. Se alimenta por su micro USB o por una pila
en su JST. El JST no sirve aquí: va al cargador de la placa, y meterle 5 V del
boost lo pone fuera de su ficha. Por eso entra por el micro USB, con un cable
de dos hilos: rojo al 5 V y negro al GND. Si se corta un cable viejo, los otros
dos hilos (verde y blanco) se aíslan y no se usan.

**Para subir código** se desconecta ese cable y se conecta la computadora. Es
el mismo puerto, así que las dos fuentes nunca quedan juntas. El cable negro
del `−` de la LilyPad al riel de GND está para eso: sin él, al conectar la
computadora la LilyPad y las tiras no comparten tierra. Con el interruptor
encendido se puede ver todo funcionando con el monitor serial abierto.

### Las tiras

**El 5 V y el GND van del lado de la salida.** En una tira el +5V y el GND
corren de punta a punta, así que se pueden soldar en cualquier extremo. En el
diagrama así no se cruzan con los datos. Si en la prenda conviene soldar los
tres cables del lado de la entrada, también funciona. Lo que no cambia es que
**DIN va en la entrada** (la flecha de la tira apunta hacia fuera de ella).

**Las resistencias de 330 Ω** van cerca de la tira y protegen la entrada del
primer LED.

### El diodo (opcional)

La LilyPad trabaja a 3.3 V. Según su ficha, una WS2812B lee como alto lo que
pase del 70 % de su alimentación: a 5 V pide 3.5 V. En la práctica muchas leen
bien con 3.3 V, sobre todo con cables cortos y pocos LEDs, pero depende del
lote. Por eso primero se prueba sin diodo, con el 5 V directo a las tiras.

**Si el primer LED sale de un color raro, hay parpadeos al azar o una tira no
responde**, se pone un 1N4007 en el cable rojo que va a las tiras, con la banda
hacia las tiras. Baja su alimentación a unos 4.3 V: a ese voltaje piden 3.0 V y
la LilyPad alcanza. Se ven casi igual. Un diodo sirve para las dos tiras. El
servo y la LilyPad siguen a 5 V.

### El servo

El servo va directo a los rieles, no a la LilyPad. Toma 5 V completos y acepta
la señal de 3.3 V.

### El capacitor (opcional)

Es una precaución. Con una sola SG90 y una pila de 1200 mAh, lo más probable es
que no haga falta: probar sin él. **Si la LilyPad se reinicia cuando el servo
arranca** (las tiras se apagan un momento o el servo vuelve al centro), se pone
el de 1000 µF entre los rieles de 5 V y GND, cerca del servo, con la pata − (la
de la franja) al GND.

### El sensor

El VL53L0X va a 3.3 V, igual que la LilyPad, así que no hace falta convertir
niveles. El módulo trae sus resistencias en SDA y SCL. En la LilyPad USB el I2C
está en **2 (SDA) y 3 (SCL)**, no en A4 y A5 como en el Uno o el Nano.

## Código

`prueba/prueba.ino` necesita **VL53L0X** (de Pololu), **Adafruit NeoPixel** y
**Servo** (gestor de librerías). Placa: **LilyPad Arduino USB**.

| Se ve | Qué es |
|---|---|
| al encender, las dos tiras en verde y el servo al centro | tiras y servo bien |
| las tiras de rojo (cerca) a azul (lejos) y el servo girando | todo bien |
| las tiras parpadean en rojo | el sensor no contesta: VIN, GND, 2 y 3 |
| una tira no prende | su 5 V, su GND o su DIN; que DIN esté en la entrada |
| colores raros o parpadeos | poner el diodo; revisar que la tierra sea común |
| la LilyPad se reinicia cuando el servo se mueve | poner el capacitor; revisar la carga de la pila |

Ajustes al inicio del código: `CERCA` y `LEJOS` (milímetros), los ángulos del
servo, `BRILLO` y `SUAVE`.

**Por qué Pololu y no Adafruit_VL53L0X.** La LilyPad tiene 28 KB para el
programa. Con la de Adafruit, la prueba sola ocupa el 86 %; con la de Pololu,
el 53 %. Les queda lugar para su código.

**Al escribir su código:**

- **Mandar a las tiras solo cuando cambia el color.** Mientras escribe en una
  tira, la placa no atiende al servo, y si lo hace a cada vuelta el servo
  tiembla. La prueba ya lo hace así.
- **9 y 10 ya no dan PWM** cuando se usa `Servo`, porque la librería ocupa ese
  temporizador. Aquí no importa: las tiras no usan PWM.
- **Al subir código**, la placa a veces cambia de puerto. Si no sube, apretar
  dos veces el botón de reset justo cuando el IDE dice "Subiendo".

## La pila

**Una LiPo de 3.7 V y 1200 mAh, con placa de protección y cables o conector
JST-PH de 2 pines.** Plana, para la prenda: por ejemplo la 103040 (10 × 30 ×
40 mm, 1200 mAh) o la 503450 (5 × 34 × 50 mm, 1000 mAh).

- **No menos de 1000 mAh.** El módulo carga a 1 A, y una LiPo no debe cargarse
  a más de su capacidad por hora (1C). Con 500 mAh se cargaría al doble.
- **Con protección**: la placa chica pegada a la pila que la corta si se
  descarga de más o hay un corto.
- **Una sola celda de 3.7 V.** Nunca dos en serie.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente a 5 V |
|---|---|
| LilyPad | ~20 mA |
| VL53L0X | ~20 mA |
| 6 LEDs con `BRILLO` en 40 | ~25 mA (360 mA en blanco a todo brillo) |
| Servo moviéndose | ~0.1–0.3 A en promedio |
| Picos de arranque o servo bloqueado | hasta ~1 A |

En promedio son unos 0.2–0.35 A a 5 V. Con el boost, eso le pide a la batería
unos 0.3–0.55 A. Con 1200 mAh, **la autonomía es de 2 a 3 horas**. Carga
completa en 1.5 horas, más o menos. Si el servo se mueve poco, dura más.

## En la prenda

- **Cable para el 5 V y el GND, no hilo conductivo.** El hilo tiene demasiada
  resistencia para la corriente del servo y las tiras. Para señales cortas sí
  sirve, y la LilyPad está hecha para coserse.
- **Una ventana en la tela para el sensor.** Cualquier tela enfrente le cambia
  la medida. Ve en un cono angosto, de unos 25°.
- **El interruptor donde se alcance.** El de la LilyPad solo apaga la placa:
  el boost, las tiras y el servo siguen gastando pila.
- **Para cargar** se conecta el micro USB del módulo, no el de la LilyPad.

## Qué revisar con el equipo

1. **Qué hace la pieza**: qué pasa cerca y qué pasa lejos. La prueba solo
   comprueba que todo responde.
2. **Si las dos tiras hacen siempre lo mismo.** Si es así, pueden ir en cadena
   (DOUT de la 1 al DIN de la 2) en un solo pin, y queda libre el otro.
3. **Qué modelo de VL53L0X tienen.** El diagrama dibuja el GY-VL53L0XV2. Otros
   ordenan los pines distinto: seguir los letreros.
4. **Dónde va cada cosa en la prenda** y qué tan largos quedan los cables.
