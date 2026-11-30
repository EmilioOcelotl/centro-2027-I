"""
fritz.py — diagramas de conexión en modo prototipo, con el aspecto de Tinkercad.

Toma los dibujos de protoboard de la biblioteca de Fritzing (Nano, servo,
protoboard, capacitor...), los acomoda, dibuja las piezas que no están en la
biblioteca (módulos genéricos) y traza los cables de pin a pin.

Unidad de trabajo: 1 = 0.01 pulgadas (el paso de la protoboard es 10).
Las posiciones de los pines se piden a Inkscape (--query-all) una sola vez
por archivo y se convierten a las coordenadas del viewBox de cada pieza.

Uso: cada proyecto tiene su diagrama.py, que importa este módulo, arma un
Diagrama y llama a guardar("diagrama").
"""

import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

PARTES = Path("/usr/share/fritzing/parts/svg/core/breadboard")
FUENTE = "OCRA, 'OCR A', 'OCR A Std', monospace"

# ── utilidades de svg ────────────────────────────────────────────────────────

_UNIDADES = {"in": 96.0, "mm": 96 / 25.4, "cm": 96 / 2.54, "pt": 96 / 72, "px": 1.0, "": 1.0}


def _medida(valor):
    m = re.match(r"\s*([0-9.]+)\s*([a-z]*)", valor)
    return float(m.group(1)), m.group(2)


@lru_cache(maxsize=None)
def _leer(archivo):
    texto = Path(archivo).read_text(encoding="utf-8")
    raiz = re.search(r"<svg\b[^>]*>", texto, re.S).group(0)
    attr = lambda a: (re.search(r'\b' + a + r'="([^"]*)"', raiz) or [None, None])[1]
    vb = [float(v) for v in re.split(r"[ ,]+", attr("viewBox").strip())]
    ancho, unidad = _medida(attr("width"))
    return texto, raiz, vb, ancho, unidad


@lru_cache(maxsize=None)
def _consultar(archivo):
    """Posición de cada elemento con id, en coordenadas del viewBox."""
    _, _, vb, ancho, unidad = _leer(archivo)
    px = ancho * _UNIDADES[unidad]
    k = vb[2] / px
    salida = subprocess.run(["inkscape", "--query-all", str(archivo)],
                            capture_output=True, text=True).stdout
    cajas = {}
    for linea in salida.splitlines():
        partes = linea.split(",")
        if len(partes) == 5:
            x, y, w, h = (float(v) * k for v in partes[1:])
            cajas[partes[0]] = (x + vb[0], y + vb[1], w, h)
    return cajas


_contador = [0]


def _incrustar(archivo, reemplazos=()):
    """El svg de la pieza como <svg> anidado, con ids prefijados.
    reemplazos: pares (viejo, nuevo) de texto, para cambiar colores."""
    texto, raiz, vb, _, _ = _leer(archivo)
    for viejo, nuevo in reemplazos:
        texto = texto.replace(viejo, nuevo)
    _contador[0] += 1
    p = f"p{_contador[0]}_"
    cuerpo = texto[texto.index(raiz) + len(raiz):texto.rindex("</svg>")]
    cuerpo = re.sub(r"<metadata\b.*?</metadata>", "", cuerpo, flags=re.S)
    cuerpo = re.sub(r"<sodipodi:namedview\b.*?(/>|</sodipodi:namedview>)", "", cuerpo, flags=re.S)
    cuerpo = re.sub(r'\bid="([^"]*)"', lambda m: f'id="{p}{m.group(1)}"', cuerpo)
    cuerpo = re.sub(r"url\(\s*#([^)\s]*)\s*\)", lambda m: f"url(#{p}{m.group(1)})", cuerpo)
    cuerpo = re.sub(r'href="#([^"]*)"', lambda m: f'href="#{p}{m.group(1)}"', cuerpo)
    espacios = " ".join(re.findall(r'xmlns:[a-zA-Z0-9]+="[^"]*"', raiz))
    vbs = " ".join(f"{v:g}" for v in vb)
    return (f'<svg {espacios} x="{vb[0]:g}" y="{vb[1]:g}" width="{vb[2]:g}" height="{vb[3]:g}" '
            f'viewBox="{vbs}" overflow="visible">{cuerpo}</svg>')


# ── piezas ───────────────────────────────────────────────────────────────────

class Pieza:
    """Una pieza colocada: origen (x, y), rotación en grados y escala."""

    def __init__(self, nombre, x, y, rot=0, escala=1.0):
        self.nombre, self.x, self.y, self.rot, self.escala = nombre, x, y, rot, escala
        self.pines = {}          # nombre → (x, y) local

    def a_global(self, lx, ly):
        a = math.radians(self.rot)
        sx, sy = lx * self.escala, ly * self.escala
        return (self.x + sx * math.cos(a) - sy * math.sin(a),
                self.y + sx * math.sin(a) + sy * math.cos(a))

    def __getitem__(self, pin):
        return self.a_global(*self.pines[pin])

    def transform(self):
        return f"translate({self.x:.2f} {self.y:.2f}) rotate({self.rot}) scale({self.escala:.5f})"

    def svg(self):
        raise NotImplementedError


class Fritzing(Pieza):
    """Pieza de la biblioteca de Fritzing.

    pulgadas_por_unidad: cuánto mide una unidad del viewBox de ese archivo
    (1/72 para los de Illustrator, 1/90 para los de Inkscape viejo, o lo que
    diga width/viewBox cuando width viene en pulgadas).
    pines: nombre → id del elemento en el svg (ej. "D9": "connector27pin").
    """

    def __init__(self, nombre, archivo, x, y, rot=0, pulgadas_por_unidad=None, pines=None, punto="centro",
                 reemplazos=()):
        self.archivo = PARTES / archivo
        self.reemplazos = reemplazos
        _, _, vb, ancho, unidad = _leer(self.archivo)
        if pulgadas_por_unidad is None:
            pulgadas_por_unidad = ancho / vb[2] if unidad == "in" else 1 / 72
        super().__init__(nombre, x, y, rot, 100 * pulgadas_por_unidad)
        cajas = _consultar(self.archivo)
        self.vb = vb
        for pin, svg_id in (pines or {}).items():
            cx, cy, w, h = cajas[svg_id]
            if punto == "derecha":
                self.pines[pin] = (cx + w, cy + h / 2)
            else:
                self.pines[pin] = (cx + w / 2, cy + h / 2)

    def svg(self):
        return f'<g transform="{self.transform()}">{_incrustar(self.archivo, self.reemplazos)}</g>'


class Protoboard(Fritzing):
    """Media protoboard de Fritzing. Pines: '12A', '3W' (rieles W X abajo, Y Z arriba)."""

    def __init__(self, x, y):
        super().__init__("protoboard", "Half_breadboard56a.svg", x, y, pulgadas_por_unidad=1 / 90)
        for svg_id, caja in _consultar(self.archivo).items():
            m = re.fullmatch(r"pin(\d+)([A-JWXYZ])", svg_id)
            if m:
                cx, cy, w, h = caja
                self.pines[m.group(1) + m.group(2)] = (cx + w / 2, cy + h / 2)

    def svg(self):
        base = super().svg()
        # marcas de color en los rieles: W y Z son +, X y Y son −
        marcas = []
        for fila, color in (("Z", "#d22"), ("Y", "#2a5bd7"), ("X", "#2a5bd7"), ("W", "#d22")):
            x0, y0 = self["3" + fila]
            x1, _ = self["29" + fila]
            dy = -6 if fila in "ZX" else 6
            marcas.append(f'<line x1="{x0 - 8:.1f}" y1="{y0 + dy:.1f}" x2="{x1 + 8:.1f}" y2="{y0 + dy:.1f}" '
                          f'stroke="{color}" stroke-width="0.9"/>')
            signo = "+" if fila in "WZ" else "−"
            marcas.append(_texto(x0 - 16, y0 + 3, signo, 9, color, "middle", peso="bold"))
        return base + "".join(marcas)


