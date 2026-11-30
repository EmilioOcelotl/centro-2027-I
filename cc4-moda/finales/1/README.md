# Equipo 1

Un broche con un ojo que sigue a quien está enfrente y parpadea con una seña.
El sensor SEN0626 detecta la cara y los gestos. El motor 1 mueve el ojo de
izquierda a derecha; el motor 2 mueve el párpado: 🤚 abierto, puño cerrado,
🤚 abierto otra vez. El mecanismo no está aquí, solo las conexiones.

![Diagrama de conexiones](diagrama.png)

- `equipo1.md`: el caso, como lo planteó el equipo.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `ojo/ojo.ino`: código base. Compila para Arduino Nano.
- `prueba_motores/prueba_motores.ino`: mueve solo los servos, sin sensor.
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
| Servo X (motor 1, ojo): naranja (señal) | Nano **D9** | naranja |
| Servo Y: rojo / café | riel + / riel − de arriba | |
| Servo Y (motor 2, párpado): naranja (señal) | Nano **D10** | naranja |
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

El código mueve los servos rápido, así que los picos pueden pasar de 1 A. Por
eso importan el capacitor y que los servos salgan del módulo. El giro está
limitado (`OJO_MIN`/`OJO_MAX`, `PARPADO_ABIERTO`/`PARPADO_CERRADO`) para que el
mecanismo no los fuerce contra un tope. Si el Nano se reinicia al moverse, bajar
`SUAVIDAD_PARPADO` a 0.6.

## Si el sensor funciona y los servos no se mueven

El sensor toma su corriente del Nano y los servos del riel de arriba. Por eso
el sensor puede funcionar aunque a los servos no les llegue nada. Subir
`prueba_motores.ino` y revisar en este orden:

1. **Los dos puentes** entre los rieles de abajo y los de arriba (rojo y negro,
   a la izquierda). Si uno se suelta, los dos servos se apagan a la vez.
2. **Medir 5 V en el cable del servo**, entre el rojo y el café, con la batería
   conectada. Debe dar de 4.7 a 5.2 V, también mientras se mueve.
3. **Los cables de señal**: D9 y D10.
4. **Girar el eje con la mano, despacio, con todo encendido.** Si opone
   resistencia, tiene corriente y señal, y lo que falta está en el código o en el
   mecanismo. Si gira suelto, no le llega corriente o señal, o está quemado.
5. **Probar cada servo solo, fuera del mecanismo.** Si uno se calienta, zumba o
   no se mueve con 5 V y señal, hay que cambiarlo.

## Si los servos se mueven con poca fuerza

1. **Probar con la batería, no por USB.** Por USB los servos toman su corriente
   a través del Nano y quedan débiles.
2. **Medir el riel de 5 V mientras se mueven.** Si baja de 4.7 V, faltan el
   capacitor, carga en la batería o cables más cortos. El boost no se sube de
   5 V: el Nano está en el mismo riel.
3. **Acercar la pieza al eje.** Un brazo a la mitad de largo da el doble de
   fuerza, y menos peso también ayuda.
4. **Revisar que nada roce** moviendo el mecanismo a mano, sin corriente.
5. Si aún falta, un MG90S (engranes de metal) es del mismo tamaño y tiene algo
   más de fuerza.

## Código

`ojo/ojo.ino` necesita la librería **DFRobot_GestureFaceDetection** (en el
gestor de librerías de Arduino; instala también DFRobot_RTU).

**El sensor no reconoce el puño.** Da cinco gestos (👍 👌 🤚 ✌ 🤙) y todo lo
demás es 0: lo mismo un puño que ninguna mano. El código toma como puño que la
🤚 estaba y ya no está. Por eso, al bajar la mano el párpado también se cierra,
y se abre solo después de 1.5 segundos (`MAX_CERRADO_MS`). Para volver a
cerrarlo hace falta mostrar otra 🤚.

**El sensor busca gestos solo si ve una cara.** Hace la seña la persona que
está enfrente, con la cara y la mano a la vista, de 0.5 a 3 m (mejor de 1 a 2)
y sin que la mano tape la cara.

Qué ajustar con el monitor serial abierto a 115200:

- `gesto=`: 3 es la 🤚. Hay que ver qué sale con el puño; cualquier número que
  no sea 3 sirve.
- `INVERTIR_OJO`: si el ojo se va al lado contrario.
- `OJO_MIN`, `OJO_MAX`: hasta dónde puede girar sin forzar el mecanismo.
- `CARA_MIN`, `CARA_MAX`: entre más juntos, más se mueve el ojo con el mismo
  paso de la persona.
- `SUAVIDAD_OJO`, `SUAVIDAD_PARPADO`: 1.0 es lo más rápido y lo más fuerte.
- `ZONA_MUERTA`: más alta si el ojo tiembla.
- `PARPADO_ABIERTO`, `PARPADO_CERRADO`: los dos ángulos del párpado. Si cierra
  cuando debe abrir, intercambiarlos.
- `LECTURAS_SEGUIDAS`: más alto si parpadea solo, más bajo si responde tarde.
- `CONFIANZA_GESTO`: más alto si confunde otras señas con la 🤚.

Los gestos, el 0 y el rango de 0 a 640 salen de la
[wiki de DFRobot](https://wiki.dfrobot.com/sen0626/). La lógica se probó en
simulación; falta probarla en la placa.
