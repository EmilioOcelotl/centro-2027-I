"""
Equipo 1 · ojo que sigue la cara.

Arduino Nano + sensor SEN0626 (I2C) + dos servos SG90 (X y Y),
alimentados por una LiPo de 1500 mAh con el módulo TP4056 + boost a 5 V.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Protoboard: rieles de abajo W (+) y X (−); rieles de arriba Z (+) y Y (−),
unidos con dos puentes por la izquierda. El Nano va en las filas D y H.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import (Diagrama, Protoboard, nano, servo, Capacitor, Resistencia,
                   TP4056Boost, LiPo, SEN0626)

R47K = ["#f2c200", "#7b3fbf", "#d22", "#c9a227"]      # 4.7 kΩ: amarillo, violeta, rojo, dorado
SANS = "'DejaVu Sans', Arial, sans-serif"

d = Diagrama(860, 700,
             "Equipo 1 · ojo que sigue la cara",
             "Arduino Nano · SEN0626 por I2C · 2 servos SG90 · LiPo 1500 mAh con TP4056 + boost (HW-357) a 5 V")

# ── piezas ───────────────────────────────────────────────────────────────────

bb = Protoboard(300, 250)

# Nano acostado, USB a la izquierda: D12 en 5H y D13 en 5D
n = nano(0, 0)
ax, ay = n["D12"]
bx, by = bb["5H"]
n.x, n.y = bx - ax, by - ay

sy = servo("servo Y", 439.8, 120, rot=90)     # izquierda: arriba/abajo → D10
sx = servo("servo X", 545.0, 120, rot=90)     # derecha: izquierda/derecha → D9

cap = Capacitor(552, 190,
                pos=[(572.8, 250), (568.9, 260)],
                neg=[(562.8, 252), (563.9, 263), (558.9, 270)],
                etiqueta="1000 µF")

r_sda = Resistencia(bb["6B"], bb["12B"], R47K, centro=0.45)
r_scl = Resistencia(bb["6C"], bb["13C"], R47K, centro=0.62)

boost = TP4056Boost(40, 500)                      # HW-357: OUT a la izquierda, BAT a la derecha
pila = LiPo(203, 540.5, mah=1500, ancho=150, alto=95, conector="izquierda")
sensor = SEN0626(440, 530)

d.agregar(bb, n, r_sda, r_scl, sy, sx, cap, boost, pila, sensor)

# ── cables ───────────────────────────────────────────────────────────────────

# batería → módulo
bp, bn = boost["BAT+"], boost["BAT-"]
d.cable("rojo", bp, (143, bp[1]), (143, pila["+"][1]), pila["+"])
d.cable("negro", bn, (150, bn[1]), (150, pila["-"][1]), pila["-"])

# módulo (5 V) → rieles de abajo
op, on = boost["OUT+"], boost["OUT-"]
d.cable("rojo", op, (28, op[1]), (28, 480), (338.9, 480), bb["5W"])
d.cable("negro", on, (16, on[1]), (16, 470), (323.9, 470), (323.9, 447), bb["4X"])

# puentes: rieles de abajo ↔ rieles de arriba, por fuera a la izquierda
d.cable("rojo", bb["3Z"], (282, 260), (282, 450), bb["3W"])
d.cable("negro", bb["3Y"], (291, 270), (291, 440), bb["3X"])

# Nano → rieles: 5V al +, GND al −
d.cable("rojo", bb["16A"], (463.9, 444), bb["17W"])
d.cable("negro", bb["18A"], bb["19X"])

# servo Y (izquierda) → D10
x, y = sy["SEÑAL"]
d.cable("naranja", (x, y), (375.2, 280), bb["7J"])
d.cable("rojo", sy["V"], (sy["V"][0], 250), bb["7Z"])
d.cable("cafe", sy["GND"], (343.9, 248), (343.9, 263), bb["5Y"])

# servo X (derecha) → D9, pasa por encima del riel
x, y = sx["SEÑAL"]
d.cable("naranja", (x, y), (x, 287), (385.2, 287), bb["8J"])
d.cable("rojo", sx["V"], (sx["V"][0], 250), bb["18Z"])
d.cable("cafe", sx["GND"], (453.9, 248), (453.9, 263), bb["16Y"])

# sensor: datos (I2C) y alimentación desde el Nano
dt, cr, gnd, vcc = sensor["D/T"], sensor["C/R"], sensor["GND"], sensor["VCC"]
d.cable("azul", bb["12A"], (424, 418), (424, 490), (dt[0], 490), dt)          # SDA ← A4
d.cable("verde", bb["13A"], (432, 418), (432, 480), (cr[0], 480), cr)          # SCL ← A5
d.cable("negro", bb["18B"], (510.2, 400), (510.2, 505), (gnd[0], 505), gnd)    # GND ← GND
d.cable("rojo", bb["16C"], (520.2, 390), (520.2, 495), (vcc[0], 495), vcc)     # VCC ← 5V

# ── rótulos ──────────────────────────────────────────────────────────────────

d.nota(sy.x - 46, 108, "servo Y · D10", 8.5, "#222", "middle", "bold")
d.nota(sx.x - 46, 108, "servo X · D9", 8.5, "#222", "middle", "bold")
d.nota(pila.x + 75, 652, "batería que ya tienen", 8, "#444", "middle")
d.nota(boost.x + 45, 645, "TP4056 + boost (HW-357)", 8.5, "#222", "middle", "bold")
d.nota(boost.x + 45, 658, "medir 5.0 V en OUT", 8, "#c0392b", "middle", "bold")
d.nota(boost.x + 45, 670, "antes de conectar el Nano", 8, "#c0392b", "middle", "bold")
d.nota(sensor.x + 82, 672, "selector en I2C · INT sin conectar", 8, "#444", "middle")

# leyenda
lx, ly = 660, 270
d.nota(lx, ly, "Cables", 10, "#222", peso="bold")
filas = [("rojo", "5 V"), ("negro", "GND (tierra común)"), ("cafe", "GND del servo"),
         ("naranja", "señal de servo"),
         ("azul", "SDA · A4 → D/T"), ("verde", "SCL · A5 → C/R")]

for i, (color, texto) in enumerate(filas):
    yy = ly + 18 + i * 16
    d.cable(color, (lx, yy - 3), (lx + 22, yy - 3))
    d.nota(lx + 30, yy, texto, 8.5, "#333")
yy = ly + 18 + len(filas) * 16 + 8
d.nota(lx, yy, "R: 4.7 kΩ de 3V3 a A4 y a A5", 8.5, "#333")
d.nota(lx, yy + 15, "(I2C a 3.3 V, sin convertidor)", 8, "#666")
d.nota(lx, yy + 34, "Capacitor: 1000 µF entre + y −", 8.5, "#333")
d.nota(lx, yy + 49, "de los servos (pata − al riel azul)", 8, "#666")
d.nota(lx, yy + 75, "Dibujo genérico: SEN0626,", 8, "#888")
d.nota(lx, yy + 88, "módulo TP4056 y batería.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