def nano(x, y, rot=90):
    """Arduino Nano 3 de Fritzing. Con rot=90 queda acostado, USB a la izquierda."""
    nombres = {
        "TX": 16, "RX": 17, "GND1": 19, "D2": 20, "D3": 21, "D4": 22, "D5": 23, "D6": 24,
        "D7": 25, "D8": 26, "D9": 27, "D10": 28, "D11": 29, "D12": 30, "VIN": 31, "GND": 32,
        "5V": 34, "A7": 35, "A6": 36, "A5": 37, "A4": 38, "A3": 39, "A2": 40, "A1": 41,
        "A0": 42, "AREF": 43, "3V3": 44, "D13": 45,
    }
    return Fritzing("nano", "Arduino Nano3_breadboard.svg", x, y, rot, 1 / 72,
                    {k: f"connector{v}pin" for k, v in nombres.items()})


def uno(x, y, rot=0):
    """Arduino Uno R3 de Fritzing. Con rot=0: USB a la izquierda, pines
    digitales arriba, alimentación y analógicos abajo. GND es el de arriba,
    junto al D13; GND1 y GND2, los de abajo."""
    nombres = {
        "D0": 61, "D1": 62, "D2": 63, "D3": 64, "D4": 65, "D5": 66, "D6": 67, "D7": 68,
        "D8": 51, "D9": 52, "D10": 53, "D11": 54, "D12": 55, "D13": 56, "GND": 57, "AREF": 58,
        "IOREF": 84, "RESET": 85, "3V3": 86, "5V": 87, "GND1": 88, "GND2": 89, "VIN": 90,
        "A0": 0, "A1": 1, "A2": 2, "A3": 3, "A4": 4, "A5": 5,
    }
    return Fritzing("uno", "arduino_Uno_Rev3_breadboard.svg", x, y, rot,
                    pines={k: f"connector{v}pin" for k, v in nombres.items()})


def lilypad_usb(x, y, rot=0):
    """LilyPad Arduino USB (ATmega32U4, 50 mm) de Fritzing. Con rot=0: micro
    USB arriba, A2–A5 a la izquierda, 2, 3, 9, 10 y 11 a la derecha, − y +
    abajo. + es la salida de 3.3 V del regulador, no una entrada."""
    nombres = {"+": 0, "-": 1, "A2": 2, "A3": 3, "A4": 4, "A5": 5,
               "D2": 24, "D3": 25, "D9": 26, "D10": 27, "D11": 28}
    p = Fritzing("lilypad-usb", "LilyPad_Arduino_USB_breadboard.svg", x, y, rot, 1 / 72,
                 {k: f"connector{v}pin" for k, v in nombres.items()})
    p.pines["USB"] = (72, 3)
    return p


SG90_AZUL = (
    ('fill="#333333"', 'fill="#2a6fd6"'),            # frente
    ('<polygon id="polygon15" ', '<polygon id="polygon15" fill="#174a9e" '),   # costado izquierdo
    ('<polygon id="polygon25" ', '<polygon id="polygon25" fill="#174a9e" '),
    ('fill="#666666"', 'fill="#1d58b8"'),            # costado derecho
    ('fill="#999999"', 'fill="#6ea2ef"'),            # tapa y orejas
    ('fill="#FFCC33"', 'fill="#ffffff"'),            # letrero
    ('stroke="#000000"', 'stroke="#6b3e1f"'),        # cable café (GND)
    ('stroke="#FFFF00"', 'stroke="#f08a1c"'),        # cable naranja (señal)
)


def servo(nombre, x, y, rot=0, colores=SG90_AZUL):
    """Servo de Fritzing, en azul como el SG90. Pines al final de los cables: GND, V, SEÑAL."""
    return Fritzing(nombre, "servo.svg", x, y, rot,
                    pines={"GND": "connector0leg", "V": "connector1leg", "SEÑAL": "connector2leg"},
                    punto="derecha", reemplazos=colores)


class Capacitor(Fritzing):
    """Electrolítico de Fritzing; las patas se dibujan hasta los agujeros."""

    def __init__(self, x, y, pos, neg, etiqueta="", rot=0):
        super().__init__("capacitor", "electrolytic_capacitor_220uF_35v_leg.svg", x, y, rot,
                         pines={"+": "connector1pin", "-": "connector0pin"})
        self.destino = {"+": pos, "-": neg}
        self.etiqueta = etiqueta

    @staticmethod
    def _camino(destino):
        # el destino puede ser un punto o una lista de puntos (pata doblada)
        return destino if isinstance(destino, list) else [destino]

    def svg(self):
        patas = "".join(_pata(self[p], *self._camino(self.destino[p])) for p in ("+", "-"))
        x, y = self.a_global(self.vb[2] / 2, 0)
        y += -4 if self.rot % 360 == 0 else 9
        return patas + super().svg() + _texto(x, y, self.etiqueta, 7, "#333", "middle")


# ── piezas dibujadas (no están en la biblioteca) ─────────────────────────────

def _texto(x, y, t, tam, color="#fff", ancla="start", rot=0, peso="normal", familia=FUENTE):
    giro = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{familia}" font-size="{tam}" '
            f'fill="{color}" text-anchor="{ancla}" font-weight="{peso}"{giro}>{t}</text>')


def _agujero(x, y, r=3.2):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c9b37a" stroke="#8c7a45" stroke-width="0.6"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.45}" fill="#333"/>')


def _pata(*puntos):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in puntos)
    return (f'<polyline points="{d}" fill="none" stroke="#8a8a8a" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


class Dibujada(Pieza):
    def __init__(self, nombre, x, y, rot=0):
        super().__init__(nombre, x, y, rot, 1.0)

    def contenido(self):
        raise NotImplementedError

    def svg(self):
        return f'<g transform="{self.transform()}">{self.contenido()}</g>'


class TP4056Boost(Dibujada):
    """Módulo TP4056 2A con boost 4.5–27 V (HW-357 V3.0), verde.
    Como en el pinout del proveedor: OUT+, OUT−, IN+ e IN− a la izquierda;
    BAT+ y BAT− a la derecha; micro USB a la izquierda. IN es otra entrada
    de carga (4.5–8 V) y normalmente no se usa."""
    W, H = 90, 128

    def __init__(self, x, y, rot=0):
        super().__init__("tp4056", x, y, rot)
        self.pines = {"OUT+": (8, 9), "OUT-": (8, 36), "IN+": (8, 60), "IN-": (8, 119),
                      "BAT+": (81, 70), "BAT-": (81, 106)}

    def contenido(self):
        W, H = self.W, self.H
        verde, borde, pista = "#1e8a3d", "#13662b", "#2ea552"
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="3" fill="{verde}" stroke="{borde}" stroke-width="1.2"/>',
             # pistas
             f'<path d="M16 9 H22 M16 36 H24 M16 60 H30 M73 70 H68 M73 106 H72 M30 78 H88 M2 78 H12" '
             f'stroke="{pista}" stroke-width="2.2" fill="none"/>',
             # bobina 4R7
             '<rect x="47" y="3" width="36" height="25" rx="3" fill="#6b6b6b" stroke="#4a4a4a" stroke-width="0.8"/>',
             '<rect x="50" y="6" width="30" height="19" rx="3" fill="#7d7d7d"/>',
             _texto(65, 19, "4R7", 7, "#3a3a3a", "middle"),
             # diodo
             '<rect x="33" y="4" width="10" height="28" rx="1" fill="#1b1b1b"/>',
             '<rect x="33" y="4" width="10" height="3" fill="#aaa"/>',
             # potenciómetro de ajuste (step-up)
             '<rect x="24" y="41" width="15" height="15" rx="1.5" fill="#e9dfc6" stroke="#b8ab8a" stroke-width="0.6"/>',
             '<circle cx="31.5" cy="48.5" r="3.4" fill="#c89b3c"/>',
             '<line x1="29.3" y1="48.5" x2="33.7" y2="48.5" stroke="#6b5420" stroke-width="0.9"/>',
             # chip del boost y capacitores
             '<rect x="61" y="39" width="12" height="7" fill="#1b1b1b"/>',
             '<rect x="46" y="40" width="8" height="8" rx="1" fill="#b98a55"/>',
             '<rect x="78" y="38" width="8" height="9" rx="1" fill="#b98a55"/>',
             '<rect x="40" y="86" width="7" height="10" rx="1" fill="#b98a55"/>',
             '<rect x="62" y="88" width="7" height="11" rx="1" fill="#b98a55"/>',
             '<rect x="37" y="106" width="8" height="10" rx="1" fill="#b98a55"/>',
             # leds: cargando y carga completa
             '<rect x="58" y="62" width="4" height="7" fill="#f3d9d9" stroke="#c33" stroke-width="0.7"/>',
             '<rect x="66" y="62" width="4" height="7" fill="#d9f3dc" stroke="#3a3" stroke-width="0.7"/>',
             # TP4056 (SOP-8)
             '<rect x="49" y="110" width="22" height="11" fill="#1b1b1b"/>']
        for k in range(4):
            s.append(f'<rect x="{51.5 + k * 5}" y="107" width="2" height="3" fill="#bbb"/>')
            s.append(f'<rect x="{51.5 + k * 5}" y="121" width="2" height="3" fill="#bbb"/>')
        # micro USB, abre hacia la izquierda
        s += ['<rect x="9" y="84" width="22" height="20" rx="1.5" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
              '<rect x="9" y="89" width="4" height="10" fill="#555"/>']
        for pin, (px, py) in self.pines.items():
            s.append(_agujero(px, py, 4))
        s += [_texto(14, 12, "OUT+", 5.5), _texto(14, 39, "OUT−", 5.5),
              _texto(14, 63, "IN+", 5.5), _texto(14, 122, "IN−", 5.5),
              _texto(81, 61, "BAT+", 5.5, ancla="middle"), _texto(81, 97, "BAT−", 5.5, ancla="middle"),
              _texto(33, 70, "HW-357", 5.5), _texto(33, 77, "V3.0", 5)]
        return "".join(s)


