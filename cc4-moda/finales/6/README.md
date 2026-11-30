# Equipo 6

Una pulsera que lee el pulso. Mientras el ritmo se mantiene cerca del de la
persona, la tira es verde; si sube, pasa a ámbar y luego a rojo como
advertencia. Con una placa UNIT Pulsar ESP32-H2 y una LiPo que la placa carga
sola.

![Diagrama de conexiones](diagrama.png)

- `equipo6.md`: el caso.
- `diagrama.png` y `diagrama.svg`: el diagrama. Sale de `diagrama.py`
  (`python3 diagrama.py`).
- `prueba_sensor/prueba_sensor.ino`: solo el sensor, para ver la onda del
  pulso en el Serial Plotter y decidir dónde va.
- `pulsera/pulsera.ino`: la pieza. Latidos, pulsaciones por minuto,
  calibración con el ritmo de la persona y colores.

Los dos compilan para ESP32-H2 (core 3.3.7 y Adafruit NeoPixel 1.12.3). Falta
probarlos en la placa. La detección de latidos se probó con señales simuladas:
cuenta bien con señal clara, con ruido y con un ritmo que sube de 70 a 95.

## Piezas

| Pieza | Nota |
|---|---|
| UNIT Pulsar ESP32-H2 | formato Arduino Nano; lógica a 3.3 V; carga la LiPo a 200 mA |
| Sensor de pulso XD-58D | tipo Pulse Sensor Amped: salida analógica, 3–5 V |
| Tira de 6 WS2812B | |
| LiPo de 3.7 V con placa de protección | 200 mAh o más; conector JST PH 2.0 de 2 pines |
| Interruptor deslizable (SS12D00) | **opcional**; ver [Sin interruptor](#sin-interruptor) |
| Resistencia de 330 Ω | en la línea de datos, cerca de la tira |

## Conexiones

| De | A | Cable |
|---|---|---|
| LiPo + | interruptor (pata del centro) | rojo |
| Interruptor (pata 1) | BAT+ del conector de la placa, y + de la tira | rojo |
| Sin interruptor: LiPo + | BAT+ del conector de la placa, y + de la tira | rojo |
| LiPo − | BAT− del conector de la placa | negro |
| Placa **D4** (GPIO10) | 330 Ω → DIN de la tira | verde |
| Placa **GND** (hilera de D4) | GND de la tira | negro |
| Sensor **S** | placa **A3** (GPIO3) | morado |
| Sensor **+** | placa **3V3** | rojo |
| Sensor **−** | placa **GND** (hilera de A3) | negro |

Para los pines del sensor, seguir los letreros de la pieza: el dibujo los pone
en el orden +, S, −.

## Antes de conectar

1. **Revisar la polaridad de la pila contra la placa.** El rojo tiene que
   llegar al + del conector. Muchas pilas traen el conector al revés; si es
   así, se cambian los cables de lugar en el conector, no se fuerza.
2. **En el menú Herramientas, USB CDC On Boot: Enabled.** La placa no tiene un
   chip USB aparte: sin esa opción, el monitor serial no muestra nada.
3. **Primero `prueba_sensor.ino`**, sin la tira. Después `pulsera.ino`.
4. **Para cargar la pila**, el USB-C conectado. Si llevan interruptor, tiene
   que estar encendido: apagado, la pila queda desconectada y no carga.

## Sin interruptor

El interruptor es opcional. Sin él, el + de la pila va directo al conector de
la placa y al + de la tira, y la pulsera está encendida siempre que la pila esté
conectada. Para apagarla se desconecta la pila del conector; para eso conviene
que el conector quede donde se alcance. Con la pila conectada y sin usarla, la
pila se vacía en unas horas.

## En el menú Herramientas

| Opción | Valor |
|---|---|
| Placa | ESP32H2 Dev Module |
| USB CDC On Boot | **Enabled** |

Librería: **Adafruit NeoPixel** (gestor de librerías). `prueba_sensor.ino` no
la necesita.

## ¿Muñeca o dedo?

Este sensor está pensado para la yema del dedo o el lóbulo de la oreja. Ahí
la piel es delgada y la señal es clara. En la muñeca la señal es más débil, y
mover el brazo se puede leer como latidos. **Vale la pena probar las dos antes
de decidir la forma de la pulsera.**

Con `prueba_sensor.ino` y el Serial Plotter abierto:

1. **En un dedo**, apoyando la yema sin apretar de más: tiene que verse un pico
   por latido, parejo. Anotar la amplitud que da el monitor serial.
2. **En la muñeca**, por dentro, donde se siente el pulso, con el sensor
   apretado contra la piel (una liga o velcro). Anotar la amplitud.
3. **En la muñeca, moviendo el brazo** como se movería con la pulsera puesta.

Si en la muñeca se ven los picos y la amplitud queda arriba de unos 25, la
pulsera puede llevar el sensor ahí. Si no, el sensor puede ir en un anillo o un
dedal unido a la pulsera con un cable corto. En los dos casos:

- **Que no se mueva.** El sensor apretado contra la piel, sin que se deslice.
- **Que no le entre luz de afuera.** Tela opaca encima del sensor.
- **Cubrir la cara del sensor** con vinil o cinta transparente: tiene
  componentes al descubierto y va a estar en contacto con la piel y el sudor.

`AMPLITUD_MIN` en `pulsera.ino` se ajusta con lo que dé esta prueba: abajo de
la amplitud con el sensor puesto, arriba de la amplitud sin él.

## Qué quiere decir «sube»

La alerta no es un número fijo. El ritmo en reposo cambia mucho entre una
persona y otra: 60 puede ser normal para alguien y 90 para otra. Por eso la
pulsera mide primero el ritmo de quien la trae puesta y avisa cuando sube
respecto a ese ritmo.

1. **Al ponérsela**, la tira se pone azul y mide durante 30 segundos. Conviene
   estar quieta en ese tiempo. Ese promedio es la base.
2. **Después**, verde mientras el ritmo está cerca de la base; va pasando a
   ámbar mientras sube.
3. **Rojo** cuando llega a la base más `SUBIDA` (15 por minuto). Regresa a
   verde cuando baja 5 de ese límite (`HISTERESIS`), para que no parpadee entre
   los dos colores cuando el ritmo está justo en el límite.
4. **Otra persona**: el botón BOOT de la placa vuelve a calibrar. También se
   recalibra sola si pasan 10 segundos sin señal.

Es un indicador de cambio, no un aparato médico. En la presentación conviene
decirlo así.

## Código

### `prueba_sensor/prueba_sensor.ino`

Lee el sensor 500 veces por segundo y manda al Serial Plotter la señal y hasta
dónde sube y baja. Cada dos segundos escribe la amplitud en el monitor serial.

### `pulsera/pulsera.ino`

| Se ve | Qué es |
|---|---|
| blanco tenue | sin señal: el sensor no toca la piel, se movió o `AMPLITUD_MIN` está muy alto |
| azul | calibrando, 30 segundos |
| verde que pasa a ámbar | normal; ámbar es cerca del límite |
| rojo | alerta |
| un pulso de brillo | cada latido (`LATIDO_VISIBLE`) |

En el monitor serial sale cada latido: pulsaciones por minuto, base y estado.

Ajustes al inicio del código:

- `SUBIDA`, `HISTERESIS`, `CALIBRAR_MS`: la alerta.
- `AMPLITUD_MIN`: con la prueba del sensor.
- `FILTRO`: más bajo si cuenta latidos de más.
- `BRILLO`, `SUAVE`, `LATIDO_VISIBLE`: la tira.

**Cómo cuenta los latidos.** La señal se filtra un poco. El programa sigue
hasta dónde sube y baja, y cuenta un latido cuando la señal cruza hacia arriba
el 65 % de ese rango; para contar otro tiene que bajar del 35 %. Ignora lo que
llegue muy pronto (menos de 300 ms, o menos del 60 % del intervalo de
siempre), que suele ser ruido. Las pulsaciones por minuto salen del promedio
de los últimos 8 intervalos.

## Por qué así

**La pila va al conector de la placa.** La Pulsar H2 trae su propio cargador
(MCP73831, 200 mA) y su regulador de 3.3 V. No hace falta el módulo TP4056 con
boost de otros equipos.

**La tira toma + directo de la pila**, después del interruptor: 3.7–4.2 V. A
ese voltaje la WS2812B funciona y lee bien los datos de 3.3 V de la placa, sin
diodo. Con la pila casi vacía (menos de ~3.5 V) puede fallar el primer LED:
es momento de cargar. El pin VSYS no conviene: con el USB conectado sube a casi 5 V,
y a 5 V los datos de 3.3 V quedan justos.

**El sensor va a 3V3**, así su señal nunca pasa de 3.3 V, que es lo que aguanta
la placa.

**Pines que no se usan:** D2 (GPIO8) tiene el LED RGB de la placa, D3 (GPIO9)
es BOOT, D8 y D9 son el USB y D13 tiene el LED de la placa. El pinout y el
esquemático de UNIT no nombran igual algunas entradas analógicas; A3 sí
coincide en los dos (GPIO3), y en el código se usa el número de GPIO.

## Consumo y autonomía (estimados, no medidos)

| Pieza | Corriente |
|---|---|
| Placa, sin radio | ~20–30 mA |
| Sensor | ~4 mA |
| 6 LEDs con `BRILLO` en 40, un color | ~30–60 mA |

Unos 60–90 mA en total. **Con 300 mAh, de 3 a 4 horas.** La placa carga a
200 mA: una pila de 300 mAh se carga en unas dos horas.

## En la prenda

- **El sensor, fijo y tapado** (ver «¿Muñeca o dedo?»).
- **La placa mide 18 × 45 mm**, como un Nano. Va mejor por fuera de la muñeca,
  con la pila plana debajo y algo que las separe de la piel.
- **El interruptor donde se alcance**, o, sin interruptor, el conector de la
  pila.
- **El USB-C accesible** para cargar.
- **Cables cortos y sujetos** cerca de cada soldadura: la muñeca se dobla todo
  el tiempo.

## Qué revisar con el equipo

1. **Qué dicen los pines del sensor** y en qué orden están.
2. **Qué pila consiguieron**: mAh, conector y polaridad.
3. **El resultado de la prueba de muñeca o dedo.**
4. **Cuánto es «subir»**: 15 por minuto es un punto de partida.

Fichas: [pinout y esquemático de la Pulsar H2](https://github.com/UNIT-Electronics-MX/unit_pulsar_esp32_h2/tree/main/hardware)
(UNIT Electronics) y la ficha del
[XD-58D](https://uelectronics.com/producto/xd-58d-sensor-de-pulso-cardiaco/).
