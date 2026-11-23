# Equipo 1 · ojo que sigue la cara

Un broche con un ojo que sigue la cara de quien está enfrente. El sensor
SEN0626 da la posición de la cara y dos servos mueven el ojo: uno de izquierda
a derecha y otro de arriba abajo. El mecanismo no está aquí, solo las
conexiones.

![Diagrama de conexiones](diagrama.png)

- `equipo1.md`: el caso, como lo planteó el equipo.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `ojo/ojo.ino`: código base. Compila para Arduino Nano.
- `AR3104-TP4056-Cargador-y-boost-6-1.jpg`: pinout del módulo de carga.

## Piezas

| Pieza | Nota |
|---|---|
| Arduino Nano | con salida 3V3 |
| SEN0626, sensor de gestos y rostros (DFRobot) | 3.3–5 V, 100 mA, I2C en 0x72; datos a 3.3 V |
| 2 servos SG90 de 180° (los azules) | no de 360°: el ojo tiene que quedarse en un ángulo |
| TP4056 2A con boost 4.5–27 V (HW-357 V3.0, verde) | salida ajustable; 2 A como máximo; carga por micro USB |
| LiPo de 3.7 V y 1500 mAh | la que ya tienen |
| Capacitor electrolítico de 1000 µF (6.3 V o más) | para los picos de los servos |
| 2 resistencias de 4.7 kΩ | I2C a 3.3 V sin convertidor |
| Media protoboard y cables | |

## Conexiones

| De | A | Cable |
|---|---|---|
| LiPo + / − | módulo BAT+ / BAT− | rojo / negro |
| módulo OUT+ | riel + de abajo | rojo |
| módulo OUT− | riel − de abajo | negro |
| Riel + y riel − de abajo | riel + y riel − de arriba | rojo / negro (puentes) |
| Nano **5V** | riel + | rojo |
| Nano GND | riel − | negro |
| Servo X: rojo / café | riel + / riel − de arriba | |
| Servo X: naranja (señal) | Nano **D9** | naranja |
| Servo Y: rojo / café | riel + / riel − de arriba | |
| Servo Y: naranja (señal) | Nano **D10** | naranja |
| Capacitor: pata + / pata − (la de la franja) | riel + / riel − de arriba | |
| SEN0626 D/T | Nano **A4** (SDA) | azul |
| SEN0626 C/R | Nano **A5** (SCL) | verde |
| SEN0626 VCC | Nano 5V | rojo |
| SEN0626 GND | Nano GND | negro |
| 4.7 kΩ | de Nano 3V3 a A4 | |
| 4.7 kΩ | de Nano 3V3 a A5 | |

El INT del sensor no se conecta. El selector I2C/UART va del lado I2C. En el
módulo, IN+ e IN− (otra entrada de carga, de 4.5 a 8 V) quedan libres; la carga
es por el micro USB.

## Antes de conectar

1. **Medir la salida del boost con multímetro y ajustarla a 5.0 V** con el
   tornillo del potenciómetro ("ajuste step-up"), sin nada conectado. Si sale más alta y entra
   por el pin 5V, quema el Nano y el sensor.
2. **La batería entra por 5V, no por VIN.** VIN pide 7 V o más; con 5 V la
   placa queda corta.
3. **Al subir código por USB, desconectar la batería.** Así el USB y el
   boost no alimentan el 5V al mismo tiempo.
4. **El sensor tarda unos 5 segundos en arrancar.** El código espera.

## Por qué así

**Los servos van directo del módulo, no a través del Nano.** El pin 5V del
Nano está unido al mismo riel, pero la corriente de los servos no pasa por la
placa. El capacitor amortigua el arranque. Si el Nano se reinicia cuando los
servos se mueven, falta el capacitor o la batería no alcanza.

**El sensor se alimenta del 5V del Nano y no del 3V3.** En el Nano clásico, el
3V3 da como máximo 50 mA y el sensor pide 100 mA. Al sensor le llega lo mismo
de los dos modos; lo que cambia es de dónde sale la corriente.

**Las dos resistencias reemplazan al convertidor de nivel.** El sensor
trabaja a 3.3 V en sus líneas de datos y el Nano a 5 V. `Wire` enciende
resistencias internas hacia 5 V; el código las apaga después de `begin()` y
las de 4.7 kΩ al 3V3 dejan el bus a 3.3 V. El Nano lee 3.3 V como alto. El 3V3
solo da la corriente de esas dos resistencias, menos de 2 mA.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente a 5 V |
|---|---|
| Nano | ~20–50 mA |
| SEN0626 | 100 mA (ficha) |
| Dos servos siguiendo una cara | ~0.1–0.3 A en promedio |
| Picos de arranque o servo bloqueado | hasta ~1–1.5 A |

En promedio son unos 0.25–0.35 A a 5 V. Con el boost, eso le pide a la
batería unos 0.4–0.6 A. Con 1500 mAh, **la autonomía es de 2 a 3 horas**.
El módulo carga a 1 A: de 1.5 a 2 horas para una carga completa.

Para que los picos no lleguen a 1 A:

- el código suaviza el movimiento (`SUAVIDAD`);
- el giro está limitado (`X_MIN`/`X_MAX`, `Y_MIN`/`Y_MAX`) para que el
  mecanismo no fuerce los servos contra un tope.

## Código

`ojo/ojo.ino` necesita la librería **DFRobot_GestureFaceDetection** (en el
gestor de librerías de Arduino; instala también DFRobot_RTU).

Qué ajustar con el monitor serial abierto a 115200:

- `CAM_Y_MAX`: la ficha da 0–640 para la posición, pero no aclara el rango de
  Y. Hay que ver qué números salen al subir y bajar la cara.
- `INVERTIR_X` / `INVERTIR_Y`: si el ojo se va al lado contrario.
- `X_MIN`, `X_MAX`, `Y_MIN`, `Y_MAX`: hasta dónde puede girar el ojo sin
  forzar el mecanismo.

El sensor detecta caras de 0.5 a 3 m, de los hombros hacia arriba.