class LiPo(Dibujada):
    """Batería LiPo de una celda. Cables en el lado derecho."""
    def __init__(self, x, y, mah=1500, ancho=170, alto=110, rot=0, conector="derecha"):
        super().__init__("lipo", x, y, rot)
        self.mah, self.W, self.H, self.lado = mah, ancho, alto, conector
        m = alto / 2
        bx = self.W + 38 if conector == "derecha" else -38
        self.pines = {"+": (bx, m - 12), "-": (bx, m + 12)}

    def svg(self):
        if self.lado == "derecha":
            return super().svg()
        # el dibujo en espejo, con el texto al derecho
        return (f'<g transform="{self.transform()}"><g transform="translate({self.W} 0) scale(-1 1)">'
                f'{self.contenido(textos=False)}</g>{self._textos()}</g>')

    def _textos(self):
        W, H = self.W, self.H
        return (_texto(W / 2 + 6, H / 2 - 2, "LiPo 3.7 V", 12, "#222", "middle") +
                _texto(W / 2 + 6, H / 2 + 14, f"{self.mah} mAh", 10, "#222", "middle"))

    def contenido(self, textos=True):
        W, H = self.W, self.H
        return "".join([
            '<defs><linearGradient id="lipo-g" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#e4e7eb"/><stop offset="1" stop-color="#b9bec5"/></linearGradient></defs>',
            f'<rect x="0" y="0" width="{W}" height="{H}" rx="7" fill="url(#lipo-g)" stroke="#8d939a" stroke-width="1.2"/>',
            f'<rect x="{W - 4}" y="{H / 2 - 24}" width="14" height="48" fill="#2b8a3e" stroke="#1d5e2a" stroke-width="0.8"/>',
            f'<rect x="14" y="{H / 2 - 24}" width="{W - 40}" height="48" rx="3" fill="#f3d23a"/>',
            _texto(W / 2 - 6, H / 2 - 2, "LiPo 3.7 V", 12, "#222", "middle") if textos else "",
            _texto(W / 2 - 6, H / 2 + 14, f"{self.mah} mAh", 10, "#222", "middle") if textos else "",
            # cables cortos al conector JST
            f'<path d="M{W + 10} {H / 2 - 8} H{W + 24}" stroke="#d22" stroke-width="3" fill="none"/>',
            f'<path d="M{W + 10} {H / 2 + 8} H{W + 24}" stroke="#222" stroke-width="3" fill="none"/>',
            f'<rect x="{W + 24}" y="{H / 2 - 20}" width="14" height="40" rx="2" fill="#f4f1e8" stroke="#aaa" stroke-width="0.8"/>',
        ])


class SEN0626(Dibujada):
    """Sensor de gestos y rostros SEN0626 (DFRobot). Dibujo genérico, 42 × 32 mm."""
    W, H = 165, 126

    def __init__(self, x, y, rot=0):
        super().__init__("sen0626", x, y, rot)
        xs = [44, 64, 84, 104, 124]
        self.pines = dict(zip(["D/T", "C/R", "GND", "VCC", "INT"], [(x0, 14) for x0 in xs]))

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="6" fill="#26303b" stroke="#141a20" stroke-width="1.2"/>',
             f'<circle cx="10" cy="{H - 10}" r="5" fill="#fff"/>', f'<circle cx="{W - 10}" cy="{H - 10}" r="5" fill="#fff"/>',
             # cámara
             f'<rect x="{W / 2 - 22}" y="44" width="44" height="44" rx="4" fill="#111"/>',
             f'<circle cx="{W / 2}" cy="66" r="16" fill="#1d1d1d" stroke="#444" stroke-width="2"/>',
             f'<circle cx="{W / 2}" cy="66" r="9" fill="#0b1a3a"/>',
             f'<circle cx="{W / 2 - 3}" cy="63" r="2.5" fill="#6d8fd6" opacity="0.8"/>',
             # interruptor I2C/UART, del lado I2C
             f'<rect x="12" y="44" width="26" height="12" rx="2" fill="#ddd" stroke="#888" stroke-width="0.6"/>',
             f'<rect x="13.5" y="45.5" width="11" height="9" rx="1" fill="#555"/>',
             _texto(25, 66, "I2C|UART", 5.5, ancla="middle"),
             # conector PH2.0
             f'<rect x="{W - 34}" y="46" width="22" height="34" rx="2" fill="#f4f1e8" stroke="#aaa" stroke-width="0.8"/>',
             _texto(W / 2, H - 10, "SEN0626", 9, ancla="middle")]
        for nombre, (px, py) in self.pines.items():
            s.append(_agujero(px, py, 4))
            s.append(_texto(px, py + 15, nombre, 6, ancla="middle"))
        return "".join(s)


