"""
Equipo 3 · la cámara en cuatro paneles.

ESP32-S3 con cámara OV3660 + cuatro paneles WS2812 de 8×8 en un cuadrado de
16×16, cada uno girado un cuarto de vuelta respecto al anterior. Power bank
USB de 5 V.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Sin protoboard: los paneles se sueldan y la corriente no pasa por una.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import (Diagrama, ESP32S3CAM, Panel8x8, PowerBank, UsbBornera,
                   Capacitor, Resistencia, Rotulo)

d = Diagrama(1040, 740,
             "Equipo 3",
             "ESP32-S3 con cámara OV3660 · 4 paneles WS2812 de 8×8 (imagen de 16×16) · power bank USB de 5 V")

# ── piezas ───────────────────────────────────────────────────────────────────

PX, PY, L = 490, 150, 256

# los mismos renglones de la tabla PANELES del código: columna, fila, giro
ORDEN = [(0, 0, 90), (0, 1, 0), (1, 1, 270), (1, 0, 180)]
paneles = [Panel8x8(f"panel {k + 1}", PX + c * L, PY + f * L, g)
           for k, (c, f, g) in enumerate(ORDEN)]
p1, p2, p3, p4 = paneles

esp = ESP32S3CAM(70, 200)
bank = PowerBank(36, 560)
usb = UsbBornera(206, 579)

R330 = ["#f07c1a", "#f07c1a", "#6b3e1f", "#c9a227"]
XR = 540
r = Resistencia((XR, 95), (XR + 64, 95), R330, etiqueta="330 Ω")

XP, XN = 394, 408            # subidas de GND y de 5 V hacia los paneles
cap = Capacitor(474, 420, rot=90, pos=[(0, 0)], neg=[(0, 0)])
cap.destino = {"+": (XP, cap["+"][1]), "-": (XN, cap["-"][1])}

d.agregar(*paneles, *[Rotulo(p.rotulo(k + 1)) for k, p in enumerate(paneles)],
          esp, bank, usb, r, cap)

# ── cables ───────────────────────────────────────────────────────────────────

# power bank → placa
up, un = usb["+"], usb["-"]
d.cable("rojo", up, (up[0], 530), (40, 530), (40, 170), (esp["5V"][0], 170), esp["5V"])
d.cable("negro", un, (un[0], 515), (esp["GND"][0], 515), esp["GND"])

# power bank → paneles: entra por el panel 1 y por la salida del 4
x0 = p1["DIN"][0]
d.cable("negro", un, (XN, un[1]), (XN, 125), (x0 - 22, 125), (x0 - 22, p1["GND"][1]), p1["GND"])
d.cable("rojo", up, (up[0], 545), (XP, 545), (XP, 110), (x0 - 11, 110), (x0 - 11, p1["5V"][1]), p1["5V"])
d.cable("rojo", p1["5V"], (p4["5V_s"][0], p1["5V"][1]), p4["5V_s"])
d.cable("negro", p1["GND"], (p1["GND"][0], p1["GND"][1] + 18), (p4["GND_s"][0], p1["GND"][1] + 18), p4["GND_s"])

d.union(*cap.destino["+"])
d.union(*cap.destino["-"])

# datos: GPIO14 → resistencia → panel 1
d.cable("verde", esp["G14"], (esp["G14"][0], 95), (XR, 95))
d.cable("verde", (XR + 64, 95), (x0, 95), p1["DIN"])

# de panel a panel: OUT → IN
for a, b in ((p1, p2), (p2, p3), (p3, p4)):
    d.cable("verde", a["DOUT"], b["DIN"])
    d.cable("rojo", a["5V_s"], b["5V"])
    d.cable("negro", a["GND_s"], b["GND"])

# ── rótulos ──────────────────────────────────────────────────────────────────

GRIS = "#444"
d.nota(esp.x + 120, 345, "ESP32-S3 CAM N16R8", 8.5, "#222", "middle", "bold")
d.nota(esp.x + 120, 357, "datos por GPIO14", 8, GRIS, "middle")
d.nota(111, 660, "Power bank USB", 8.5, "#222", "middle", "bold")
d.nota(243, 662, "USB-A a bornera", 8.5, "#222", "middle", "bold")
d.nota(424, 478, "1000 µF", 8, GRIS)
d.nota(PX + L, 690, "Vistos de frente. Por detrás, izquierda y derecha se invierten.", 8.5, "#222", "middle", "bold")
d.nota(PX + L, 703, "De la salida del panel 4 al panel 1 van 5 V y GND, pero no datos.", 8.5, "#c0392b", "middle", "bold")
d.nota(PX + L, 716, "LED en verde: el primero de cada panel. En rojo: el último. Flecha: de la entrada a la salida.", 8, GRIS, "middle")

# leyenda
lx, ly = 115, 400
d.nota(lx + 20, ly, "Cables", 10, "#222", peso="bold")
for i, (color, texto) in enumerate([("rojo", "5 V"), ("negro", "GND (tierra común)"),
                                    ("verde", "datos · GPIO14 → DIN, DOUT → DIN")]):
    yy = ly + 18 + i * 16
    d.cable(color, (lx + 20, yy - 3), (lx + 42, yy - 3))
    d.nota(lx + 50, yy, texto, 8.5, "#333")
d.nota(lx + 20, ly + 74, "Para subir código: quitar el rojo del pin 5V.", 8, "#c0392b", peso="bold")
d.nota(lx + 20, ly + 88, "Dibujo genérico: placa, adaptador y power bank.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
