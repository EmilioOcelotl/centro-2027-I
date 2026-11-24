# Equipo 2

Una diadema con dos servos que se mueven despacio, sin sensor: el movimiento
está programado. El PCA9685 se queda porque el proyecto puede crecer a más
motores. El mecanismo no está aquí, solo las conexiones.

![Diagrama de conexiones](diagrama.png)

- `equipo2.md`: el caso.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `basico/basico.ino`: para empezar. Los dos servos van y vienen despacio.
- `diadema/diadema.ino`: el siguiente paso, con un ritmo distinto para cada
  servo. Los dos compilan para Arduino Nano.

## Piezas

| Pieza | Nota |
|---|---|
| Arduino Nano | |
| PCA9685, 16 canales PWM por I2C | dirección 0x40; VCC alimenta el chip, V+ los servos |
| 2 servos SG90 de 180° (los azules) | los mismos del equipo 1 |
| TP4056 2A con boost 4.5–27 V (HW-357 V3.0, verde) | salida ajustable; carga por micro USB |
| LiPo de 3.7 V y 500 mAh | se puede sumar una segunda; ver [Segunda pila](#segunda-pila-opcional) |
| Capacitor electrolítico de 1000 µF (6.3 V o más) | para los picos de los servos |
| Media protoboard y cables | |

## Conexiones

| De | A | Cable |
|---|---|---|
| LiPo + / − | módulo BAT+ / BAT− | rojo / negro |
| módulo OUT+ / OUT− | riel + / riel − de abajo | rojo / negro |
| Nano 5V / GND | riel + / riel − | rojo / negro |
| PCA9685 VCC / GND (tira izquierda) | riel + / riel − | rojo / negro |
| PCA9685 SDA | Nano **A4** | azul |
| PCA9685 SCL | Nano **A5** | verde |
| PCA9685 bornera V+ / GND | riel + / riel − | rojo / negro |
| Capacitor: pata + / pata − (la de la franja) | riel + / riel − | |
| Servo 0 | **canal 0** | café hacia el borde (GND), naranja hacia el número |
| Servo 1 | **canal 1** | igual |

OE no se conecta. La tira de la derecha es la misma que la de la izquierda;
basta con una.

## Antes de conectar

1. **Medir la salida del boost con multímetro y ajustarla a 5.0 V**, sin nada
   conectado.
2. **No confundir VCC con V+ en el PCA9685.** Por VCC solo pasa la corriente
   del chip. Los servos toman la suya de la bornera.
3. **Al subir código por USB, desconectar la batería.**
4. **Cargar a la vista y fuera de la diadema.** El módulo carga a 1 A, el
   doble de lo recomendable para una pila de 500 mAh. Si la pila se calienta
   o se infla, desconectarla. Con la segunda pila esto se resuelve (ver abajo).

## Segunda pila (opcional)

Con una pila funciona. La segunda da el doble de autonomía y reparte la carga
y los picos de los servos entre las dos. Va **en paralelo**: + con + y − con −,
y de ahí a BAT+ y BAT− del módulo.

- **Iguales:** mismo modelo y capacidad, cada una con su placa de protección.
- **Mismo voltaje antes de unirlas:** cargar cada una por separado y medir que
  la diferencia sea menor a 0.1 V. Si una está más baja, la otra le descarga
  una corriente fuerte en cuanto se tocan.
- **Una vez unidas, se quedan unidas:** se cargan y se usan como una sola.
- **Nunca en serie.** El TP4056 carga una sola celda y el boost espera de 3.7
  a 4.2 V a la entrada; en serie serían 7.4 V.

En la diadema puede ir una pila de cada lado para repartir el peso.

## Por qué así

**El PCA9685 y los servos.** Con dos servos, el Nano podría moverlos solo
(como en el equipo 1). El PCA9685 se justifica porque el proyecto puede
crecer: tiene 16 canales y cada uno lleva su propio V+ y GND. No hay problema
de niveles: el PCA9685 y el Nano trabajan a 5 V, y el módulo trae sus propias
resistencias en SDA y SCL.

**El capacitor.** Es una precaución, no una pieza indispensable. Con una sola
pila de 500 mAh, el arranque de un servo puede bajar el voltaje y reiniciar el
Nano; el capacitor amortigua ese pico. Como aquí el movimiento es lento, puede
que no haga falta: probar sin él y ponerlo si el Nano se reinicia cuando los
servos se mueven. Algunos módulos PCA9685 traen capacitor en V+; si el suyo lo
trae, el de 1000 µF sobra.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente a 5 V |
|---|---|
| Nano | ~20–50 mA |
| PCA9685 | ~10 mA |
| Dos servos moviéndose despacio | ~0.1–0.2 A en promedio |
| Picos de arranque o servo bloqueado | hasta ~1–1.5 A |

En promedio son unos 0.13–0.26 A a 5 V; con el boost, eso le pide a la
batería unos 0.2–0.4 A.

| | Autonomía | Carga completa |
|---|---|---|
| Una pila (500 mAh) | de 1 a 2 horas | de 40 minutos a 1 hora |
| Dos pilas en paralelo (1000 mAh) | de 2 a 4 horas | de 1 a 1.5 horas |

El movimiento lento ayuda: los servos piden menos corriente que en saltos
bruscos. Cada servo que se agregue suma su propio consumo. Con más de cuatro
servos moviéndose a la vez hay que revisar si el boost (2 A como máximo) y la
batería alcanzan; con una sola pila de 500 mAh, antes.

## En la diadema

- **Peso.** Todo junto suma unos 50 g sin la estructura (unos 60 g con la
  segunda pila). Conviene repartirlo: la pila, el módulo, el Nano y el PCA9685
  donde no se cargue todo en un punto.
- **Cables.** Pasan por la curva de la diadema y se doblan cada vez que se pone
  y se quita. Cable de hilos, no rígido, y sujeto cerca de cada conexión.
- **Pilas.** No se doblan ni se perforan; mejor dentro de una funda.
- **Ruido.** El SG90 zumba cuando sostiene una posición. Aquí siempre se está
  moviendo, así que zumba menos, pero cerca de la oreja se oye.
- **Cabello.** Que el mecanismo no lo atrape.

## Código

Los dos necesitan la librería **Adafruit PWM Servo Driver Library** (gestor
de librerías de Arduino).

### `basico/basico.ino`

Para comprobar que todo está bien conectado. Los dos servos van de un extremo
al otro, un grado a la vez, y descansan en cada extremo. El servo 1 va al
revés del servo 0, como un espejo. Con los valores de inicio, cada recorrido
tarda unos 2.5 segundos.

- **Más lento:** subir `PAUSA` (milisegundos entre grado y grado).
- **Menos recorrido:** acercar `MINIMO` y `MAXIMO`.
- **Más o menos quieto en los extremos:** cambiar `DESCANSO`.
- **Que vayan iguales y no en espejo:** en `loop()`, cambiar
  `MINIMO + MAXIMO - angulo` por `angulo`.

### `diadema/diadema.ino`

Cuando lo básico funciona. Cada servo es una fila en la tabla `SERVOS`: canal,
ángulo mínimo, ángulo máximo, segundos por ciclo (ir y volver) y desfase. Va y
viene con una curva de seno, así que frena antes de cada extremo y arranca
despacio.

- **Más lento:** subir `segundos`.
- **Menos recorrido:** acercar `minimo` y `maximo`.
- **Que no vayan iguales:** cambiar `desfase` (de 0 a 1).
- **Agregar un servo:** sumar una fila con su canal.

En los dos, `PULSO_MIN` y `PULSO_MAX` dan el pulso para 0° y 180°. Si el servo
zumba o forcejea en un extremo, ajustarlos.