class PCA9685(Dibujada):
    """Módulo PCA9685, 16 canales PWM por I2C (0x40). Dibujo genérico con la
    disposición del de Adafruit y sus clones:
    - tiras de 6 pines a la izquierda y a la derecha: GND, OE, SCL, SDA, VCC, V+
      (VCC alimenta el chip; V+ alimenta los servos);
    - bornera arriba: V+ y GND de los servos;
    - 16 salidas abajo, en grupos de 4; filas PWM, V+ y GND (GND hacia el borde).
    Pines: "SDA", "VCC"... (izquierda), "SDA_d"... (derecha), "T+", "T-",
    "PWM0", "V+0", "GND0"..."""
    W, H = 246, 100
    FILAS = ("GND", "OE", "SCL", "SDA", "VCC", "V+")

    def __init__(self, x, y, rot=0):
        super().__init__("pca9685", x, y, rot)
        self.pines = {}
        for k, nombre in enumerate(self.FILAS):
            self.pines[nombre] = (10, 22 + k * 10)
            self.pines[nombre + "_d"] = (self.W - 10, 22 + k * 10)
        self.pines["T+"] = (113, 2)
        self.pines["T-"] = (133, 2)
        for c in range(16):
            x0 = self._x_canal(c)
            self.pines[f"PWM{c}"] = (x0, 64)
            self.pines[f"V+{c}"] = (x0, 74)
            self.pines[f"GND{c}"] = (x0, 84)

    @staticmethod
    def _x_canal(c):
        return 42 + (c // 4) * 42 + (c % 4) * 10

    def contenido(self):
        W, H = self.W, self.H
        azul, borde = "#1f4d96", "#163a73"
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="4" fill="{azul}" stroke="{borde}" stroke-width="1.2"/>']
        for cx, cy in ((6, 6), (W - 6, 6), (6, H - 6), (W - 6, H - 6)):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="#fff" stroke="#c9b37a" stroke-width="1"/>')
        # chip y componentes
        s += ['<rect x="104" y="30" width="38" height="16" fill="#1b1b1b"/>',
              _texto(123, 41, "PCA9685", 5.5, "#bbb", "middle"),
              '<rect x="196" y="12" width="4" height="7" fill="#f3d9d9" stroke="#c33" stroke-width="0.7"/>']
        for k in range(6):                                    # puentes de dirección A0–A5
            s.append(f'<rect x="{150 + k * 7}" y="14" width="4" height="6" fill="#c9b37a"/>')
        s.append(_texto(167, 28, "A0–A5", 5, ancla="middle"))
        for g in range(4):                                    # resistencias en las salidas
            s.append(f'<rect x="{self._x_canal(g * 4) - 4}" y="48" width="38" height="5" fill="#2b2b2b"/>')
        # bornera de los servos
        s += ['<rect x="103" y="-10" width="40" height="22" rx="1.5" fill="#1d6fb8" stroke="#124d82" stroke-width="0.8"/>']
        for px in (113, 133):
            s += [f'<circle cx="{px}" cy="2" r="5.5" fill="#d7dade" stroke="#888" stroke-width="0.7"/>',
                  f'<line x1="{px - 3.5}" y1="2" x2="{px + 3.5}" y2="2" stroke="#666" stroke-width="1.2"/>']
        s += [_texto(113, 22, "V+", 5.5, ancla="middle"), _texto(133, 22, "GND", 5.5, ancla="middle")]
        # tiras de control
        for lado, x0, ancla, dx in (("", 10, "start", 8), ("_d", W - 10, "end", -8)):
            s.append(f'<rect x="{x0 - 5}" y="17" width="10" height="60" fill="#1b1b1b"/>')
            for k, nombre in enumerate(self.FILAS):
                y0 = 22 + k * 10
                s.append(f'<rect x="{x0 - 1.6}" y="{y0 - 1.6}" width="3.2" height="3.2" fill="#d8c27a"/>')
                s.append(_texto(x0 + dx, y0 + 2, nombre, 5.5, ancla=ancla))
        # salidas
        for g in range(4):
            x0 = self._x_canal(g * 4)
            s.append(f'<rect x="{x0 - 5}" y="59" width="40" height="30" fill="#1b1b1b"/>')
        for c in range(16):
            x0 = self._x_canal(c)
            s.append(_texto(x0, 57, str(c), 5, ancla="middle"))
            for y0 in (64, 74, 84):
                s.append(f'<rect x="{x0 - 1.6}" y="{y0 - 1.6}" width="3.2" height="3.2" fill="#d8c27a"/>')
        s += [_texto(8, 12, "16-CH 12-BIT PWM/SERVO DRIVER · I2C", 5.5),
              _texto(W - 14, 95, "PWM · V+ · GND", 5, "#cfd8ea", "end")]
        return "".join(s)

    def enchufe(self, canal):
        """Conector de servo puesto en un canal: marca qué cable va en cada fila."""
        x, y = self.a_global(self._x_canal(canal), 64)
        _, y2 = self.a_global(self._x_canal(canal), 84)
        marcas = "".join(
            f'<rect x="{x - 3.5:.1f}" y="{yy - 1:.1f}" width="7" height="2" fill="{c}"/>'
            for yy, c in ((y, COLORES["naranja"]), ((y + y2) / 2, COLORES["rojo"]), (y2, COLORES["cafe"])))
        return (f'<rect x="{x - 5.5:.1f}" y="{y - 6:.1f}" width="11" height="{y2 - y + 12:.1f}" rx="1.2" '
                f'fill="#2a2a2a" stroke="#000" stroke-width="0.6"/>' + marcas)

    def salida_enchufe(self, canal):
        """Punto de donde sale la cinta del conector."""
        return self.a_global(self._x_canal(canal), 90)


class Enchufe(Pieza):
    """Conector de servo en un canal del PCA9685 (para que se dibuje encima)."""

    def __init__(self, pca, canal):
        super().__init__("enchufe", 0, 0)
        self.pca, self.canal = pca, canal

    def svg(self):
        return self.pca.enchufe(self.canal)


class ESP32S3CAM(Dibujada):
    """ESP32-S3 CAM N16R8 con OV3660 (67 × 30.8 mm, dos hileras de 20 pines a
    25.4 mm). Dibujo genérico: los dos USB-C a la izquierda y la antena a la
    derecha; 5V y G14 quedan arriba a la izquierda, GND abajo a la izquierda."""
    W, H = 262, 121
    ARRIBA = ("5V G14 G13 G12 G11 G10 G9 G46 G3 G8 G18 G17 G16 G15 G7 G6 G5 G4 EN 3V3").split()
    ABAJO = ("GND G19 G20 G21 G47 G48 G45 G0 G35 G36 G37 G38 G39 G40 G41 G42 G2 G1 RX TX").split()

    def __init__(self, x, y, rot=0):
        super().__init__("esp32s3cam", x, y, rot)
        self.pines = {}
        for k, (a, b) in enumerate(zip(self.ARRIBA, self.ABAJO)):
            self.pines[a] = (38 + k * 10, 10.5)
            self.pines[b] = (38 + k * 10, 110.5)

    def contenido(self):
        W, H = self.W, self.H
        s = [# antena, sale de la placa
             '<rect x="236" y="30" width="28" height="61" fill="#2c2f33" stroke="#16181a" stroke-width="0.8"/>',
             '<path d="M242 34 H258 V42 H244 V50 H258 V58 H244 V66 H258 V74 H244 V86" '
             'stroke="#a98f4a" stroke-width="1.6" fill="none"/>',
             f'<rect x="0" y="0" width="{W - 22}" height="{H}" rx="8" fill="#17181b" stroke="#000" stroke-width="1"/>']
        for cx, cy in ((12, 12), (12, H - 12)):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="#fff" stroke="#c9b37a" stroke-width="1"/>')
        # USB-C
        for cy, nombre in ((42, "OTG"), (79, "TTL")):
            s += [f'<rect x="-8" y="{cy - 15}" width="30" height="30" rx="4" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
                  f'<rect x="-8" y="{cy - 11}" width="5" height="22" rx="2.5" fill="#555"/>',
                  _texto(26, cy + 2, nombre, 5.5)]
        # botones, CH340 y LED
        for cy, nombre in ((32, "RST"), (89, "BOOT")):
            s += [f'<rect x="46" y="{cy - 6}" width="17" height="12" rx="1" fill="#cfd2d6" stroke="#888" stroke-width="0.6"/>',
                  f'<circle cx="54.5" cy="{cy}" r="3.6" fill="#f2efe6" stroke="#999" stroke-width="0.6"/>',
                  _texto(66, cy + 2, nombre, 4.6)]
        s += ['<rect x="46" y="48" width="42" height="25" fill="#222" stroke="#444" stroke-width="0.6"/>',
              _texto(67, 63, "CH340", 5.5, "#999", "middle"),
              '<rect x="88" y="84" width="8" height="8" fill="#eee" stroke="#999" stroke-width="0.6"/>',
              # conector del listón
              '<rect x="112" y="27" width="16" height="67" fill="#efece2" stroke="#999" stroke-width="0.8"/>',
              '<rect x="128" y="33" width="8" height="55" fill="#222"/>',
              # módulo
              '<rect x="146" y="28" width="92" height="65" rx="1" fill="#c9cbc6" stroke="#8c8f8a" stroke-width="0.8"/>',
              _texto(214, 47, "ESP32-S3", 6, "#555", "middle"),
              _texto(214, 56, "N16R8", 6, "#555", "middle"),
              # listón y cámara
              '<rect x="134" y="44" width="28" height="33" fill="#d99a2b"/>',
              '<rect x="156" y="42" width="37" height="37" rx="2" fill="#1a1a1a" stroke="#000" stroke-width="0.6"/>',
              '<circle cx="174.5" cy="60.5" r="13" fill="#262626" stroke="#444" stroke-width="1.4"/>',
              '<circle cx="174.5" cy="60.5" r="6.5" fill="#0b1a3a"/>',
              '<circle cx="172" cy="58" r="2" fill="#6d8fd6" opacity="0.8"/>',
              _texto(174.5, 88, "OV3660", 5.5, "#555", "middle")]
        for nombre, (px, py) in self.pines.items():
            marca = nombre in ("5V", "G14", "GND")
            s.append(f'<circle cx="{px}" cy="{py}" r="3" fill="#8f949b" stroke="#333" stroke-width="0.6"/>'
                     f'<rect x="{px - 1.3}" y="{py - 1.3}" width="2.6" height="2.6" fill="#e9e1c4"/>')
            s.append(_texto(px, py + (9 if py < 50 else -5), nombre.replace("G", "") if not marca else nombre,
                            4.2, "#ffd34d" if marca else "#c8ccd2", "middle"))
        return "".join(s)


class Panel8x8(Dibujada):
    """Panel CJMCU 8×8 de WS2812 (65 × 65 mm), visto de frente. Sin giro, la
    entrada está arriba a la izquierda y la salida abajo a la derecha, las dos
    entre renglones de LEDs. (x, y) es la esquina de arriba a la izquierda del
    panel ya girado. Pines: DIN, 5V, GND (entrada) y DOUT, 5V_s, GND_s (salida)."""
    L = 256

    def __init__(self, nombre, x, y, giro=0):
        L = self.L
        dx, dy = {0: (0, 0), 90: (L, 0), 180: (L, L), 270: (0, L)}[giro]
        super().__init__(nombre, x + dx, y + dy, giro)
        self.pines = {"DIN": (6.5, 29.2), "5V": (17, 29.2), "GND": (26.5, 29.2),
                      "GND_s": (229.5, 226.8), "5V_s": (239, 226.8), "DOUT": (249.5, 226.8)}

    def contenido(self):
        L, paso = self.L, 32.4
        s = [f'<rect x="0.6" y="0.6" width="{L - 1.2}" height="{L - 1.2}" rx="2" fill="#e8e6ee" stroke="#8d8a98" stroke-width="1"/>']
        for cx in (5, L - 5):
            for cy in (96, 128, 160):
                s.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#fff" stroke="#b5b2bf" stroke-width="0.8"/>')
        for j in range(8):
            for i in range(8):
                cx, cy = L / 2 + (i - 3.5) * paso, L / 2 + (j - 3.5) * paso
                primero, ultimo = i == j == 0, i == j == 7
                borde, g = ("#1f9d3a", 2.4) if primero else (("#c0392b", 2.4) if ultimo else ("#bdb9c6", 0.8))
                s += [f'<rect x="{cx - 10:.1f}" y="{cy - 10:.1f}" width="20" height="20" rx="1.5" fill="#fbfafc" stroke="{borde}" stroke-width="{g}"/>',
                      f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.6" fill="#ebe7da" stroke="#cfc9b8" stroke-width="0.8"/>',
                      f'<rect x="{cx - 1.6:.1f}" y="{cy - 1.6:.1f}" width="3.2" height="3.2" fill="#7d7768"/>']
        for px, py in self.pines.values():
            s.append(_agujero(px, py, 3.4))
        return "".join(s)

    def rotulo(self, numero, color="#1f6feb"):
        """Letrero al derecho en el centro y flecha de la entrada a la salida."""
        cx, cy = self.a_global(self.L / 2, self.L / 2)
        (x0, y0), (x1, y1) = self.a_global(58, 58), self.a_global(198, 198)
        a = math.atan2(y1 - y0, x1 - x0)
        punta = " ".join(f"{x1 + r * math.cos(a + g):.1f},{y1 + r * math.sin(a + g):.1f}"
                         for r, g in ((12, 0), (10, 2.3), (10, -2.3)))
        return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" '
                f'stroke-width="4" stroke-linecap="round" opacity="0.55"/>'
                f'<polygon points="{punta}" fill="{color}" opacity="0.75"/>'
                f'<rect x="{cx - 37:.1f}" y="{cy - 25:.1f}" width="74" height="50" rx="8" fill="#fff" stroke="{color}" stroke-width="1.6"/>'
                + _texto(cx, cy + 1, f"panel {numero}", 13, "#222", "middle", peso="bold", familia="'DejaVu Sans', Arial, sans-serif")
                + _texto(cx, cy + 16, f"giro {self.rot}°", 10.5, "#555", "middle", familia="'DejaVu Sans', Arial, sans-serif"))


