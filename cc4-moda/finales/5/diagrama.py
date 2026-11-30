"""
Equipo 5 · sensor de distancia, dos tiras de luz y un servo.

LilyPad Arduino USB + VL53L0X (I2C) + dos tramos de 3 WS2812B + un servo
SG90, alimentados por una LiPo de 1200 mAh con el módulo TP4056 + boost
(HW-357) a 5 V. La LilyPad no tiene pin de 5 V: entra por su micro USB con un
cable de dos hilos.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Sin protoboard: el 5 V y el GND van por arriba como dos rieles de cable.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import (Diagrama, lilypad_usb, servo, Capacitor, Resistencia, Diodo,
                   TP4056Boost, LiPo, VL53L0X, TiraWS2812, MicroUsbMacho, Interruptor)

R330 = ["#f07c1a", "#f07c1a", "#6b3e1f", "#c9a227"]   # 330 Ω: naranja, naranja, café, dorado

d = Diagrama(900, 660,
             "Equipo 5",
             "LilyPad Arduino USB · VL53L0X por I2C · 2 tiras de 3 WS2812B · servo SG90 · "
             "LiPo 1200 mAh con TP4056 + boost (HW-357) a 5 V")

# ── piezas ───────────────────────────────────────────────────────────────────

lily = lilypad_usb(300, 230)
usb = MicroUsbMacho(lily["USB"][0], lily["USB"][1] + 6)

sv = servo("servo", 560, 260, rot=270)                 # cables hacia arriba
cap = Capacitor(705, 210, pos=[], neg=[], etiqueta="1000 µF", rot=180)

tira1 = TiraWS2812("tira 1", 600, 300)
tira2 = TiraWS2812("tira 2", 600, 380)
y1, y2 = tira1["DIN"][1], tira2["DIN"][1]
r1 = Resistencia((528, y1), (592, y1), R330, etiqueta="330 Ω")
r2 = Resistencia((528, y2), (592, y2), R330, etiqueta="330 Ω")
dio = Diodo((860, 172), (860, 232))

sensor = VL53L0X(470, 500)
boost = TP4056Boost(100, 470)
pila = LiPo(263, 510.5, mah=1200, ancho=150, alto=95, conector="izquierda")
sw = Interruptor(50, 412)

# rieles
G, V = 110, 125            # GND por fuera, 5 V por dentro
XG, XV = 875, 860          # bajada a las tiras
cap.destino = {"+": [(cap["+"][0], V)], "-": [(cap["-"][0], G)]}

d.agregar(lily, usb, sv, cap, tira1, tira2, r1, r2, dio, sensor, boost, pila, sw)

# ── cables ───────────────────────────────────────────────────────────────────

# batería → módulo
bp, bn = boost["BAT+"], boost["BAT-"]
d.cable("rojo", bp, (203, bp[1]), (203, pila["+"][1]), pila["+"])
d.cable("negro", bn, (210, bn[1]), (210, pila["-"][1]), pila["-"])

# módulo → interruptor → riel de 5 V; módulo → riel de GND
op, on = boost["OUT+"], boost["OUT-"]
d.cable("rojo", op, (sw["C"][0], op[1]), sw["C"])
d.cable("rojo", sw["1"], (sw["1"][0], sw["1"][1] + 13), (40, sw["1"][1] + 13), (40, V), (XV, V), (XV, dio.a[1]))
d.cable("negro", on, (28, on[1]), (28, G), (XG, G), (XG, tira2["GND_s"][1]), tira2["GND_s"])

# LilyPad por su micro USB; su − también al riel, para que la tierra siga
# siendo común cuando el micro USB va a la computadora
d.cable("rojo", usb["+"], (usb["+"][0], V))
d.cable("negro", usb["-"], (usb["-"][0], G))
XL = 250
d.cable("negro", lily["-"], (lily["-"][0], 420), (XL, 420), (XL, G))

# servo: alimentación de los rieles, señal a D11
d.cable("rojo", sv["V"], (sv["V"][0], V))
d.cable("cafe", sv["GND"], (sv["GND"][0], G))
s = sv["SEÑAL"]
d.cable("naranja", s, (s[0], 136), (lily["D11"][0], 136), lily["D11"])

# tiras: 5 V por el diodo y GND, del lado de la salida
d.cable("rojo", dio.b, (XV, tira2["5V_s"][1]), tira2["5V_s"])
d.cable("rojo", (XV, tira1["5V_s"][1]), tira1["5V_s"])
d.cable("negro", (XG, tira1["GND_s"][1]), tira1["GND_s"])

# datos: D10 → tira 1, D9 → tira 2, cada uno con 330 Ω
d.cable("verde", lily["D10"], (515, lily["D10"][1]), (515, y1), r1.a)
d.cable("verde", r1.b, tira1["DIN"])
d.cable("amarillo", lily["D9"], (505, lily["D9"][1]), (505, y2), r2.a)
d.cable("amarillo", r2.b, tira2["DIN"])

# sensor: 3.3 V de la LilyPad, GND e I2C
vin, gnd, scl, sda = sensor["VIN"], sensor["GND"], sensor["SCL"], sensor["SDA"]
d.cable("morado", lily["D3"], (lily["D3"][0], 440), (scl[0], 440), scl)
d.cable("azul", lily["D2"], (lily["D2"][0], 455), (sda[0], 455), sda)
d.cable("rojo", lily["+"], (lily["+"][0], 470), (vin[0], 470), vin)
d.cable("negro", lily["-"], (lily["-"][0], 480), (gnd[0], 480), gnd)

# uniones
for x, y in ((usb["+"][0], V), (usb["-"][0], G), (XL, G), (sv["V"][0], V), (sv["GND"][0], G),
             (cap["+"][0], V), (cap["-"][0], G),
             (XV, tira1["5V_s"][1]), (XG, tira1["GND_s"][1])):
    d.union(x, y)

# ── rótulos ──────────────────────────────────────────────────────────────────

GRIS, ROJO = "#444", "#c0392b"
d.nota(cap.x - 16, 227, "opcional", 7.5, GRIS, "middle")
d.nota(sv.x + 46, 276, "servo · D11", 8.5, "#222", "middle", "bold")
d.nota(tira1.x + 99, 295, "tira 1 · D10", 8.5, "#222", "middle", "bold")
d.nota(tira2.x + 99, 375, "tira 2 · D9", 8.5, "#222", "middle", "bold")
d.nota(XV - 8, 194, "1N4007 · opcional", 7.5, GRIS, "end")
d.nota(XV - 8, 205, "banda abajo; sin él,", 7, GRIS, "end")
d.nota(XV - 8, 215, "cable directo", 7, GRIS, "end")
d.nota(usb.x - 18, 190, "cable micro USB", 8, GRIS, "end")
d.nota(usb.x - 18, 201, "de dos hilos", 8, GRIS, "end")

d.nota(150, 270, "LilyPad Arduino USB", 8.5, "#222", "middle", "bold")
d.nota(150, 283, "interruptor en ON", 8, GRIS, "middle")
d.nota(150, 296, "nada en su conector JST", 8, ROJO, "middle", "bold")
d.nota(150, 309, "+ da 3.3 V: no es entrada", 8, GRIS, "middle")

d.nota(sensor.x + 50, 572, "VL53L0X", 8.5, "#222", "middle", "bold")
d.nota(sensor.x + 50, 584, "GPIO1 y XSHUT sin conectar", 8, GRIS, "middle")
d.nota(pila.x + 75, 622, "LiPo con protección", 8, GRIS, "middle")
d.nota(boost.x + 45, 615, "TP4056 + boost (HW-357)", 8.5, "#222", "middle", "bold")
d.nota(boost.x + 45, 628, "medir 5.0 V en OUT", 8, ROJO, "middle", "bold")
d.nota(boost.x + 45, 640, "antes de conectar nada", 8, ROJO, "middle", "bold")
d.nota(sw.x + 23, 400, "interruptor", 8, GRIS, "middle")

# leyenda
lx, ly = 630, 470
d.nota(lx, ly, "Cables", 10, "#222", peso="bold")
filas = [("rojo", "5 V (3.3 V al sensor)"), ("negro", "GND (tierra común)"), ("cafe", "GND del servo"),
         ("naranja", "D11 → servo"), ("verde", "D10 → tira 1"), ("amarillo", "D9 → tira 2"),
         ("azul", "SDA · D2"), ("morado", "SCL · D3")]
for i, (color, texto) in enumerate(filas):
    xx, yy = lx + (i // 4) * 130, ly + 18 + (i % 4) * 16
    d.cable(color, (xx, yy - 3), (xx + 22, yy - 3))
    d.nota(xx + 30, yy, texto, 8.5, "#333")
d.nota(lx, ly + 96, "Las tiras toman 5 V y GND del lado de la salida:", 8, "#333")
d.nota(lx, ly + 108, "corren por toda la tira.", 8, "#333")
d.nota(lx, ly + 120, "Diodo y capacitor: opcionales (ver README).", 8, "#333")
d.nota(lx, ly + 138, "Dibujo genérico: sensor, tiras, módulo y batería.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
