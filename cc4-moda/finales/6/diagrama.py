"""
Equipo 6 · pulsera que lee el pulso.

UNIT Pulsar ESP32-H2 + sensor de pulso XD-58D (analógico) + tira de 6 WS2812B,
con una LiPo en el conector de la placa, que la carga sola.

    python3 diagrama.py      → diagrama.svg y diagrama.png en esta carpeta

Sin protoboard: en una pulsera todo va soldado o con cables cortos.
"""

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))

from fritz import Diagrama, PulsarH2, SensorPulso, TiraWS2812, LiPo, Interruptor, Resistencia

R330 = ["#f07c1a", "#f07c1a", "#6b3e1f", "#c9a227"]   # 330 Ω: naranja, naranja, café, dorado

d = Diagrama(860, 620,
             "Equipo 6",
             "UNIT Pulsar ESP32-H2 · sensor de pulso XD-58D · tira de 6 WS2812B · "
             "LiPo en el conector de la placa (la carga por USB-C)")

# ── piezas ───────────────────────────────────────────────────────────────────

placa = PulsarH2(320, 260, marcar=("D4", "GND", "3V3", "A3", "GND_b"))
tira = TiraWS2812("tira", 380, 120, leds=6)
r = Resistencia((292, 140), (366, 140), R330, etiqueta="330 Ω")
sensor = SensorPulso(420, 520)
pila = LiPo(30, 470, mah=300, ancho=150, alto=95)
sw = Interruptor(250, 410)

d.agregar(placa, tira, r, sensor, pila, sw)

# ── cables ───────────────────────────────────────────────────────────────────

# pila → interruptor → conector de la placa
bp, bn = pila["+"], pila["-"]
d.cable("rojo", bp, (sw["C"][0], bp[1]), sw["C"])
s1 = sw["1"]
XS = 236                     # el rojo rodea el interruptor por la izquierda
d.cable("rojo", s1, (s1[0], 452), (XS, 452), (XS, 365), (placa["BAT+"][0], 365), placa["BAT+"])
d.cable("negro", bn, (placa["BAT-"][0], bn[1]), placa["BAT-"])

# tira: + directo de la pila (después del interruptor), GND de la placa
d.cable("rojo", (XS, 380), (200, 380), (200, 100), (tira["5V"][0], 100), tira["5V"])
g = placa["GND"]
d.cable("negro", g, (g[0], 195), (795, 195), (795, tira["GND_s"][1]), tira["GND_s"])

# datos: D4 (GPIO10) → 330 Ω → DIN
d4 = placa["D4"]
d.cable("verde", d4, (d4[0], 215), (r.a[0], 215), r.a)
d.cable("verde", r.b, tira["DIN"])

# sensor: + a 3V3, S a A3 (GPIO3), - a GND
mas, sen, menos = sensor["+"], sensor["S"], sensor["-"]
d.cable("rojo", mas, (mas[0], 400), (placa["3V3"][0], 400), placa["3V3"])
d.cable("morado", sen, (sen[0], 388), (placa["A3"][0], 388), placa["A3"])
d.cable("negro", menos, (menos[0], 410), (placa["GND_b"][0], 410), placa["GND_b"])

d.union(XS, 380)

# ── rótulos ──────────────────────────────────────────────────────────────────

GRIS, ROJO = "#444", "#c0392b"
d.nota(tira.x + tira.W / 2, 112, "tira de 6 WS2812B · datos en D4 (GPIO10)", 8.5, "#222", "middle", "bold")

d.nota(512, 280, "UNIT Pulsar ESP32-H2", 8.5, "#222", peso="bold")
d.nota(512, 293, "USB-C: subir código y cargar la pila", 8, GRIS)
d.nota(512, 306, "JST de la pila: abajo de la placa", 8, GRIS)
d.nota(512, 319, "revisar la polaridad antes de conectar", 8, ROJO, peso="bold")

d.nota(462, 505, "XD-58D · sensor de pulso", 8.5, "#222", peso="bold")
d.nota(462, 518, "S (señal) → A3 · GPIO3", 8, GRIS)
d.nota(462, 531, "+ → 3V3 · − → GND", 8, GRIS)
d.nota(462, 544, "seguir los letreros del sensor", 8, GRIS)

d.nota(XS - 8, 420, "interruptor · opcional", 8, GRIS, "end")
d.nota(XS - 8, 432, "sin él, cable directo", 7.5, GRIS, "end")
d.nota(pila.x + 75, 585, "LiPo 3.7 V con protección · 200 mAh o más", 8, GRIS, "middle")

# leyenda
lx, ly = 620, 400
d.nota(lx, ly, "Cables", 10, "#222", peso="bold")
filas = [("rojo", "+ (pila o 3.3 V)"), ("negro", "GND (tierra común)"),
         ("verde", "D4 → tira"), ("morado", "señal del pulso → A3")]
for i, (color, texto) in enumerate(filas):
    yy = ly + 18 + i * 16
    d.cable(color, (lx, yy - 3), (lx + 22, yy - 3))
    d.nota(lx + 30, yy, texto, 8.5, "#333")
d.nota(lx, ly + 96, "La tira toma + directo de la pila (3.7–4.2 V):", 8, "#333")
d.nota(lx, ly + 108, "a ese voltaje lee bien los datos de 3.3 V.", 8, "#333")
d.nota(lx, ly + 120, "Para cargar: USB-C (y el interruptor encendido).", 8, "#333")
d.nota(lx, ly + 138, "Dibujo genérico: placa, sensor, tira y pila.", 8, "#888")

if __name__ == "__main__":
    d.guardar(AQUI / "diagrama")