class Rotulo(Pieza):
    """Un svg suelto, para dibujarlo encima de otras piezas."""

    def __init__(self, contenido):
        super().__init__("rotulo", 0, 0)
        self._svg = contenido

    def svg(self):
        return self._svg


class PowerBank(Dibujada):
    """Power bank USB de 5 V, con la salida USB-A a la derecha."""
    W, H = 150, 84

    def __init__(self, x, y, texto="5 V · 3 A", rot=0):
        super().__init__("powerbank", x, y, rot)
        self.texto = texto
        self.pines = {"USB": (self.W, self.H / 2)}

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="12" fill="#3a4250" stroke="#20262f" stroke-width="1.2"/>',
             f'<rect x="{W - 14}" y="{H / 2 - 13}" width="14" height="26" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
             _texto(W / 2 - 6, H / 2 - 4, "POWER BANK", 11, ancla="middle"),
             _texto(W / 2 - 6, H / 2 + 13, self.texto, 9.5, "#cfd6e0", "middle")]
        for k in range(4):
            s.append(f'<circle cx="{16 + k * 9}" cy="{H - 12}" r="2.2" fill="{"#6fd0ff" if k < 3 else "#59616e"}"/>')
        return "".join(s)


class UsbBornera(Dibujada):
    """Adaptador de USB-A macho a bornera de dos tornillos. USB a la izquierda;
    tornillos arriba. Pines: + y -."""
    W, H = 74, 46

    def __init__(self, x, y, rot=0):
        super().__init__("usb-bornera", x, y, rot)
        self.pines = {"USB": (-26, self.H / 2), "+": (22, 12), "-": (52, 12)}

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="-26" y="{H / 2 - 11}" width="28" height="22" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
             f'<rect x="-20" y="{H / 2 - 7}" width="5" height="5" fill="#777"/><rect x="-20" y="{H / 2 + 2}" width="5" height="5" fill="#777"/>',
             f'<rect x="0" y="0" width="{W}" height="{H}" rx="3" fill="#2f9e44" stroke="#1d5e2a" stroke-width="1"/>']
        for pin, signo in (("+", "+"), ("-", "−")):
            px, py = self.pines[pin]
            s += [f'<circle cx="{px}" cy="{py}" r="8" fill="#d7dade" stroke="#888" stroke-width="0.8"/>',
                  f'<line x1="{px - 5}" y1="{py}" x2="{px + 5}" y2="{py}" stroke="#666" stroke-width="1.4"/>',
                  _texto(px, 39, signo, 14, ancla="middle", peso="bold")]
        return "".join(s)


