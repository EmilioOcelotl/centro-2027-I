"""
Equipo 2 · dos servos.

Arduino Nano + PCA9685 (I2C) + dos servos SG90, sin sensor: el movimiento
está programado. Una LiPo de 500 mAh con el TP4056 + boost (HW-357) a 5 V;
se puede sumar una segunda en paralelo (ver README).

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Protoboard: solo se usan los rieles de abajo, W (+) y X (−). El Nano va en las
filas D y H. El PCA9685 toma VCC y GND de los rieles, y los servos se
alimentan por su bornera (V+), también desde los rieles.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import (Diagrama, Protoboard, nano, servo, Capacitor, TP4056Boost,
                   LiPo, PCA9685, Enchufe)

d = Diagrama(860, 680,
             "Equipo 2",
             "Arduino Nano · PCA9685 por I2C · 2 servos SG90 · LiPo de 500 mAh "
             "con TP4056 + boost (HW-357) a 5 V")

# ── piezas ───────────────────────────────────────────────────────────────────

bb = Protoboard(300, 100)

# Nano acostado, USB a la izquierda: D12 en 5H y D13 en 5D
n = nano(0, 0)
ax, ay = n["D12"]
bx, by = bb["5H"]
n.x, n.y = bx - ax, by - ay

pca = PCA9685(505, 385)

cap = Capacitor(562.7, 370, rot=180,
                pos=[bb["24W"]],
                neg=[(543.9, 312), (543.9, 296), bb["25X"]],
                etiqueta="1000 µF")

boost = TP4056Boost(40, 350)
pila = LiPo(203, 408, mah=500, ancho=130, alto=60, conector="izquierda")

# servos debajo del PCA9685, con los cables hacia arriba
s0 = servo("servo 0", 0, 635, rot=270)
s1 = servo("servo 1", 0, 635, rot=270)
s0.x = 547 - (s0["SEÑAL"][0] + s0["GND"][0]) / 2          # cables bajo el canal 0
s1.x = 660 - (s1["SEÑAL"][0] + s1["GND"][0]) / 2

d.agregar(bb, n, pca, Enchufe(pca, 0), Enchufe(pca, 1), cap, boost, pila, s0, s1)

# ── cables ───────────────────────────────────────────────────────────────────

# batería → módulo
bp, bn = boost["BAT+"], boost["BAT-"]
d.cable("rojo", bp, (143, bp[1]), (143, pila["+"][1]), pila["+"])
d.cable("negro", bn, (150, bn[1]), (150, pila["-"][1]), pila["-"])

# módulo (5 V) → rieles de abajo
op, on = boost["OUT+"], boost["OUT-"]
d.cable("rojo", op, (28, op[1]), (28, 330), (338.9, 330), bb["5W"])
d.cable("negro", on, (16, on[1]), (16, 320), (323.9, 320), (323.9, 297), bb["4X"])

# Nano → rieles
d.cable("rojo", bb["16A"], (463.9, 294), bb["17W"])
d.cable("negro", bb["18A"], bb["19X"])

# PCA9685: VCC y GND de los rieles, SDA y SCL del Nano
d.cable("negro", bb["21X"], (503.9, 296), (503.9, pca["GND"][1]), pca["GND"])
d.cable("verde", bb["13A"], (432, 268), (432, pca["SCL"][1]), pca["SCL"])
d.cable("azul", bb["12A"], (424, 268), (424, pca["SDA"][1]), pca["SDA"])
d.cable("rojo", bb["11W"], (398.9, pca["VCC"][1]), pca["VCC"])

# bornera V+ / GND de los servos, desde los rieles
d.cable("rojo", bb["30W"], (588.9, 340), (pca["T+"][0], 340), pca["T+"])
d.cable("negro", bb["31X"], (655, 290), (655, 350), (pca["T-"][0], 350), pca["T-"])

# cintas de los servos: naranja (señal), rojo, café
for canal, sv, baja in ((0, s0, 512), (1, s1, 497)):
    x0, y0 = pca.salida_enchufe(canal)
    xs = (sv["SEÑAL"][0] + sv["GND"][0]) / 2
    if abs(xs - x0) < 4:                                 # justo debajo: baja derecho
        camino = [(x0, y0), (x0, sv["SEÑAL"][1] - 14)]
    else:
        camino = [(x0, y0), (x0, baja), (xs, baja), (xs, sv["SEÑAL"][1] - 14)]
    d.cinta(camino, [sv["SEÑAL"], sv["V"], sv["GND"]])

# ── rótulos ──────────────────────────────────────────────────────────────────

SANS_GRIS = "#444"
d.nota(s0.x + 46, 655, "servo 0 · canal 0", 8.5, "#222", "middle", "bold")
d.nota(s1.x + 46, 655, "servo 1 · canal 1", 8.5, "#222", "middle", "bold")
d.nota(boost.x + 45, 495, "TP4056 + boost (HW-357)", 8.5, "#222", "middle", "bold")
d.nota(boost.x + 45, 508, "medir 5.0 V en OUT", 8, "#c0392b", "middle", "bold")
d.nota(boost.x + 45, 520, "antes de conectar el Nano", 8, "#c0392b", "middle", "bold")
d.nota(268, 490, "LiPo de 500 mAh", 8.5, "#222", "middle", "bold")
d.nota(268, 503, "opcional: una segunda igual,", 8, SANS_GRIS, "middle")
d.nota(268, 515, "en paralelo (+ con +, − con −)", 8, SANS_GRIS, "middle")
d.nota(668, 362, "bornera V+ / GND: corriente", 7.5, SANS_GRIS)
d.nota(668, 372, "de los servos · VCC: solo el chip", 7.5, SANS_GRIS)

# leyenda
lx, ly = 660, 128
d.nota(lx, ly, "Cables", 10, "#222", peso="bold")
filas = [("rojo", "5 V"), ("negro", "GND (tierra común)"),
         ("azul", "SDA · A4 → SDA"), ("verde", "SCL · A5 → SCL")]
for i, (color, texto) in enumerate(filas):
    yy = ly + 18 + i * 16
    d.cable(color, (lx, yy - 3), (lx + 22, yy - 3))
    d.nota(lx + 30, yy, texto, 8.5, "#333")
yy = ly + 18 + len(filas) * 16
d.cinta([(lx, yy - 3), (lx + 22, yy - 3)], [(lx + 22, yy - 6.2), (lx + 22, yy - 3), (lx + 22, yy + 0.2)])
d.nota(lx + 30, yy, "cable del servo", 8.5, "#333")
yy += 24
d.nota(lx, yy, "Conector: café hacia el borde", 8.5, "#333")
d.nota(lx, yy + 13, "(GND), naranja hacia el número", 8, "#666")
d.nota(lx, yy + 32, "Capacitor: 1000 µF en los rieles", 8.5, "#333")
d.nota(lx, yy + 45, "(pata − al riel azul)", 8, "#666")
d.nota(lx, yy + 70, "Dibujo genérico: PCA9685,", 8, "#888")
d.nota(lx, yy + 83, "módulo TP4056 y batería.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
