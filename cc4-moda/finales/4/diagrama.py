"""
Equipo 4 · una pantalla.

Arduino Uno + pantalla ST7735 de 160×80 por SPI. Los pines salen del código
del equipo (CS 10, DC 9, RST 8, y el SPI del Uno: 11 y 13). La alimentación
no se sabe, así que va por el USB.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Sin protoboard: las resistencias van en la línea.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import Diagrama, uno, Resistencia, TFT096

d = Diagrama(860, 660,
             "Equipo 4",
             "Arduino Uno · pantalla ST7735 de 0.96\", 160×80, por SPI · alimentado por USB")

# ── piezas ───────────────────────────────────────────────────────────────────

u = uno(70, 400)          # USB a la izquierda, pines digitales arriba

tft = TFT096(500, 80)

# señal, pin del Uno, pin de la pantalla, color; de arriba abajo
K1 = ["#6b3e1f", "#111", "#d42a2a", "#c9a227"]
SENALES = [("D13", "SCL", "verde", 262), ("D11", "SDA", "azul", 290),
           ("D8", "RES", "blanco", 318), ("D9", "DC", "amarillo", 346),
           ("D10", "CS", "naranja", 374)]
XR = 390
res = [Resistencia((XR, y), (XR + 64, y), K1, etiqueta="1 kΩ") for *_, y in SENALES]

d.agregar(u, tft, *res)

# ── cables ───────────────────────────────────────────────────────────────────

# GND desde el pin junto al D13; 3V3 sale de abajo y rodea la placa
g, v = u["GND"], u["3V3"]
abajo = v[1] + 26
d.cable("negro", g, (g[0], 214), (tft["GND"][0], 214), tft["GND"])
d.cable("rojo", v, (v[0], abajo), (40, abajo), (40, 236), (tft["VCC"][0], 236), tft["VCC"])
d.cable("rojo", tft["VCC"], (tft["VCC"][0], 197), (tft["BLK"][0], 197), tft["BLK"])

# señales: Uno → resistencia
for pin, _, color, y in SENALES:
    d.cable(color, u[pin], (u[pin][0], y), (XR, y))
# resistencia → pantalla
for _, pin, color, y in SENALES:
    d.cable(color, (XR + 64, y), (tft[pin][0], y), tft[pin])

# ── rótulos ──────────────────────────────────────────────────────────────────

GRIS = "#444"
d.nota(tft.x + 66, 70, "ST7735 de 0.96\" · 160×80", 8.5, "#222", "middle", "bold")
d.nota(tft.x + 140, 118, "El orden de los pines cambia", 8, GRIS)
d.nota(tft.x + 140, 129, "de un módulo a otro:", 8, GRIS)
d.nota(tft.x + 140, 140, "seguir los letreros.", 8, GRIS)
d.nota(u["3V3"][0] + 60, 636, "Arduino Uno", 8.5, "#222", "middle", "bold")
d.nota(u["3V3"][0] + 60, 648, "alimentado por USB", 8, GRIS, "middle")

lx, ly = 490, 470
d.nota(lx, ly, "Cables", 10, "#222", peso="bold")
filas = [("rojo", "3V3 · a VCC y BLK"), ("negro", "GND"), ("verde", "D13 → SCL (reloj)"),
         ("azul", "D11 → SDA (datos)"), ("blanco", "D8 → RES"),
         ("amarillo", "D9 → DC"), ("naranja", "D10 → CS")]
for i, (color, texto) in enumerate(filas):
    xx, yy = lx + (i // 4) * 160, ly + 18 + (i % 4) * 16
    d.cable(color, (xx, yy - 3), (xx + 22, yy - 3))
    d.nota(xx + 30, yy, texto, 8.5, "#333")
d.nota(lx, ly + 96, "SCL y SDA aquí son de SPI, no de I2C.", 8, "#c0392b", peso="bold")
d.nota(lx, ly + 112, "Dibujo genérico: pantalla.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