class TFT096(Dibujada):
    """Pantalla ST7735 de 0.96" y 160×80 por SPI, módulo de 8 pines. Dibujo
    genérico, con los pines abajo y GND a la izquierda. En la pantalla se ve
    lo que dibuja un sketch de prueba."""
    W, H = 132, 106
    PINES = ("GND", "VCC", "SCL", "SDA", "RES", "DC", "CS", "BLK")

    def __init__(self, x, y, rot=0):
        super().__init__("tft096", x, y, rot)
        self.pines = {n: (31 + k * 10, self.H - 9) for k, n in enumerate(self.PINES)}

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="4" fill="#1f4d96" stroke="#163a73" stroke-width="1.2"/>']
        for cx, cy in ((8, 8), (W - 8, 8), (8, H - 8), (W - 8, H - 8)):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="#fff" stroke="#c9b37a" stroke-width="1"/>')
        # vidrio y área activa (21.7 × 10.8 mm)
        s += ['<rect x="14" y="12" width="104" height="58" rx="2" fill="#0d0d10" stroke="#333" stroke-width="0.8"/>',
              '<rect x="23.3" y="19.7" width="85.4" height="42.6" fill="#000" stroke="#fff" stroke-width="0.6"/>',
              _texto(27, 26.5, "160 x 80", 4.6)]
        for k, (color, letra) in enumerate((("#f22", "R"), ("#1c1", "V"), ("#22f", "A"))):
            s += [f'<rect x="{26.5 + k * 26.5}" y="29" width="25" height="20" fill="{color}"/>',
                  _texto(39 + k * 26.5, 42.5, letra, 9, ancla="middle")]
        s.append('<rect x="46" y="52" width="7.5" height="7.5" fill="#ffdc00"/>')
        for nombre, (px, py) in self.pines.items():
            s.append(_agujero(px, py, 3.4))
            s.append(_texto(px + 1.6, py - 5.5, nombre, 4.6, rot=-90))
        return "".join(s)


class VL53L0X(Dibujada):
    """Módulo VL53L0X (GY-VL53L0XV2, morado), 25 × 10.7 mm, con su regulador.
    Dibujo genérico, pines arriba: VIN GND SCL SDA GPIO1 XSHUT."""
    W, H = 100, 58
    PINES = ("VIN", "GND", "SCL", "SDA", "GPIO1", "XSHUT")

    def __init__(self, x, y, rot=0):
        super().__init__("vl53l0x", x, y, rot)
        self.pines = {n: (25 + k * 10, 7) for k, n in enumerate(self.PINES)}

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="3" fill="#5b2d8e" stroke="#3d1d63" stroke-width="1.2"/>']
        for cx, cy in ((8, 8), (W - 8, 8)):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="#fff" stroke="#c9b37a" stroke-width="1"/>')
        # regulador, capacitores y el sensor (4.4 × 2.4 mm) con sus dos ventanas
        s += ['<rect x="8" y="38" width="11" height="8" fill="#1b1b1b"/>',
              '<rect x="25" y="40" width="5" height="4" rx="0.6" fill="#b98a55"/>',
              '<rect x="72" y="40" width="5" height="4" rx="0.6" fill="#b98a55"/>',
              '<rect x="39" y="35" width="22" height="13" rx="1.2" fill="#141414" stroke="#000" stroke-width="0.6"/>',
              '<circle cx="45" cy="41.5" r="3" fill="#3b2a12" stroke="#7a6a4a" stroke-width="0.6"/>',
              '<circle cx="55" cy="41.5" r="3" fill="#1d2a3d" stroke="#5a6a7a" stroke-width="0.6"/>',
              _texto(W - 6, H - 5, "VL53L0X", 5, "#d9c8f0", "end")]
        for nombre, (px, py) in self.pines.items():
            s.append(_agujero(px, py, 3.4))
            s.append(_texto(px + 1.5, py + 6, nombre, 4.2, ancla="end", rot=-90))
        return "".join(s)


class TiraWS2812(Dibujada):
    """Tramo de tira WS2812B de 60 LED/m (16.7 mm por LED, 10 mm de ancho).
    Entrada a la izquierda (5V, DIN, GND de arriba abajo), salida a la derecha."""
    PASO, H = 66, 40

    def __init__(self, nombre, x, y, leds=3):
        super().__init__(nombre, x, y)
        self.leds = leds
        self.W = leds * self.PASO
        self.pines = {"5V": (7, 9), "DIN": (7, 20), "GND": (7, 31),
                      "5V_s": (self.W - 7, 9), "DOUT": (self.W - 7, 20), "GND_s": (self.W - 7, 31)}

    def contenido(self):
        W, H, P = self.W, self.H, self.PASO
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="1.5" fill="#f4f4f2" stroke="#b9b9b4" stroke-width="1"/>']
        for k in range(self.leds):
            cx = P * k + P / 2
            s += [f'<rect x="{cx - 10}" y="{H / 2 - 10}" width="20" height="20" rx="1" fill="#fbfbf8" stroke="#bbb" stroke-width="0.8"/>',
                  f'<circle cx="{cx}" cy="{H / 2}" r="7.5" fill="#f2e8c4" stroke="#d6c995" stroke-width="0.6"/>',
                  f'<rect x="{cx + 12}" y="{H / 2 + 6}" width="5" height="3" fill="#b98a55"/>',
                  _texto(cx - 6, 7, "→", 6, "#888", "middle")]
            if k:
                s.append(f'<line x1="{P * k}" y1="1" x2="{P * k}" y2="{H - 1}" stroke="#c9c9c4" stroke-width="0.8" stroke-dasharray="2 2"/>')
        for nombre, (px, py) in self.pines.items():
            s.append(f'<rect x="{px - 4.5}" y="{py - 3.5}" width="9" height="7" rx="1" fill="#d9b26a" stroke="#a8843f" stroke-width="0.5"/>')
        etiquetas = (("+5V", 11), ("DIN", 22), ("GND", 33))
        for t, yy in etiquetas:
            s.append(_texto(14, yy - 1.5, t if t != "DIN" else "DIN", 3.6, "#666"))
            s.append(_texto(W - 14, yy - 1.5, t if t != "DIN" else "DO", 3.6, "#666", "end"))
        return "".join(s)


class MicroUsbMacho(Dibujada):
    """Conector micro USB macho con dos hilos (cable cortado). (x, y) es la
    punta del conector; sin giro, la punta mira hacia abajo y los hilos salen
    por arriba. Pines: + y − al final de los hilos."""

    def __init__(self, x, y, rot=0):
        super().__init__("micro-usb", x, y, rot)
        self.pines = {"+": (-3.5, -58), "-": (3.5, -58)}

    def contenido(self):
        return "".join([
            '<path d="M-3.5 -58 V-46" stroke="#d42a2a" stroke-width="2.6"/>',
            '<path d="M3.5 -58 V-46" stroke="#2b2b2b" stroke-width="2.6"/>',
            '<rect x="-7" y="-48" width="14" height="8" rx="2" fill="#2a2a2a"/>',
            '<rect x="-13" y="-41" width="26" height="29" rx="3" fill="#333" stroke="#111" stroke-width="0.8"/>',
            '<rect x="-10" y="-13" width="20" height="13" rx="1" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
            _texto(0, -24, "USB", 5, "#aaa", "middle"),
        ])


class Interruptor(Dibujada):
    """Interruptor deslizable de tres patas (SS12D00), visto de frente.
    Patas abajo: 1, C (común) y 2; con la palanca a la izquierda une C con 1."""
    W, H = 46, 20

    def __init__(self, x, y, rot=0):
        super().__init__("interruptor", x, y, rot)
        self.pines = {"1": (8, self.H + 9), "C": (23, self.H + 9), "2": (38, self.H + 9)}

    def contenido(self):
        W, H = self.W, self.H
        s = [_pata((x, H), (x, H + 9)) for x in (8, 23, 38)]
        s += [f'<rect x="0" y="0" width="{W}" height="{H}" rx="1.5" fill="#cfd2d6" stroke="#7d838a" stroke-width="0.9"/>',
              f'<rect x="7" y="6" width="32" height="8" rx="1" fill="#2b2b2b"/>',
              f'<rect x="9" y="-6" width="10" height="13" rx="1.5" fill="#3a3a3a" stroke="#111" stroke-width="0.7"/>']
        return "".join(s)


