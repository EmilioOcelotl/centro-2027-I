"""
Equipo 3 · la cámara en cuatro paneles.

ESP32-S3 con cámara OV3660 + cuatro paneles WS2812 de 8×8 en un cuadrado de
16×16. Power bank USB de 5 V. El orden y los giros salen de la foto del
prototipo (25 nov 2026, IMG_8327): los datos entran abajo a la izquierda y
suben; los paneles 2 y 3 tienen el mismo giro.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Sin protoboard: los paneles se sueldan y la corriente no pasa por una.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import (Diagrama, ESP32S3CAM, Panel8x8, PowerBank, UsbBornera,
                   Capacitor, Resistencia, Rotulo)

d = Diagrama(1040, 790,
             "Equipo 3",
             "ESP32-S3 con cámara OV3660 · 4 paneles WS2812 de 8×8 (imagen de 16×16) · power bank USB de 5 V")

# ── piezas ───────────────────────────────────────────────────────────────────

PX, PY, L = 490, 150, 256

# los mismos renglones de la tabla PANELES del código: columna, fila, giro
ORDEN = [(0, 1, 180), (0, 0, 270), (1, 0, 270), (1, 1, 90)]
paneles = [Panel8x8(f"panel {k + 1}", PX + c * L, PY + f * L, g)
           for k, (c, f, g) in enumerate(ORDEN)]
p1, p2, p3, p4 = paneles

esp = ESP32S3CAM(70, 200)
bank = PowerBank(36, 560)
usb = UsbBornera(206, 579)

R330 = ["#f07c1a", "#f07c1a", "#6b3e1f", "#c9a227"]
XR = 300
r = Resistencia((XR, 95), (XR + 64, 95), R330, etiqueta="330 Ω")

XP, XN = 394, 408            # bajadas de 5 V y de GND hacia los paneles
XD = 482                     # bajada de los datos
YN, YP, YD = 680, 690, 700   # GND, 5 V y datos pasan por debajo de los paneles
cap = Capacitor(474, 625, rot=90, pos=[(0, 0)], neg=[(0, 0)])
cap.destino = {"+": (XP, cap["+"][1]), "-": (XN, cap["-"][1])}

d.agregar(*paneles, *[Rotulo(p.rotulo(k + 1)) for k, p in enumerate(paneles)],
          esp, bank, usb, r, cap)

# ── cables ───────────────────────────────────────────────────────────────────

# power bank → placa
up, un = usb["+"], usb["-"]
d.cable("rojo", up, (up[0], 530), (40, 530), (40, 170), (esp["5V"][0], 170), esp["5V"])
d.cable("negro", un, (un[0], 515), (esp["GND"][0], 515), esp["GND"])

# power bank → paneles: entra por el panel 1, por abajo
d.cable("negro", un, (XN, un[1]), (XN, YN), (p1["GND"][0], YN), p1["GND"])
d.cable("rojo", up, (up[0], 545), (XP, 545), (XP, YP), (p1["5V"][0], YP), p1["5V"])

# la salida del panel 4 queda junto a la entrada del 1: 5 V y GND, sin datos
g4, v4 = p4["GND_s"], p4["5V_s"]
d.cable("negro", g4, (765, g4[1]), (765, 600), (p1["GND"][0], 600), p1["GND"])
d.cable("rojo", v4, (755, v4[1]), (755, 612), (p1["5V"][0], 612), p1["5V"])

d.union(*cap.destino["+"])
d.union(*cap.destino["-"])

# datos: GPIO14 → resistencia → panel 1
d.cable("verde", esp["G14"], (esp["G14"][0], 95), (XR, 95))
d.cable("verde", (XR + 64, 95), (XD, 95), (XD, YD), (p1["DIN"][0], YD), p1["DIN"])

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
d.nota(424, 600, "1000 µF", 8, GRIS)
d.nota(PX + L, 728, "Vistos de frente. Por detrás, izquierda y derecha se invierten.", 8.5, "#222", "middle", "bold")
d.nota(PX + L, 742, "Giros (tabla PANELES): panel 1 → 180°, 2 → 270°, 3 → 270°, 4 → 90°.", 8.5, "#1f6feb", "middle", "bold")
d.nota(PX + L, 756, "De la salida del panel 4 al panel 1 van 5 V y GND, pero no datos.", 8.5, "#c0392b", "middle", "bold")
d.nota(PX + L, 770, "LED en verde: el primero de cada panel. En rojo: el último. Flecha: de la entrada a la salida.", 8, GRIS, "middle")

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