class PulsarH2(Dibujada):
    """UNIT Pulsar ESP32-H2 (formato Arduino Nano, 18 × 45 mm), vista de arriba.
    Dibujo genérico hecho a partir del pinout de UNIT Electronics. Sin giro, el
    USB-C queda a la izquierda; la hilera de arriba es D12 … TX0 y la de abajo
    D13 … VIN, las dos de izquierda a derecha. El conector de la pila (JST PH
    2.0) va abajo de la placa, del lado del USB: pines BAT+ y BAT-.
    marcar: nombres de pines que se resaltan en amarillo."""
    W, H = 180, 70
    ARRIBA = "D12 D11 D10 D9 D8 D7 D6 D5 D4 D3 D2 GND RST RX0 TX0".split()
    ABAJO = "D13 3V3 EN VBAT VSYS A2 A3 SDA SCL A6 RGB VUSB GND_a GND_b VIN".split()

    def __init__(self, x, y, rot=0, marcar=()):
        super().__init__("pulsar-h2", x, y, rot)
        self.marcar = set(marcar)
        self.pines = {}
        for k, (a, b) in enumerate(zip(self.ARRIBA, self.ABAJO)):
            self.pines[a] = (25 + k * 10, 5)
            self.pines[b] = (25 + k * 10, 65)
        self.pines["BAT+"] = (8, 79)
        self.pines["BAT-"] = (17, 79)

    def contenido(self):
        W, H = self.W, self.H
        s = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="5" fill="#1d1a14" stroke="#b08d3c" stroke-width="1"/>']
        for cx, cy in ((7, 7), (W - 7, 7), (7, H - 7), (W - 7, H - 7)):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="#fff" stroke="#c9b37a" stroke-width="0.8"/>')
        # conector de la pila, abajo de la placa (punteado)
        s += ['<rect x="2" y="69" width="22" height="13" rx="1.5" fill="#f4f1e8" stroke="#999" '
              'stroke-width="0.7" stroke-dasharray="2 1.5"/>',
              _texto(12.5, 76, "JST", 3.6, "#777", "middle")]
        # USB-C, botones, LED RGB, chip, microSD y QWIIC
        s += ['<rect x="-7" y="24" width="27" height="22" rx="4" fill="#d3d6da" stroke="#8d939a" stroke-width="0.8"/>',
              '<rect x="-7" y="29" width="5" height="12" rx="2.5" fill="#555"/>',
              _texto(8, 37, "USB-C", 3.8, "#444", "middle")]
        for cy, nombre in ((29, "BOOT"), (41, "RST")):
            s += [f'<rect x="25" y="{cy - 4.5}" width="11" height="9" rx="1" fill="#cfd2d6" stroke="#888" stroke-width="0.5"/>',
                  f'<circle cx="30.5" cy="{cy}" r="2.7" fill="#1f5fae" stroke="#123" stroke-width="0.5"/>',
                  _texto(38, cy + 1.3, nombre, 3.4, "#cbb67a")]
        s += ['<rect x="54" y="30" width="9" height="9" rx="1" fill="#f6f6f2" stroke="#999" stroke-width="0.5"/>',
              _texto(58.5, 44.5, "RGB", 3.4, "#cbb67a", "middle"),
              '<rect x="70" y="22" width="26" height="26" rx="1.5" fill="#141414" stroke="#000" stroke-width="0.6"/>',
              _texto(83, 34, "ESP32", 3.8, "#888", "middle"),
              _texto(83, 40, "H2", 3.8, "#888", "middle"),
              '<rect x="104" y="20" width="40" height="30" rx="1.5" fill="#2a2a2a" stroke="#555" stroke-width="0.6"/>',
              _texto(124, 34, "microSD", 4, "#999", "middle"),
              '<rect x="154" y="24" width="18" height="22" rx="1.5" fill="#f1e7c8" stroke="#a99a6a" stroke-width="0.6"/>',
              _texto(164.5, 35, "QWIIC", 3.4, "#7a6a3a", "middle", rot=-90),
              _texto(124, 46, "PULSAR H2", 4, "#e0c15a", "middle", peso="bold")]
        for nombre, (px, py) in self.pines.items():
            if nombre.startswith("BAT"):
                s.append(_agujero(px, py, 2.6))
                continue
            marca = nombre in self.marcar
            s.append(f'<circle cx="{px}" cy="{py}" r="3.2" fill="#d4b25a" stroke="#8c7a45" stroke-width="0.6"/>'
                     f'<circle cx="{px}" cy="{py}" r="1.4" fill="#333"/>')
            t = nombre.split("_")[0]
            if py < 35:
                s.append(_texto(px + 1.4, py + 6, t, 3.8, "#ffd34d" if marca else "#c8ccd2", "end", rot=-90))
            else:
                s.append(_texto(px + 1.4, py - 6, t, 3.8, "#ffd34d" if marca else "#c8ccd2", "start", rot=-90))
        return "".join(s)


class SensorPulso(Dibujada):
    """Sensor de pulso tipo Pulse Sensor Amped (XD-58C/D), redondo de 16 mm,
    visto del lado que va contra la piel: LED verde y fotocelda. (x, y) es el
    centro. Tres cables salen hacia arriba y terminan en los pines +, S y -, de
    izquierda a derecha (en la pieza real, seguir los letreros)."""
    R = 31

    def __init__(self, x, y, rot=0, largo=46):
        super().__init__("sensor-pulso", x, y, rot)
        self.largo = largo
        tope = -self.R - largo
        self.pines = {"+": (-12, tope), "S": (0, tope), "-": (12, tope)}

    def contenido(self):
        R, tope = self.R, -self.R - self.largo
        s = []
        for dx, color in ((-12, "#d42a2a"), (0, "#7b3fa0"), (12, "#2b2b2b")):
            s.append(f'<path d="M{dx} {-R + 6} V{tope}" stroke="{color}" stroke-width="2.6" fill="none"/>')
        s += [f'<circle cx="0" cy="0" r="{R}" fill="#232a52" stroke="#11152e" stroke-width="1.2"/>',
              f'<circle cx="0" cy="0" r="{R - 4}" fill="none" stroke="#3a4275" stroke-width="0.8"/>',
              # corazón
              '<path d="M0 17 C-14 7 -18 -2 -11 -8 C-6 -12 -1 -9 0 -5 C1 -9 6 -12 11 -8 C18 -2 14 7 0 17 Z" '
              'fill="none" stroke="#e8e8f0" stroke-width="1.2" opacity="0.5"/>',
              # LED verde y fotocelda
              '<rect x="-9" y="-4" width="8" height="8" rx="1" fill="#2fbf4f" stroke="#1a7a31" stroke-width="0.6"/>',
              '<rect x="3" y="-3" width="6" height="6" rx="0.8" fill="#151515" stroke="#555" stroke-width="0.5"/>',
              _texto(0, R - 7, "PULSO", 3.8, "#c8cbe0", "middle")]
        for nombre, (px, py) in self.pines.items():
            s.append(f'<rect x="{px - 2.6}" y="{py - 3}" width="5.2" height="6" rx="0.8" fill="#222" stroke="#000" stroke-width="0.5"/>')
            s.append(_texto(px + 4, py + 2, nombre, 4.6, "#333"))
        return "".join(s)


class Resistencia(Pieza):
    """Resistencia de patas largas entre dos agujeros. Colores: lista de bandas."""

    def __init__(self, a, b, bandas, centro=0.5, etiqueta=""):
        super().__init__("resistencia", 0, 0)
        self.a, self.b, self.bandas, self.centro, self.etiqueta = a, b, bandas, centro, etiqueta

    def svg(self):
        (ax, ay), (bx, by) = self.a, self.b
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        largo = math.hypot(bx - ax, by - ay)
        c = largo * self.centro
        L = 30
        cuerpo = [f'<line x1="0" y1="0" x2="{largo:.1f}" y2="0" stroke="#8a8a8a" stroke-width="1.6" stroke-linecap="round"/>',
                  f'<rect x="{c - L / 2:.1f}" y="-4.2" width="{L}" height="8.4" rx="3.5" fill="#d9c08f" stroke="#a8915e" stroke-width="0.6"/>']
        for i, color in enumerate(self.bandas):
            bx0 = c - L / 2 + 6 + i * 5.2 + (3 if i == len(self.bandas) - 1 else 0)
            cuerpo.append(f'<rect x="{bx0:.1f}" y="-4.2" width="2.6" height="8.4" fill="{color}"/>')
        g = f'<g transform="translate({ax:.1f} {ay:.1f}) rotate({ang:.2f})">{"".join(cuerpo)}</g>'
        if self.etiqueta:
            px = ax + (bx - ax) * self.centro
            py = ay + (by - ay) * self.centro
            g += _texto(px, py - 7, self.etiqueta, 6.5, "#333", "middle")
        return g


class Diodo(Pieza):
    """Diodo de patas largas (1N4007) del ánodo a al cátodo b; la banda va del lado b."""

    def __init__(self, a, b, centro=0.5, etiqueta=""):
        super().__init__("diodo", 0, 0)
        self.a, self.b, self.centro, self.etiqueta = a, b, centro, etiqueta

    def svg(self):
        (ax, ay), (bx, by) = self.a, self.b
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        largo = math.hypot(bx - ax, by - ay)
        c, L = largo * self.centro, 22
        cuerpo = [f'<line x1="0" y1="0" x2="{largo:.1f}" y2="0" stroke="#8a8a8a" stroke-width="1.6" stroke-linecap="round"/>',
                  f'<rect x="{c - L / 2:.1f}" y="-4" width="{L}" height="8" rx="1.5" fill="#1d1d1d"/>',
                  f'<rect x="{c + L / 2 - 6:.1f}" y="-4" width="3" height="8" fill="#cfcfcf"/>']
        g = f'<g transform="translate({ax:.1f} {ay:.1f}) rotate({ang:.2f})">{"".join(cuerpo)}</g>'
        if self.etiqueta:
            g += _texto(ax + (bx - ax) * self.centro, ay + (by - ay) * self.centro - 7, self.etiqueta, 6.5, "#333", "middle")
        return g


# ── cables ───────────────────────────────────────────────────────────────────

COLORES = {
    "rojo": "#d42a2a", "negro": "#2b2b2b", "amarillo": "#f2c21b", "naranja": "#f07c1a",
    "azul": "#2a63d4", "verde": "#2f9e44", "morado": "#8a4fc8", "blanco": "#f2f2f2", "cafe": "#6b3e1f",
}


class Cable:
    def __init__(self, puntos, color, radio=5):
        self.puntos, self.color, self.radio = puntos, COLORES.get(color, color), radio

    def _camino(self):
        p = self.puntos
        d = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
        for i in range(1, len(p) - 1):
            (x0, y0), (x1, y1), (x2, y2) = p[i - 1], p[i], p[i + 1]
            l1 = math.hypot(x1 - x0, y1 - y0) or 1
            l2 = math.hypot(x2 - x1, y2 - y1) or 1
            r = min(self.radio, l1 / 2, l2 / 2)
            a = (x1 - (x1 - x0) / l1 * r, y1 - (y1 - y0) / l1 * r)
            b = (x1 + (x2 - x1) / l2 * r, y1 + (y2 - y1) / l2 * r)
            d += f" L{a[0]:.1f} {a[1]:.1f} Q{x1:.1f} {y1:.1f} {b[0]:.1f} {b[1]:.1f}"
        d += f" L{p[-1][0]:.1f} {p[-1][1]:.1f}"
        return d

    def svg(self):
        d = self._camino()
        borde = "#555" if self.color == COLORES["blanco"] else "rgba(0,0,0,0.45)"
        extremos = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1" fill="#9a9a9a" stroke="#666" stroke-width="0.5"/>'
                           for x, y in (self.puntos[0], self.puntos[-1]))
        return (f'<path d="{d}" fill="none" stroke="{borde}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{self.color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="0.9" stroke-linecap="round" '
                f'transform="translate(-0.6 -0.6)"/>' + extremos)


def _desplazar(puntos, d):
    """Línea paralela a un camino ortogonal, a distancia d (positivo = izquierda al avanzar)."""
    def normal(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        return (dy / l, -dx / l)
    salida = []
    for k, p in enumerate(puntos):
        if k == 0:
            n = normal(puntos[0], puntos[1])
        elif k == len(puntos) - 1:
            n = normal(puntos[-2], puntos[-1])
        else:
            n1, n2 = normal(puntos[k - 1], p), normal(p, puntos[k + 1])
            n = (n1[0] + n2[0], n1[1] + n2[1])
        salida.append((p[0] + n[0] * d, p[1] + n[1] * d))
    return salida


class Cinta:
    """Cable plano de servo: tres hilos paralelos (café, rojo, naranja).
    camino: línea central; finales: un punto por hilo, en el mismo orden que colores."""

    def __init__(self, camino, finales, colores=("naranja", "rojo", "cafe"), sep=3.2):
        self.camino, self.finales, self.colores, self.sep = camino, finales, colores, sep

    def svg(self):
        n = len(self.colores)
        partes = []
        for k, color in enumerate(self.colores):
            d = (k - (n - 1) / 2) * self.sep
            puntos = _desplazar(self.camino, d) + [self.finales[k]]
            c = Cable(puntos, color, radio=3)
            dd = c._camino()
            partes.append(f'<path d="{dd}" fill="none" stroke="rgba(0,0,0,0.4)" stroke-width="3.2" '
                          f'stroke-linecap="round" stroke-linejoin="round"/>'
                          f'<path d="{dd}" fill="none" stroke="{c.color}" stroke-width="2.4" '
                          f'stroke-linecap="round" stroke-linejoin="round"/>')
        return "".join(partes)


class Union:
    """Punto de soldadura donde se juntan cables."""

    def __init__(self, x, y):
        self.x, self.y = x, y

    def svg(self):
        return f'<circle cx="{self.x:.1f}" cy="{self.y:.1f}" r="3" fill="#b9b9b9" stroke="#666" stroke-width="0.7"/>'


# ── diagrama ─────────────────────────────────────────────────────────────────

class Diagrama:
    def __init__(self, ancho, alto, titulo="", subtitulo=""):
        self.ancho, self.alto = ancho, alto
        self.titulo, self.subtitulo = titulo, subtitulo
        self.piezas, self.cables, self.notas = [], [], []

    def agregar(self, *piezas):
        self.piezas += piezas
        return piezas[0] if len(piezas) == 1 else piezas

    def cable(self, color, *puntos, radio=5):
        self.cables.append(Cable(list(puntos), color, radio))

    def cinta(self, camino, finales, **kw):
        self.cables.append(Cinta(camino, finales, **kw))

    def union(self, x, y):
        self.cables.append(Union(x, y))

    def nota(self, x, y, texto, tam=8, color="#333", ancla="start", peso="normal"):
        self.notas.append(_texto(x, y, texto, tam, color, ancla, peso=peso,
                                 familia="'DejaVu Sans', Arial, sans-serif"))

    def svg(self, escala=3):
        piezas = "".join(p.svg() for p in self.piezas)
        cables = "".join(c.svg() for c in self.cables)
        cabeza = ""
        if self.titulo:
            cabeza += _texto(16, 26, self.titulo, 15, "#222", peso="bold", familia="'DejaVu Sans', Arial, sans-serif")
        if self.subtitulo:
            cabeza += _texto(16, 42, self.subtitulo, 8.5, "#555", familia="'DejaVu Sans', Arial, sans-serif")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.ancho * escala}" height="{self.alto * escala}" viewBox="0 0 {self.ancho} {self.alto}">'
                f'<rect width="100%" height="100%" fill="#ffffff"/>'
                f'{cabeza}{piezas}{cables}{"".join(self.notas)}</svg>')

    def guardar(self, base, escala=3):
        base = Path(base)
        base.with_suffix(".svg").write_text(self.svg(escala), encoding="utf-8")
        subprocess.run(["inkscape", str(base.with_suffix(".svg")), "--export-type=png",
                        f"--export-filename={base.with_suffix('.png')}", "--export-background=white"],
                       check=True, capture_output=True)
        return base.with_suffix(".svg"), base.with_suffix(".png")
