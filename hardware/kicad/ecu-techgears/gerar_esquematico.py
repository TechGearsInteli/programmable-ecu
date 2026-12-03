"""Gera o esquemático KiCad 8 da ECU TechGears (versão 2, desenho refeito).

As ligações vêm do PR #202 e de docs/docs/fatos.md (vale a linha de 02/12/2026
22:20: /OE das bobinas no GPIO 38, 23 GPIO). O desenho é posicionado à mão neste
arquivo, em grade de 2,54 mm. Sai uma folha única e plana (A0), com uma região
emoldurada por função; entre regiões a ligação é por rótulo de rede.

Os símbolos saem da biblioteca padrão do KiCad 8 e são copiados para
ecu-techgears.kicad_sym, que vai junto no git. Sem o KiCad instalado, o script
relê essa cópia.

Uso:
  python hardware/kicad/ecu-techgears/gerar_esquematico.py
  python hardware/kicad/ecu-techgears/gerar_esquematico.py --lint
"""

from __future__ import annotations

import os
import re
import sys
import uuid
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = "ecu-techgears"
LIB_NICK = "ECU"
LIB_FILE = ROOT / f"{PROJECT}.kicad_sym"
DATE = "2026-12-03"
REV = "0.3"
G = 2.54

KICAD_SYMBOLS = [
    Path(os.environ.get("KICAD8_SYMBOL_DIR", "")),
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/KiCad/8.0/share/kicad/symbols",
    Path("C:/Program Files/KiCad/8.0/share/kicad/symbols"),
    Path("/usr/share/kicad/symbols"),
]

STD_SYMBOLS = {
    "R": ("Device", "R"),
    "C": ("Device", "C"),
    "C_Polarized": ("Device", "C_Polarized"),
    "D": ("Device", "D"),
    "D_Schottky": ("Device", "D_Schottky"),
    "D_Zener": ("Device", "D_Zener"),
    "D_TVS": ("Device", "D_TVS"),
    "Fuse": ("Device", "Fuse"),
    "L": ("Device", "L"),
    "Q_NPN_BCE": ("Device", "Q_NPN_BCE"),
    "IRLZ44N": ("Transistor_FET", "IRLZ44N"),
    "74HCT244": ("74xx", "74HCT244"),
    "LED": ("Device", "LED"),
    "NetTie_2": ("Device", "NetTie_2"),
    "Relay_SPDT": ("Relay", "Relay_SPDT"),
    "Conn_01x01": ("Connector_Generic", "Conn_01x01"),
    "Conn_01x02": ("Connector_Generic", "Conn_01x02"),
    "Conn_01x03": ("Connector_Generic", "Conn_01x03"),
    "Conn_01x04": ("Connector_Generic", "Conn_01x04"),
    "Conn_01x05": ("Connector_Generic", "Conn_01x05"),
    "GND": ("power", "GND"),
    "+5V": ("power", "+5V"),
    "+3V3": ("power", "+3V3"),
    "+12V": ("power", "+12V"),
    "PWR_FLAG": ("power", "PWR_FLAG"),
}

RED = (194, 0, 0)
GRAY = (110, 110, 110)
BLUE = (0, 70, 160)


def uid() -> str:
    return str(uuid.uuid4())


def num(value: float) -> str:
    value = round(float(value), 4)
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))
    return f"{value:.4f}".rstrip("0").rstrip(".")


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def key(x: float, y: float) -> tuple[float, float]:
    return (round(x, 3), round(y, 3))


def g(value: float) -> float:
    """Encaixa na grade de conexão do KiCad (1,27 mm)."""
    return round(round(value / 1.27) * 1.27, 3)


# ---------------------------------------------------------------- símbolos


def extract_symbol(text: str, name: str) -> str | None:
    start = text.find(f'\n\t(symbol "{name}"')
    if start < 0:
        start = text.find(f'\n(symbol "{name}"')
        if start < 0:
            return None
    start = text.find("(", start)
    depth = 0
    for index in range(start, len(text)):
        if text[index] == "(":
            depth += 1
        elif text[index] == ")":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def children(block: str) -> list[str]:
    quote = block.find('"')
    end_name = block.find('"', quote + 1)
    depth = 1
    start = None
    kids: list[str] = []
    for index in range(end_name + 1, len(block)):
        char = block[index]
        if char == "(":
            if depth == 1:
                start = index
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 1 and start is not None:
                kids.append(block[start : index + 1])
                start = None
            if depth == 0:
                break
    return kids


def flatten(name: str, block: str, parent_name: str | None, parent: str | None) -> str:
    """Símbolo sem extends, com as unidades renomeadas para o nome novo."""
    if parent is None:
        kids = children(block)
        src_name = block.split('"', 2)[1]
    else:
        own = {k.split('"', 2)[1]: k for k in children(block) if k.startswith('(property "')}
        kids = []
        for kid in children(parent):
            if kid.startswith('(property "'):
                kids.append(own.pop(kid.split('"', 2)[1], kid))
            else:
                kids.append(kid)
        kids.extend(own.values())
        src_name = parent_name
    out = []
    for kid in kids:
        if kid.startswith("(extends "):
            continue
        if kid.startswith('(symbol "'):
            kid = kid.replace(f'(symbol "{src_name}_', f'(symbol "{name}_', 1)
        out.append(kid)
    return f'(symbol "{name}"\n' + "\n".join(out) + "\n)"


B = "bidirectional"
ESP_J1 = [
    ("3V3", "power_out"), ("3V3", "passive"), ("RST", "input"), ("GPIO4", B), ("GPIO5", B),
    ("GPIO6", B), ("GPIO7", B), ("GPIO15", B), ("GPIO16", B), ("GPIO17", B), ("GPIO18", B),
    ("GPIO8", B), ("GPIO3", B), ("GPIO46", B), ("GPIO9", B), ("GPIO10", B), ("GPIO11", B),
    ("GPIO12", B), ("GPIO13", B), ("GPIO14", B), ("5V", "power_in"), ("GND", "power_in"),
]
ESP_J3 = [
    ("GND", "power_in"), ("GPIO43/TX0", B), ("GPIO44/RX0", B), ("GPIO1", B), ("GPIO2", B),
    ("GPIO42", B), ("GPIO41", B), ("GPIO40", B), ("GPIO39", B), ("GPIO38", B), ("GPIO37", B),
    ("GPIO36", B), ("GPIO35", B), ("GPIO0", B), ("GPIO45", B), ("GPIO48", B), ("GPIO47", B),
    ("GPIO21", B), ("GPIO20", B), ("GPIO19", B), ("GND", "power_in"), ("GND", "power_in"),
]


def esp_symbol_block() -> str:
    """DevKitC-1: J1 à esquerda e J3 à direita, na ordem física do header."""
    pins = []
    top = 27.94
    for side, header, x, angle in (("J1", ESP_J1, -22.86, 0), ("J3", ESP_J3, 22.86, 180)):
        for index, (name, kind) in enumerate(header):
            y = top - index * G
            pins.append(
                f'(pin {kind} line (at {num(x)} {num(y)} {angle}) (length 7.62)'
                f' (name "{name}" (effects (font (size 1.27 1.27))))'
                f' (number "{side}.{index + 1}" (effects (font (size 1.27 1.27)))))'
            )
    return (
        '(symbol "ESP32-S3-DevKitC-1" (pin_names (offset 1.016)) (exclude_from_sim no)'
        " (in_bom yes) (on_board yes)\n"
        '(property "Reference" "U" (at 0 32.385 0) (effects (font (size 1.27 1.27))))\n'
        '(property "Value" "ESP32-S3-DevKitC-1" (at 0 -29.845 0) (effects (font (size 1.27 1.27))))\n'
        '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '(property "Datasheet" "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/'
        'esp32-s3-devkitc-1/user_guide_v1.1.html" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '(property "Description" "ESP32-S3 DevKitC-1 N8R2, headers J1 e J3 na ordem fisica"'
        " (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n"
        '(symbol "ESP32-S3-DevKitC-1_0_1"\n'
        "(rectangle (start -15.24 30.48) (end 15.24 -27.94)"
        " (stroke (width 0.254) (type default)) (fill (type background)))\n)\n"
        '(symbol "ESP32-S3-DevKitC-1_1_1"\n' + "\n".join(pins) + "\n)\n)"
    )


def box_symbol(name: str, ref: str, desc: str, rect: tuple[float, float, float, float],
               pins: list[tuple[str, str, str, float, float, int]]) -> str:
    """Símbolo retangular. Coordenadas do símbolo: Y para cima."""
    x1, y1, x2, y2 = rect
    pin_txt = []
    for number, pname, kind, x, y, angle in pins:
        pin_txt.append(
            f'(pin {kind} line (at {num(x)} {num(y)} {angle}) (length 2.54)'
            f' (name "{pname}" (effects (font (size 1.27 1.27))))'
            f' (number "{number}" (effects (font (size 1.27 1.27)))))'
        )
    return (
        f'(symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no)'
        " (in_bom yes) (on_board yes)\n"
        f'(property "Reference" "{ref}" (at 0 {num(y2 + 2.54)} 0) (effects (font (size 1.27 1.27))))\n'
        f'(property "Value" "{name}" (at 0 {num(y1 - 2.54)} 0) (effects (font (size 1.27 1.27))))\n'
        '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'(property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'(symbol "{name}_0_1"\n'
        f"(rectangle (start {num(x1)} {num(y1)}) (end {num(x2)} {num(y2)})"
        " (stroke (width 0.254) (type default)) (fill (type background)))\n)\n"
        f'(symbol "{name}_1_1"\n' + "\n".join(pin_txt) + "\n)\n)"
    )


@dataclass
class SymbolDef:
    name: str
    block: str
    pins: dict[str, tuple[float, float]]
    body: tuple[float, float, float, float]


def parse_pins(block: str) -> dict[str, tuple[float, float]]:
    pins = {}
    for match in re.finditer(r"\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) \d+\)[\s\S]*?\(number \"([^\"]*)\"", block):
        pins[match.group(3)] = (float(match.group(1)), float(match.group(2)))
    return pins


def parse_body(block: str) -> tuple[float, float, float, float]:
    """Caixa do desenho do símbolo, sem os pinos e sem as propriedades."""
    xs: list[float] = []
    ys: list[float] = []
    graphics = re.sub(r"\(pin \w+ \w+[\s\S]*?\(number \"[^\"]*\"[\s\S]*?\)\s*\)\s*\)", "", block)
    graphics = re.sub(r"\(property \"[\s\S]*?\(effects[\s\S]*?\)\s*\)\s*\)", "", graphics)
    for match in re.finditer(r"\((?:xy|start|end|mid) ([-\d.]+) ([-\d.]+)\)", graphics):
        xs.append(float(match.group(1)))
        ys.append(float(match.group(2)))
    for match in re.finditer(r"\(center ([-\d.]+) ([-\d.]+)\)\s*\(radius ([\d.]+)\)", graphics):
        cx, cy, r = (float(v) for v in match.groups())
        xs += [cx - r, cx + r]
        ys += [cy - r, cy + r]
    if not xs:
        return (-1.27, -1.27, 1.27, 1.27)
    return (min(xs), min(ys), max(xs), max(ys))


class Library:
    def __init__(self) -> None:
        self.defs: dict[str, SymbolDef] = {}
        source = next((p for p in KICAD_SYMBOLS if str(p) not in ("", ".") and (p / "Device.kicad_sym").exists()), None)
        cache: dict[str, str] = {}
        local = LIB_FILE.read_text(encoding="utf-8") if LIB_FILE.exists() else ""
        for name, (lib, sym) in STD_SYMBOLS.items():
            if source is not None:
                if lib not in cache:
                    cache[lib] = (source / f"{lib}.kicad_sym").read_text(encoding="utf-8")
                text = cache[lib]
                block = extract_symbol(text, sym)
                if block is None:
                    raise SystemExit(f"símbolo não encontrado: {lib}:{sym}")
                parent_match = re.search(r'\(extends "([^"]+)"\)', block)
                if parent_match:
                    parent = extract_symbol(text, parent_match.group(1))
                    flat = flatten(name, block, parent_match.group(1), parent)
                else:
                    flat = flatten(name, block, None, None)
            else:
                flat = extract_symbol(local, name)
                if flat is None:
                    raise SystemExit("KiCad 8 não encontrado e ecu-techgears.kicad_sym sem " + name)
            self.add(name, flat)
        self.add("ESP32-S3-DevKitC-1", esp_symbol_block())
        self.add("Modulo_Buck", box_symbol(
            "Modulo_Buck", "U", "Modulo MakerHero LM2576HV, L diodo e capacitor internos",
            (-15.24, -6.35, 15.24, 6.35),
            [("1", "VIN", "passive", -17.78, 2.54, 0),
             ("2", "GND", "power_in", 0, -8.89, 270),
             ("3", "VOUT", "passive", 17.78, 2.54, 180)],
        ))
        self.add("Porta_Fusivel", box_symbol(
            "Porta_Fusivel", "J", "Porta-fusivel em serie com o fusivel",
            (-6.35, -3.81, 6.35, 3.81),
            [("1", "1", "passive", -8.89, 0, 0), ("2", "2", "passive", 8.89, 0, 180)],
        ))
        self.add("Controlador_RT", box_symbol(
            "Controlador_RT", "U", "Kit wideband RT Performance LSU 4.9",
            (-16.51, -7.62, 16.51, 7.62),
            [("1", "+12V", "passive", -19.05, 2.54, 0),
             ("2", "GND", "passive", 0, -10.16, 270),
             ("3", "OUT", "passive", 19.05, 2.54, 180)],
        ))
        self.add("Waveshare_LCD", box_symbol(
            "Waveshare_LCD", "U", "Tela Waveshare ESP32-S3-Touch-LCD-4.3, so UART",
            (-20.32, -7.62, 20.32, 7.62),
            [("1", "RX", "passive", -22.86, 5.08, 0),
             ("2", "TX", "passive", -22.86, 0, 0),
             ("3", "GND", "passive", -22.86, -5.08, 0)],
        ))

    def add(self, name: str, block: str) -> None:
        self.defs[name] = SymbolDef(name, block, parse_pins(block), parse_body(block))

    def write_library(self) -> None:
        body = "\n".join(d.block for d in self.defs.values())
        LIB_FILE.write_text(
            '(kicad_symbol_lib\n(version 20231120)\n(generator "ecu-techgears")\n(generator_version "8.0")\n'
            + body
            + "\n)\n",
            encoding="utf-8",
        )

    def embedded(self, name: str) -> str:
        return self.defs[name].block.replace(f'(symbol "{name}"', f'(symbol "{LIB_NICK}:{name}"', 1)


LIB = Library()


def transform(px: float, py: float, rot: int, mirror: bool) -> tuple[float, float]:
    """Coordenada do símbolo (Y para cima) para a folha (Y para baixo)."""
    x, y = px, -py
    if mirror:
        x = -x
    rot %= 360
    if rot == 90:
        x, y = y, -x
    elif rot == 180:
        x, y = -x, -y
    elif rot == 270:
        x, y = -y, x
    return x, y


# ---------------------------------------------------------------- folha


@dataclass
class Part:
    name: str
    ref: str
    value: str
    x: float
    y: float
    rot: int
    mirror: bool
    pins: dict[str, tuple[float, float]]
    body: tuple[float, float, float, float]
    fields: list[tuple[str, str, float, float, str, bool]] = field(default_factory=list)
    uuid: str = field(default_factory=uid)
    in_bom: bool = True

    def p(self, number: str) -> tuple[float, float]:
        return self.pins[number]


@dataclass
class Text:
    x: float
    y: float
    text: str
    size: float = 1.27
    bold: bool = False
    color: tuple[int, int, int] | None = None
    justify: str = "left top"
    park: bool = False


class Sheet:
    def __init__(self, filename: str, title: str, page: int, paper: str = "A3") -> None:
        self.filename = filename
        self.title = title
        self.page = page
        self.paper = paper
        self.file_uuid = uid()
        self.sheet_uuid = uid()
        self.parts: list[Part] = []
        self.segments: list[tuple[float, float, float, float]] = []
        self.labels: list[tuple[str, float, float, int, str]] = []
        self.noconn: list[tuple[float, float]] = []
        self.texts: list[Text] = []
        self.rects: list[tuple[float, float, float, float]] = []
        self.frames: list[tuple[float, float, float, float]] = []
        self.nodes: set[tuple[float, float]] = set()
        self.counters: dict[str, int] = {}
        self.blocks: list[tuple[str, tuple, tuple]] = []
        self.local_labels: list[tuple[str, float, float, int]] = []

    def mark(self) -> tuple:
        return (len(self.parts), len(self.segments), len(self.labels), len(self.texts), len(self.noconn), len(self.rects))

    def add_block(self, name: str, start: tuple) -> None:
        self.blocks.append((name, start, self.mark()))

    def ref(self, prefix: str) -> str:
        self.counters[prefix] = self.counters.get(prefix, 0) + 1
        if prefix.startswith("#"):
            return f"{prefix}{self.page}{self.counters[prefix]:02d}"
        return f"{prefix}{self.page - 1}{self.counters[prefix]:02d}"

    def part(
        self,
        name: str,
        prefix: str,
        value: str,
        at: tuple[float, float] | None = None,
        rot: int = 0,
        mirror: bool = False,
        anchor: tuple[str, float, float] | None = None,
        fields: str = "right",
        show_value: bool = True,
        show_ref: bool = True,
        ref: str | None = None,
    ) -> Part:
        sdef = LIB.defs[name]
        if anchor is not None:
            pin, ax, ay = anchor
            dx, dy = transform(*sdef.pins[pin], rot, mirror)
            x, y = ax - dx, ay - dy
        else:
            x, y = at
        pins = {}
        for number, (px, py) in sdef.pins.items():
            dx, dy = transform(px, py, rot, mirror)
            pins[number] = (round(x + dx, 3), round(y + dy, 3))
        corners = [transform(sdef.body[0], sdef.body[1], rot, mirror), transform(sdef.body[2], sdef.body[3], rot, mirror)]
        body = (
            x + min(c[0] for c in corners),
            y + min(c[1] for c in corners),
            x + max(c[0] for c in corners),
            y + max(c[1] for c in corners),
        )
        item = Part(name, ref or self.ref(prefix), value, round(x, 3), round(y, 3), rot, mirror, pins, body)
        item.in_bom = not prefix.startswith("#")
        self.place_fields(item, fields, show_ref, show_value)
        self.parts.append(item)
        return item

    def place_fields(self, part: Part, side: str, show_ref: bool, show_value: bool) -> None:
        x1, y1, x2, y2 = part.body
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        if side == "right":
            spots = [(x2 + 1.27, cy - 1.27, "left"), (x2 + 1.27, cy + 1.27, "left")]
        elif side == "left":
            spots = [(x1 - 1.27, cy - 1.27, "right"), (x1 - 1.27, cy + 1.27, "right")]
        elif side == "above":
            spots = [(cx, y1 - 3.81, "center"), (cx, y1 - 1.524, "center")]
        elif side == "below":
            spots = [(cx, y2 + 1.524, "center"), (cx, y2 + 3.81, "center")]
        elif side == "split":
            spots = [(cx, y1 - 1.778, "center"), (cx, y2 + 1.778, "center")]
        elif side == "top":
            spots = [(x1, y1 - 3.81, "left"), (x1, y1 - 1.524, "left")]
        else:
            spots = [(cx, cy, "center"), (cx, cy, "center")]
        part.fields = [
            ("Reference", part.ref, spots[0][0], spots[0][1], spots[0][2], not show_ref),
            ("Value", part.value, spots[1][0], spots[1][1], spots[1][2], not show_value),
        ]
        self.center_fields(part)

    @staticmethod
    def center_fields(part: Part) -> None:
        """Peça girada ou espelhada inverte a justificação do KiCad; centralizado não muda."""
        if part.rot == 0 and not part.mirror:
            return
        fixed = []
        for name, value, fx, fy, justify, hidden in part.fields:
            half = len(value) * 1.27 * 0.92 / 2
            if justify == "left":
                fx += half
            elif justify == "right":
                fx -= half
            fixed.append((name, value, fx, fy, "center", hidden))
        part.fields = fixed

    def power(self, kind: str, x: float, y: float, rot: int = 0, show: bool | None = None) -> Part:
        if show is None:
            show = kind not in ("GND", "PWR_FLAG")
        prefix = "#FLG" if kind == "PWR_FLAG" else "#PWR"
        part = self.part(kind, prefix, kind, at=(x, y), rot=rot, fields="none", show_value=show, show_ref=False)
        bx1, by1, bx2, by2 = part.body
        if rot == 0:
            spot = (x, by1 - 1.27, "center")
        elif rot == 180:
            spot = (x, by2 + 1.27, "center")
        elif rot == 90:
            spot = (bx2 + 0.635, y, "left")
        else:
            spot = (bx1 - 0.635, y, "right")
        part.fields = [
            ("Reference", part.ref, x, y, "center", True),
            ("Value", kind, spot[0], spot[1], spot[2], not show),
        ]
        self.center_fields(part)
        return part

    def gnd(self, x: float, y: float, rot: int = 0) -> Part:
        return self.power("GND", x, y, rot)

    def wire(self, *pts: tuple[float, float]) -> None:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) > 1e-6 and abs(y1 - y2) > 1e-6:
                raise ValueError(f"fio diagonal em {self.filename}: {(x1, y1)} -> {(x2, y2)}")
            if key(x1, y1) == key(x2, y2):
                continue
            self.segments.append((round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3)))

    def node(self, x: float, y: float) -> tuple[float, float]:
        self.nodes.add(key(x, y))
        return (x, y)

    def label(self, name: str, x: float, y: float, side: str, shape: str = "bidirectional") -> None:
        angle = {"right": 0, "left": 180, "up": 90, "down": 270}[side]
        self.labels.append((name, round(x, 3), round(y, 3), angle, shape))

    def local(self, name: str, x: float, y: float) -> None:
        self.local_labels.append((name, round(x, 3), round(y, 3), 0))

    def nc(self, x: float, y: float) -> None:
        self.noconn.append(key(x, y))

    def text(self, x: float, y: float, text: str, size: float = 1.27, bold: bool = False,
             color: tuple[int, int, int] | None = None, justify: str = "left top", park: bool = False) -> None:
        self.texts.append(Text(x, y, text, size, bold, color, justify, park))

    def confirm(self, x: float, y: float, text: str, justify: str = "left top") -> None:
        self.text(x, y, "A CONFIRMAR: " + text, 1.27, True, RED, justify)

    def rect(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.rects.append((x1, y1, x2, y2))

    def header(self, subtitle: str) -> None:
        self.text(15.24, 15.24, self.title, 3.0, True)
        self.text(15.24, 21.59, subtitle, 1.5, False, GRAY)

    def split_at_nodes(self) -> None:
        changed = True
        while changed:
            changed = False
            out = []
            for seg in self.segments:
                cut = next((pt for pt in self.nodes if on_interior(seg, *pt)), None)
                if cut:
                    out.append((seg[0], seg[1], cut[0], cut[1]))
                    out.append((cut[0], cut[1], seg[2], seg[3]))
                    changed = True
                else:
                    out.append(seg)
            self.segments = out

    def connection_counts(self) -> dict[tuple[float, float], int]:
        counts: dict[tuple[float, float], int] = {}
        for x1, y1, x2, y2 in self.segments:
            for point in (key(x1, y1), key(x2, y2)):
                counts[point] = counts.get(point, 0) + 1
        for part in self.parts:
            for xy in part.pins.values():
                k = key(*xy)
                if k in counts:
                    counts[k] += 1
        for _name, x, y, _a, _s in self.labels:
            k = key(x, y)
            if k in counts:
                counts[k] += 1
        for _name, x, y, _a in self.local_labels:
            k = key(x, y)
            if k in counts:
                counts[k] += 1
        return counts

    def render(self) -> str:
        self.split_at_nodes()
        counts = self.connection_counts()
        junctions = sorted(point for point, count in counts.items() if count >= 3)
        path = f"/{self.file_uuid}"
        used = sorted({p.name for p in self.parts})
        out = [
            "(kicad_sch",
            "\t(version 20231120)",
            '\t(generator "ecu-techgears")',
            '\t(generator_version "8.0")',
            f'\t(uuid "{self.file_uuid}")',
            f'\t(paper "{self.paper}")',
            title_block(self.title),
            "\t(lib_symbols\n" + "\n".join(LIB.embedded(n) for n in used) + "\n\t)",
        ]
        out += [junction(x, y) for x, y in junctions]
        out += [f'\t(no_connect (at {num(x)} {num(y)}) (uuid "{uid()}"))' for x, y in self.noconn]
        for x1, y1, x2, y2 in self.segments:
            out.append(
                f"\t(wire (pts (xy {num(x1)} {num(y1)}) (xy {num(x2)} {num(y2)}))"
                f' (stroke (width 0) (type default)) (uuid "{uid()}"))'
            )
        for x1, y1, x2, y2 in self.rects:
            out.append(
                f"\t(rectangle (start {num(x1)} {num(y1)}) (end {num(x2)} {num(y2)})"
                f' (stroke (width 0.254) (type dash) (color 90 90 90 1)) (fill (type none)) (uuid "{uid()}"))'
            )
        for x1, y1, x2, y2 in self.frames:
            out.append(
                f"\t(rectangle (start {num(x1)} {num(y1)}) (end {num(x2)} {num(y2)})"
                f' (stroke (width 0.5) (type solid) (color 40 70 140 1)) (fill (type none)) (uuid "{uid()}"))'
            )
        out += [text_item(t) for t in self.texts]
        for name, x, y, angle in self.local_labels:
            out.append(
                f'\t(label "{esc(name)}" (at {num(x)} {num(y)} {angle})'
                f' (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))'
            )
        for name, x, y, angle, shape in self.labels:
            justify = "right" if angle in (180, 270) else "left"
            out.append(
                f'\t(global_label "{esc(name)}" (shape {shape}) (at {num(x)} {num(y)} {angle})'
                f" (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {justify}))"
                f' (uuid "{uid()}")\n'
                f'\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {num(x)} {num(y)} 0)'
                " (effects (font (size 1.27 1.27)) (hide yes))))"
            )
        out += [symbol_item(part, path) for part in self.parts]
        out.append('\t(sheet_instances (path "/" (page "1")))')
        out.append(")")
        return "\n".join(out) + "\n"


def on_interior(seg: tuple[float, float, float, float], px: float, py: float) -> bool:
    x1, y1, x2, y2 = seg
    eps = 1e-3
    if abs(x1 - x2) < eps:
        return abs(px - x1) < eps and min(y1, y2) + eps < py < max(y1, y2) - eps
    return abs(py - y1) < eps and min(x1, x2) + eps < px < max(x1, x2) - eps


def junction(x: float, y: float) -> str:
    return f'\t(junction (at {num(x)} {num(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'


def font(size: float, bold: bool = False, color: tuple[int, int, int] | None = None) -> str:
    extra = " (bold yes)" if bold else ""
    if color:
        extra += f" (color {color[0]} {color[1]} {color[2]} 1)"
    return f"(font (size {num(size)} {num(size)}){extra})"


def text_item(t: Text) -> str:
    return (
        f'\t(text "{esc(t.text)}" (exclude_from_sim no) (at {num(t.x)} {num(t.y)} 0)'
        f' (effects {font(t.size, t.bold, t.color)} (justify {t.justify})) (uuid "{uid()}"))'
    )


def title_block(title: str) -> str:
    return (
        "\t(title_block\n"
        f'\t\t(title "{esc(title)}")\n'
        f'\t\t(date "{DATE}")\n'
        f'\t\t(rev "{REV}")\n'
        '\t\t(company "TechGears Inteli: ECU programável do Honda Fit 1.5 EX 2006")\n'
        '\t\t(comment 1 "Ligações: PR #202 e docs/docs/fatos.md (02/12/2026 22:20)")\n'
        '\t\t(comment 2 "Texto em vermelho: A CONFIRMAR no carro ou na peça")\n'
        '\t\t(comment 3 "Gerado por hardware/kicad/ecu-techgears/gerar_esquematico.py")\n'
        "\t)"
    )


def symbol_item(part: Part, path: str) -> str:
    mirror = " (mirror y)" if part.mirror else ""
    bom = "yes" if part.in_bom else "no"
    lines = [
        f'\t(symbol (lib_id "{LIB_NICK}:{part.name}") (at {num(part.x)} {num(part.y)} {part.rot}){mirror} (unit 1)',
        f"\t\t(exclude_from_sim no) (in_bom {bom}) (on_board {bom}) (dnp no)",
        f'\t\t(uuid "{part.uuid}")',
    ]
    angle = 90 if part.rot in (90, 270) else 0
    for name, value, fx, fy, justify, hidden in part.fields:
        just = "" if justify == "center" else f" (justify {justify})"
        hide = " (hide yes)" if hidden else ""
        lines.append(
            f'\t\t(property "{name}" "{esc(value)}" (at {num(fx)} {num(fy)} {angle})'
            f" (effects (font (size 1.27 1.27)){just}{hide}))"
        )
    for extra in ("Footprint", "Datasheet"):
        lines.append(
            f'\t\t(property "{extra}" "" (at {num(part.x)} {num(part.y)} 0)'
            " (effects (font (size 1.27 1.27)) (hide yes)))"
        )
    lines += [f'\t\t(pin "{number}" (uuid "{uid()}"))' for number in LIB.defs[part.name].pins]
    lines.append(f'\t\t(instances (project "{PROJECT}" (path "{path}" (reference "{part.ref}") (unit 1)))))')
    return "\n".join(lines)


# ---------------------------------------------------------------- blocos repetidos


def resistor_h(sh: Sheet, value: str, x: float, y: float, fields: str = "split") -> Part:
    """Resistor deitado com o pino 1 em (x, y) e o pino 2 7,62 mm à direita."""
    return sh.part("R", "R", value, rot=90, anchor=("1", x, y), fields=fields)


def resistor_v(sh: Sheet, value: str, x: float, y: float, fields: str = "right") -> Part:
    """Resistor em pé com o pino 1 em (x, y) e o pino 2 7,62 mm abaixo."""
    return sh.part("R", "R", value, rot=0, anchor=("1", x, y), fields=fields)


def clamp_down(sh: Sheet, name: str, value: str, x: float, y: float, gnd_y: float, fields: str = "right") -> Part:
    """Diodo em pé, catodo em (x, y) e anodo para o GND."""
    diode = sh.part(name, "D", value, rot=270, anchor=("1", x, y), fields=fields)
    sh.wire(diode.p("2"), (x, gnd_y))
    sh.gnd(x, gnd_y)
    return diode


def low_side(sh: Sheet, x0: float, y: float, gpio: str, out: str, fly: str = "+12V_IGP", car_coil: bool = False) -> None:
    """GPIO -> 100 R -> gate do IRLZ44N, pull-down de 10k, dreno na saída e 1N4007 no pico."""
    gnd_y = y + 12.7
    sh.label(gpio, x0, y, "left", "input")
    r_gate = resistor_h(sh, "100", x0 + 7.62, y)
    sh.wire((x0, y), r_gate.p("1"))
    gate = sh.node(x0 + 22.86, y)
    sh.wire(r_gate.p("2"), gate)
    pull = resistor_v(sh, "10k", gate[0], gate[1])
    sh.wire(pull.p("2"), (gate[0], gnd_y))
    sh.gnd(gate[0], gnd_y)
    fet = sh.part("IRLZ44N", "Q", "IRLZ44N", at=(x0 + 38.1, y), fields="right")
    sh.wire(gate, fet.p("1"))
    sh.wire(fet.p("3"), (fet.p("3")[0], gnd_y))
    sh.gnd(fet.p("3")[0], gnd_y)
    drain_top = (fet.p("2")[0], y - 10.16)
    sh.wire(fet.p("2"), drain_top)
    out_end = (x0 + 66.04, y - 10.16)
    node = sh.node(x0 + 50.8, y - 10.16)
    sh.wire(drain_top, node, out_end)
    diode = sh.part("D", "D", "1N4007", rot=270, anchor=("2", node[0], node[1]), fields="left")
    top = (node[0], y - 20.32)
    sh.wire(diode.p("1"), top, (x0 + 55.88, y - 20.32))
    sh.label(fly, x0 + 55.88, y - 20.32, "right", "input")
    if car_coil:
        tap = sh.node(node[0] + 10.16, node[1])
        coil = sh.part("L", "L", "relé do carro", rot=0, anchor=("2", tap[0], tap[1]), fields="none", show_value=False)
        sh.wire(coil.p("2"), (tap[0], coil.p("2")[1]), tap)
        hx = coil.p("1")[0]
        if hx < node[0] - 0.1:
            sh.wire((hx, top[1]), (node[0], top[1]))
        elif hx > x0 + 55.88 + 0.1:
            sh.wire((x0 + 55.88, top[1]), (hx, top[1]))
        sh.node(hx, top[1])
        sh.wire(coil.p("1"), (hx, top[1]))
    sh.label(out, *out_end, "right", "output")


# ---------------------------------------------------------------- folhas


def build_power() -> Sheet:
    sh = Sheet("alimentacao.kicad_sch", "Folha 2: Alimentação e proteção", 2)
    sh.header("12 V pós-chave do Fit (IG1, E9) -> fusível -> diodo série -> 12 V protegido -> dois módulos buck de 5 V")

    y = 55.88
    sh.text(25.4, 33.02, "Entrada 12 V e proteção", 1.5, True)
    sh.label("+12V_IG1", 25.4, y, "left", "input")
    holder = sh.part("Porta_Fusivel", "J", "PF-121-2", anchor=("1", 38.1, y), fields="above")
    sh.wire((25.4, y), holder.p("1"))
    fuse = sh.part("Fuse", "F", "5A", rot=90, anchor=("1", holder.p("2")[0] + 7.62, y), fields="split")
    sh.wire(holder.p("2"), fuse.p("1"))
    d_rev = sh.part("D_Schottky", "D", "1N5822", rot=180, anchor=("2", fuse.p("2")[0] + 12.7, y), fields="split")
    sh.wire(fuse.p("2"), d_rev.p("2"))
    rail = [sh.node(x, y) for x in (101.6, 119.38, 137.16, 154.94, 165.1)]
    sh.wire(d_rev.p("1"), *rail, (172.72, y), (172.72, 43.18))
    sh.label("+12V", 165.1, y, "right", "bidirectional")
    sh.power("+12V", 172.72, 43.18)
    for x in (101.6, 119.38):
        cap = sh.part("C_Polarized", "C", "2200uF 35V", anchor=("1", x, y), fields="right")
        sh.wire(cap.p("2"), (x, y + 12.7))
        sh.gnd(x, y + 12.7)
    tvs = sh.part("D_TVS", "D", "P6KE24CA", rot=270, anchor=("1", 137.16, y), fields="right")
    sh.wire(tvs.p("2"), (137.16, y + 12.7))
    sh.gnd(137.16, y + 12.7)
    sh.power("PWR_FLAG", 154.94, y)

    sh.text(20.32, 76.2, "GND do chicote", 1.27, False, GRAY)
    sh.wire((30.48, 81.28), (30.48, 86.36))
    sh.power("PWR_FLAG", 30.48, 81.28)
    sh.gnd(30.48, 86.36)

    def buck(cy: float, title: str, out_net: str, fused: bool) -> None:
        sh.rect(55.88, cy - 17.78, 210.82, cy + 17.78)
        sh.text(58.42, cy - 15.24, title, 1.27, True, BLUE)
        mod = sh.part("Modulo_Buck", "U", "MakerHero LM2576HV", at=(96.52, cy), fields="above")
        sh.wire(mod.p("1"), (71.12, mod.p("1")[1]), (71.12, cy - 7.62))
        sh.power("+12V", 71.12, cy - 7.62)
        sh.wire(mod.p("2"), (mod.p("2")[0], cy + 12.7))
        sh.gnd(mod.p("2")[0], cy + 12.7)
        out = mod.p("3")
        if fused:
            holder = sh.part("Porta_Fusivel", "J", "6x30 rabicho", anchor=("1", out[0] + 12.7, out[1]), fields="above")
            sh.wire(out, holder.p("1"))
            fz = sh.part("Fuse", "F", "0.5A", rot=90, anchor=("1", holder.p("2")[0] + 7.62, out[1]), fields="split")
            sh.wire(holder.p("2"), fz.p("1"))
            end = (fz.p("2")[0] + 7.62, out[1])
            sh.wire(fz.p("2"), end)
            sh.label(out_net, *end, "right", "output")
            sense_at = sh.mark()
            div = sh.node(end[0], end[1] + 7.62)
            sh.wire(end, div)
            rtop = resistor_v(sh, "10k", div[0], div[1] + 2.54, fields="left")
            sh.wire(div, rtop.p("1"))
            mid = sh.node(div[0], rtop.p("2")[1])
            rbot = resistor_v(sh, "10k", mid[0], mid[1], fields="left")
            sh.wire(mid, rbot.p("1"))
            sh.wire(rbot.p("2"), (mid[0], mid[1] + 15.24))
            sh.gnd(mid[0], mid[1] + 15.24)
            zx = mid[0] + 10.16
            sh.node(zx, mid[1])
            clamp_down(sh, "D_Zener", "1N4728", zx, mid[1], mid[1] + 15.24, fields="right")
            adc = (mid[0] + 17.78, mid[1])
            sh.wire(mid, (zx, mid[1]), adc)
            sh.label("SENS_5V_ADC", *adc, "right", "output")
            sh.add_block("divisor", sense_at)
            sh.sense_tap = end
        else:
            flag = sh.node(out[0] + 12.7, out[1])
            sh.wire(out, flag, (out[0] + 22.86, out[1]), (out[0] + 22.86, cy - 7.62))
            sh.power("PWR_FLAG", flag[0], flag[1])
            sh.power("+5V", out[0] + 22.86, cy - 7.62)

    buck(114.3, "Módulo pronto: L, diodo e capacitor vêm na placa. Saída +5V (DevKit e 74HCT244)", "+5V", False)
    buck(165.1, "Segundo módulo, só MAP e TPS. Porta 6x30 + fusível 0,5 A. Divisor lê o 5 V no ADC", "+5V_SENS", True)
    rt = sh.part("Controlador_RT", "U", "RT LSU 4.9", at=(96.52, 228.6), fields="above")
    sh.rect(55.88, 210.82, 175.26, 248.92)
    sh.text(58.42, 213.36, "Controlador wideband dentro da caixa. O 12 V é o da régua protegida.", 1.27, True, BLUE)
    sh.wire(rt.p("1"), (71.12, rt.p("1")[1]), (71.12, 215.9))
    sh.power("+12V", 71.12, 215.9)
    sh.wire(rt.p("2"), (rt.p("2")[0], 243.84))
    sh.label("GND_WB", rt.p("2")[0], 243.84, "down", "bidirectional")
    sh.wire(rt.p("3"), (rt.p("3")[0] + 12.7, rt.p("3")[1]))
    sh.label("WB_SIG", rt.p("3")[0] + 12.7, rt.p("3")[1], "right", "output")
    sh.confirm(185.42, 218.44, "se o módulo MakerHero for a versão ajustável,\nregular 5,0 V antes de ligar.\nGPIO da leitura do +5V_SENS: 35 (ADC2),\nsó livre se a placa for N8R2.")

    notes = (
        "Como funciona\n"
        "- Porta-fusível PF-121-2 (5 A) protege a régua; 1N5822 em série bloqueia bateria invertida.\n"
        "- P6KE24CA (TVS bidirecional) corta pico de load dump.\n"
        "- Dois capacitores de 2200 uF 35 V seguram a queda de tensão na partida.\n"
        "- Dois módulos MakerHero LM2576HV: +5V (DevKit e 74HCT244) e +5V_SENS\n"
        "  (MAP e TPS), este com porta 6x30 de rabicho e fusível de 0,5 A.\n"
        "- O divisor 10k/10k com zener leva +5V_SENS ao GPIO35 (ADC2, A CONFIRMAR).\n"
        "- O controlador wideband RT usa o +12V protegido e o GND próprio GND_WB.\n"
        "- Bico, bobina e IACV pegam 12 V dos fusíveis e relés do próprio carro.\n"
        "\n"
        "Correntes previstas (fatos.md, 29/11/2026)\n"
        "- ESP + reguladores < 1 A; solenoide do VTEC ~1 A em 14 V.\n"
        "- Total ~2 A: o fusível de 5 A tem folga."
    )
    sh.text(218.44, 38.1, notes, 1.27, park=True)
    return sh


ESP_USED_J1 = {
    4: ("CLT_IN", "input"), 5: ("IAT_IN", "input"), 6: ("WB_IN", "input"), 7: ("CKP_IN", "input"),
    8: ("IACV_GPIO", "output"), 9: ("NEP_GPIO", "output"), 10: ("PUMP_GPIO", "output"),
    11: ("VTEC_GPIO", "output"), 12: ("CMP_IN", "input"),
    15: ("INJ1_GPIO", "output"), 16: ("INJ2_GPIO", "output"), 17: ("INJ3_GPIO", "output"),
    18: ("INJ4_GPIO", "output"), 19: ("IGN1_GPIO", "output"), 20: ("IGN2_GPIO", "output"),
}
ESP_FREE_J1 = {3: "RST (botão EN da placa)", 13: "GPIO3: strapping (JTAG)", 14: "GPIO46: strapping (boot)"}
ESP_USED_J3 = {
    4: ("MAP_IN", "input"), 5: ("TPS_IN", "input"), 6: ("UART_RX", "input"), 7: ("UART_TX", "output"),
    8: ("FAN_GPIO", "output"), 10: ("OE_COILS", "output"), 13: ("SENS_5V_ADC", "input"),
    17: ("IGN4_GPIO", "output"),
    18: ("IGN3_GPIO", "output"),
}
ESP_FREE_J3 = {
    2: "UART0 TX: gravação e log", 3: "UART0 RX: gravação e log", 9: "GPIO39: livre (só saída lenta)",
    11: "GPIO37: livre se N8R2", 12: "GPIO36: livre se N8R2",
    14: "GPIO0: strapping (boot)", 15: "GPIO45: strapping (VDD_SPI)", 16: "GPIO48: reserva do /OE",
    19: "GPIO20: USB D+", 20: "GPIO19: USB D-",
}


def build_mcu() -> Sheet:
    sh = Sheet("esp32-s3.kicad_sch", "Folha 3: ESP32-S3 DevKitC-1 N8R2 (ESP do motor)", 3)
    sh.header("Headers J1 e J3 na ordem física da placa. Cada GPIO usado leva o nome da net; os livres levam X e o motivo")
    cx, cy = 182.88, 134.62
    esp = sh.part("ESP32-S3-DevKitC-1", "U", "ESP32-S3-DevKitC-1 N8R2", at=(cx, cy), fields="none")
    esp.fields = [
        ("Reference", esp.ref, cx, esp.body[1] - 3.81, "center", False),
        ("Value", "ESP32-S3-DevKitC-1 N8R2", cx, esp.body[1] - 1.524, "center", False),
    ]
    stub = 7.62
    for index in range(1, 23):
        px, py = esp.p(f"J1.{index}")
        if index in ESP_USED_J1:
            net, shape = ESP_USED_J1[index]
            sh.wire((px, py), (px - stub, py))
            sh.label(net, px - stub, py, "left", shape)
        elif index in ESP_FREE_J1:
            sh.nc(px, py)
            sh.text(px - 2.54, py, ESP_FREE_J1[index], 1.27, False, GRAY, "right")
    for index in range(1, 23):
        px, py = esp.p(f"J3.{index}")
        if index in ESP_USED_J3:
            net, shape = ESP_USED_J3[index]
            sh.wire((px, py), (px + stub, py))
            sh.label(net, px + stub, py, "right", shape)
        elif index in ESP_FREE_J3:
            sh.nc(px, py)
            sh.text(px + 2.54, py, ESP_FREE_J3[index], 1.27, False, GRAY, "left")
    p1, p2 = esp.p("J1.1"), esp.p("J1.2")
    bx = p1[0] - 5.08
    n1 = sh.node(bx, p1[1])
    sh.wire(p2, (bx, p2[1]), n1)
    sh.wire(p1, n1, (bx, p1[1] - 7.62))
    sh.power("+3V3", bx, p1[1] - 7.62)
    p21, p22 = esp.p("J1.21"), esp.p("J1.22")
    sh.wire(p21, (p21[0] - 30.48, p21[1]), (p21[0] - 30.48, p21[1] - 7.62))
    sh.power("+5V", p21[0] - 30.48, p21[1] - 7.62)
    sh.wire(p22, (p22[0] - 5.08, p22[1]), (p22[0] - 5.08, p22[1] + 7.62))
    sh.gnd(p22[0] - 5.08, p22[1] + 7.62)
    g1 = esp.p("J3.1")
    sh.wire(g1, (g1[0] + 7.62, g1[1]))
    sh.gnd(g1[0] + 7.62, g1[1], rot=90)
    g21, g22 = esp.p("J3.21"), esp.p("J3.22")
    n22 = sh.node(g22[0] + 5.08, g22[1])
    sh.wire(g21, (g21[0] + 5.08, g21[1]), n22)
    sh.wire(g22, n22, (n22[0], n22[1] + 7.62))
    sh.gnd(n22[0], n22[1] + 7.62)

    led = sh.part("LED", "#D", "LED RGB da placa", at=(snap(cx + 48.26), snap(esp.body[3] + 16)), fields="above")
    for number in led.pins:
        sh.nc(*led.p(number))
    sh.text(cx + 58.42, esp.body[3] + 20, "LED RGB no GPIO38 (DevKit v1.1).\nA CONFIRMAR → /OE passa para o GPIO48.", 1.27, True, RED)
    notes = (
        "Mapa de 23 GPIO (pinout-s3-n8r2.md, 02/12/2026 22:20)\n"
        "- Analógicas, todas no ADC1: MAP 1, TPS 2, CLT 4, IAT 5, WB 6.\n"
        "- CKP 7 e CMP 8 (captura MCPWM ou interrupção).\n"
        "- Bicos 9 a 12. Bobinas 13, 14, 21 e 47. /OE das bobinas 38.\n"
        "- IACV 15 (PWM), NEP 16, bomba 17, VTEC 18, ventoinha 40.\n"
        "- UART1 da tela: TX 41 e RX 42. Só TX, RX e GND, em 3,3 V.\n"
        "\n"
        "Regras do pino\n"
        "- O GPIO trabalha em 3,3 V; o ADC só é preciso até ~2,8 V.\n"
        "- Glitch no boot: 1 a 17 baixo (desligado), 18 alto por 60 us,\n"
        "  por isso o 18 vai no relé do VTEC e não em bico ou bobina.\n"
        "- Todo gate e toda entrada do 74HCT244 têm pull-down de 10k\n"
        "  nas regiões das saídas.\n"
        "- A placa recebe +5V do buck U201 e gera o próprio 3,3 V."
    )
    sh.text(274.32, 38.1, notes, 1.27, park=True)
    sh.confirm(274.32, 99.06, "a placa comprada é clone. Ler N8R2 na lata do módulo;\nse vier R8 (PSRAM octal), 35 a 37 deixam de ser livres\n(o mapa não usa esses pinos).")
    sh.confirm(274.32, 114.3, "numeração J1/J3 do user guide DevKitC-1 v1.1;\nconferir na placa recebida.")
    return sh


def build_analog() -> Sheet:
    sh = Sheet("analogicas.kicad_sch", "Folha 4: Entradas analógicas", 4)
    sh.header("Sensores de 0 a 5 V passam por divisor; termistores levam pull-up em 3,3 V. Zener de 3,3 V em todo nó do ADC")
    channels = [
        ("MAP_SIG", "MAP_IN", False, "MAP, 0 a 5 V. GPIO1 (ADC1_CH0).", "pino Honda do sinal do MAP\n(A19 na tabela do manual)."),
        ("TPS_SIG", "TPS_IN", False, "TPS, 0 a 5 V. GPIO2 (ADC1_CH1).", "pino Honda do sinal do TPS\n(A15 na tabela do manual)."),
        ("WB_SIG", "WB_IN", False, "Wideband 0 a 5 V do kit RT LSU 4.9.\nNão passa pelo plugue Honda. GPIO6 (ADC1_CH5).", None),
        ("CLT_IN", "CLT_IN", True, "CLT, termistor ECT no B8. GPIO4 (ADC1_CH3).\nO mesmo nó vai ao conector e ao GPIO.", None),
        ("IAT_IN", "IAT_IN", True, "IAT, termistor no B17. GPIO5 (ADC1_CH4).\nO mesmo nó vai ao conector e ao GPIO.", None),
    ]
    x_in, x_r, x_node, x_z, x_out = 50.8, 60.96, 83.82, 99.06, 121.92
    for index, (sig, adc, thermistor, caption, unsure) in enumerate(channels):
        y = 50.8 + index * 40.64
        gnd_y = y + 12.7
        sh.label(sig, x_in, y, "left", "input")
        node = sh.node(x_node, y)
        if thermistor:
            sh.wire((x_in, y), node)
            pull = sh.part("R", "R", "10k", rot=0, anchor=("2", node[0], node[1]), fields="right")
            sh.wire(pull.p("1"), (node[0], y - 10.16))
            sh.power("+3V3", node[0], y - 10.16)
        else:
            series = resistor_h(sh, "10k", x_r, y)
            sh.wire((x_in, y), series.p("1"))
            sh.wire(series.p("2"), node)
            shunt = resistor_v(sh, "10k", node[0], node[1])
            sh.wire(shunt.p("2"), (node[0], gnd_y))
            sh.gnd(node[0], gnd_y)
        zn = sh.node(x_z, y)
        sh.wire(node, zn, (x_out, y))
        clamp_down(sh, "D_Zener", "1N4728", zn[0], zn[1], gnd_y)
        sh.label(adc, x_out, y, "right", "output")
        sh.text(152.4, y - 2.54, caption, 1.27)
        if unsure:
            sh.confirm(152.4, y + 3.81, unsure)
    notes = (
        "Como funciona\n"
        "- MAP, TPS e wideband: 10k em série e 10k para o GND.\n"
        "  5 V no sensor viram 2,5 V no ADC, abaixo do teto de ~2,8 V do ADC1.\n"
        "- CLT e IAT: o termistor fica no carro; o pull-up de 10k vai em 3,3 V\n"
        "  e não há segundo divisor (fatos.md, 25/11/2026).\n"
        "- O zener 1N4728 (3,3 V) segura pico acima de 3,3 V no pino.\n"
        "- MAP e TPS são alimentados por +5V_SENS (alimentação) e voltam\n"
        "  pelas massas SG1 e SG2 (conectores)."
    )
    sh.text(254.0, 38.1, notes, 1.27, park=True)
    return sh


def build_ckp() -> Sheet:
    sh = Sheet("ckp-cmp.kicad_sch", "Folha 5: CKP e CMP (giro e fase)", 5)
    sh.header("Sensores Hall de 3 fios, saída em coletor aberto: pull-up em 3,3 V, zener e filtro RC antes do GPIO")
    for y, sig, adc, caption in (
        (66.04, "CKP_SIG", "CKP_IN", "CKP (virabrequim): A7, fio azul. GPIO7.\nConector 3P do sensor: 1 = 12 V (IGP), 2 = sinal, 3 = massa."),
        (132.08, "CMP_SIG", "CMP_IN", "CMP/TDC (comando): A26, fio verde. GPIO8.\nConector 3P do sensor: 1 = sinal, 2 = massa, 3 = 12 V (IGP)."),
    ):
        gnd_y = y + 12.7
        sh.label(sig, 50.8, y, "left", "input")
        series = resistor_h(sh, "1k", 60.96, y)
        sh.wire((50.8, y), series.p("1"))
        node = sh.node(83.82, y)
        sh.wire(series.p("2"), node)
        pull = sh.part("R", "R", "10k", rot=0, anchor=("2", node[0], node[1]), fields="right")
        sh.wire(pull.p("1"), (node[0], y - 10.16))
        sh.power("+3V3", node[0], y - 10.16)
        zn = sh.node(99.06, y)
        cn = sh.node(116.84, y)
        sh.wire(node, zn, cn, (137.16, y))
        clamp_down(sh, "D_Zener", "1N4728", zn[0], zn[1], gnd_y)
        cap = sh.part("C", "C", "10nF", anchor=("1", cn[0], cn[1]), fields="right")
        sh.wire(cap.p("2"), (cn[0], gnd_y))
        sh.gnd(cn[0], gnd_y)
        sh.label(adc, 137.16, y, "right", "output")
        sh.text(167.64, y - 2.54, caption, 1.27)
        sh.confirm(167.64, y + 5.08, "filtro de 1k e 10 nF (corte ~16 kHz) e a\namplitude do pulso com o sensor ligado.")
    notes = (
        "Como funciona\n"
        "- A central Honda põe um pull-up de 5 V no A7 e no A26. A nossa põe\n"
        "  10k em 3,3 V, para o pino do ESP nunca ver 5 V.\n"
        "- 1k em série e zener de 3,3 V protegem o GPIO; 10 nF filtra ruído.\n"
        "- Os 12 V do sensor vêm do relé principal 1 do carro (IGP), não daqui.\n"
        "- Não entra condicionador VR (MAX9926): os sensores são Hall de 3 fios.\n"
        "- Roda fônica: 12+1 no firmware, fácil de trocar (fatos.md, 29/11)."
    )
    sh.text(254.0, 38.1, notes, 1.27, park=True)
    return sh


def build_injectors() -> Sheet:
    sh = Sheet("bicos.kicad_sch", "Folha 6: Injeção (4 bicos)", 6)
    sh.header("Quatro canais iguais: GPIO -> 100 R -> IRLZ44N em low-side. Pull-down de 10k no gate e 1N4007 contra o pico do bico")
    for index in range(4):
        y = 63.5 + index * 48.26
        low_side(sh, 50.8, y, f"INJ{index + 1}_GPIO", f"INJ{index + 1}")
        sh.text(152.4, y - 12.7, f"Bico {index + 1}: GPIO{9 + index}", 1.27, True)
        sh.confirm(152.4, y - 8.89, f"pino Honda do bico {index + 1} (B{5 - index} na tabela do manual).")
    notes = (
        "Como funciona\n"
        "- O GPIO liga o MOSFET; o MOSFET aterra o bico, que já recebe\n"
        "  12 V (+12V_IGP) do relé principal 1 do carro.\n"
        "- 100 R limita a corrente do gate; 10k segura o gate em 0 V\n"
        "  enquanto o ESP liga (o bico não abre no boot).\n"
        "- O 1N4007 devolve o pico do bico ao +12V_IGP.\n"
        "- Bico Honda de alta impedância, 10 a 13 Ohm (manual): ~1 A.\n"
        "- O IRLZ44N tem Rds(on) especificado em 4 a 5 V; em 3,3 V\n"
        "  serve para ~1 A, mas medir o aquecimento na mesa."
    )
    sh.text(254.0, 38.1, notes, 1.27, park=True)
    sh.confirm(254.0, 96.52, "ohms do bico no carro (manual: 10 a 13 Ohm).")
    return sh


def build_coils() -> Sheet:
    sh = Sheet("bobinas.kicad_sch", "Folha 7: Ignição (4 bobinas com ignitor)", 7)
    sh.header("74HCT244 converte 3,3 V em pulso de 5 V. /OE no GPIO 38 com pull-up: as bobinas nascem desligadas")
    cx, cy = 213.36, 139.7
    ic = sh.part("74HCT244", "U", "74HCT244", at=(cx, cy), fields="none")
    vcc = ic.p("20")
    ic.fields = [
        ("Reference", ic.ref, vcc[0] + 2.54, ic.body[1] - 3.81, "left", False),
        ("Value", "74HCT244", vcc[0] + 2.54, ic.body[1] - 1.524, "left", False),
    ]
    vcc_node = sh.node(vcc[0] + 7.62, vcc[1])
    sh.wire(vcc, vcc_node, (vcc_node[0], vcc[1] - 5.08))
    sh.power("+5V", vcc_node[0], vcc[1] - 5.08)
    top = (vcc_node[0], vcc[1] - 5.08)
    cap = sh.part("C", "C", "100nF", anchor=("1", vcc_node[0] - 17.78, top[1]), fields="none", show_ref=False, show_value=False)
    sh.wire(top, cap.p("1"))
    cap.fields = [
        ("Reference", cap.ref, top[0] + 1.27, top[1] - 9.0, "left", False),
        ("Value", "100nF", top[0] + 1.27, top[1] - 6.6, "left", False),
    ]
    sh.wire(cap.p("2"), (cap.p("2")[0], cap.p("2")[1] + 5.08))
    sh.gnd(cap.p("2")[0], cap.p("2")[1] + 5.08)
    gnd = ic.p("10")
    sh.wire(gnd, (gnd[0], gnd[1] + 5.08))
    sh.gnd(gnd[0], gnd[1] + 5.08)

    inputs = ("2", "4", "6", "8")
    outputs = ("18", "16", "14", "12")
    for index in range(4):
        row = 50.8 + index * 17.78
        pin = ic.p(inputs[index])
        bend = 195.58 - index * 5.08
        sh.label(f"IGN{index + 1}_GPIO", 132.08, row, "left", "input")
        node = sh.node(154.94, row)
        sh.wire((132.08, row), node, (bend, row), (bend, pin[1]), pin)
        pull = resistor_v(sh, "10k", node[0], node[1])
        sh.wire(pull.p("2"), (node[0], row + 10.16))
        sh.gnd(node[0], row + 10.16)
        out = ic.p(outputs[index])
        orow = 104.14 + index * 7.62
        obend = 231.14 + index * 5.08
        sh.wire(out, (obend, out[1]), (obend, orow), (264.16, orow))
        sh.label(f"IGN{index + 1}", 264.16, orow, "right", "output")
    sh.text(110.49, 40.64, "Entradas: uma por GPIO, cada uma com pull-down de 10k", 1.27, True)
    a_pins = [ic.p(n) for n in ("17", "15", "13", "11")]
    bus_x = 198.12
    for index, (px, py) in enumerate(a_pins):
        if 0 < index < 3:
            sh.node(bus_x, py)
        sh.wire((px, py), (bus_x, py))
    sh.wire((bus_x, a_pins[0][1]), (bus_x, a_pins[-1][1]))
    sh.gnd(bus_x, a_pins[-1][1])
    for number in ("3", "5", "7", "9"):
        sh.nc(*ic.p(number))
    oe2 = ic.p("19")
    sh.wire(oe2, (195.58, oe2[1]), (195.58, oe2[1] + 7.62), (187.96, oe2[1] + 7.62))
    sh.power("+5V", 187.96, oe2[1] + 7.62)
    sh.text(149.86, 170.18, "Metade B sem uso: entradas no GND,\n/2OE em +5V, saídas 2Y sem ligação.", 1.27, False, GRAY)
    oe1 = ic.p("1")
    pnode = sh.node(172.72, oe1[1])
    sh.wire(oe1, pnode, (147.32, oe1[1]))
    pull = sh.part("R", "R", "10k", rot=0, anchor=("2", pnode[0], pnode[1]), fields="left")
    sh.wire(pull.p("1"), (pnode[0], pull.p("1")[1] - 2.54))
    sh.power("+5V", pnode[0], pull.p("1")[1] - 2.54)
    sh.label("OE_COILS", 147.32, oe1[1], "left", "input")

    notes = (
        "Como funciona\n"
        "- 74HCT244 (não 74HC244): enxerga 3,3 V como nível alto e entrega\n"
        "  pulso de 5 V ao ignitor dentro de cada bobina, como a FuelTech.\n"
        "- /1OE é a chave geral das quatro bobinas. O pull-up de 10k deixa\n"
        "  as saídas em alta impedância no boot; o firmware só baixa o\n"
        "  GPIO 38 depois de sincronizar o giro (02/12/2026 22:20).\n"
        "- Os pull-downs nas entradas seguram cada canal em 0 V quando o\n"
        "  /OE for habilitado antes do firmware assumir os pinos.\n"
        "- IGN1 a IGN4 vão aos pinos A30, A29, A28 e A27 (IGPLS1 a 4).\n"
        "  Ordem de ignição 1-3-4-2.\n"
        "- O 12 V e a massa da bobina vêm do carro (fusível 24 e G101).\n"
        "- C 100 nF entre VCC e GND do 74HCT244, junto ao CI.\n"
        "  (não está na lista de compras)."
    )
    sh.text(284.48, 38.1, notes, 1.27, park=True)
    sh.confirm(284.48, 106.68, "tensão do pulso que a bobina aceita\n(o manual Honda não imprime; 5 V é o padrão FuelTech).")
    return sh


def build_relays() -> Sheet:
    sh = Sheet("reles.kicad_sch", "Folha 8: Relés e saídas auxiliares", 8)
    sh.header("Relé principal (MRLY), bomba, ventoinha, IACV, conta-giros (NEP) e VTEC")

    def caption(x: float, y: float, title: str, body: str, unsure: str | None = None) -> None:
        sh.text(x, y, title, 1.27, True)
        sh.text(x, y + 2.54, body, 1.27)
        if unsure:
            sh.confirm(x, y + 2.54 + 2.54 * (body.count("\n") + 1), unsure)

    x0, y = 45.72, 68.58
    sh.label("+12V_IG1", x0, y, "left", "input")
    rb = resistor_h(sh, "1k", x0 + 7.62, y)
    sh.wire((x0, y), rb.p("1"))
    q = sh.part("Q_NPN_BCE", "Q", "NPN", at=(x0 + 33.02, y), fields="right")
    sh.wire(rb.p("2"), q.p("1"))
    sh.wire(q.p("3"), (q.p("3")[0], y + 12.7))
    sh.gnd(q.p("3")[0], y + 12.7)
    col = sh.node(q.p("2")[0], y - 10.16)
    out = sh.node(x0 + 76.2, y - 10.16)
    sh.wire(q.p("2"), col, out)
    sh.label("MRLY", out[0], out[1], "right", "output")
    coil = sh.part("L", "L", "relé do carro", rot=0, anchor=("2", col[0] + 12.7, col[1]), fields="none", show_value=False)
    fly = sh.part("D", "D", "1N4007", rot=270, anchor=("2", col[0] + 22.86, col[1]), fields="right")
    sh.node(coil.p("2")[0], col[1])
    sh.node(fly.p("2")[0], col[1])
    top_y = min(coil.p("1")[1], fly.p("1")[1]) - 2.54
    for pin in (coil.p("1"), fly.p("1")):
        sh.wire(pin, (pin[0], top_y))
    reach = max(coil.p("1")[0], fly.p("1")[0], x0 + 55.88)
    sh.wire((min(coil.p("1")[0], fly.p("1")[0]), top_y), (reach, top_y))
    sh.label("+12V_IG1", reach, top_y, "right", "input")
    caption(x0 - 20.32, y + 20.32, "Relé principal 1: MRLY (E7)",
            "Aterra a bobina do relé principal 1 assim que a chave liga.\nNão usa GPIO: o relé alimenta bicos, IACV e sensores.",
            "tipo do transistor e valor de 1k.")

    slots = [
        (45.72, 137.16, "PUMP_GPIO", "PUMP", "Bomba: FPR (E10)", "GPIO17. Aterra o relé 2 do carro. Prime de 2 s ao ligar.", None, True),
        (45.72, 205.74, "FAN_GPIO", "FAN", "Ventoinha: FANC (B6)", "GPIO40. Aterra o relé da ventoinha do carro.\nObrigatória desde o primeiro teste.", None, True),
        (233.68, 68.58, "IACV_GPIO", "IACV", "Marcha lenta: IACV (A12)", "GPIO15, PWM. Válvula de 3 fios (12 V do relé 1).", "frequência do PWM.", False),
        (233.68, 137.16, "NEP_GPIO", "NEP", "Conta-giros e direção elétrica: NEP (E26)", "GPIO16. Fio azul, vai ao painel (C9) e à EPS.", "pulsos por volta (Honda costuma usar 2) e\nse falta pull-up de 12 V no painel.", False),
    ]
    for x0, y, gpio, out, title, body, unsure, coil in slots:
        low_side(sh, x0, y, gpio, out, car_coil=coil)
        caption(x0 - 20.32, y + 20.32, title, body, unsure)

    x0, y = 233.68, 215.9
    sh.label("VTEC_GPIO", x0, y, "left", "input")
    rg = resistor_h(sh, "100", x0 + 7.62, y)
    sh.wire((x0, y), rg.p("1"))
    gate = sh.node(x0 + 22.86, y)
    sh.wire(rg.p("2"), gate)
    pd = resistor_v(sh, "10k", gate[0], gate[1])
    sh.wire(pd.p("2"), (gate[0], y + 12.7))
    sh.gnd(gate[0], y + 12.7)
    fet = sh.part("IRLZ44N", "Q", "IRLZ44N", at=(x0 + 38.1, y), fields="right")
    sh.wire(gate, fet.p("1"))
    sh.wire(fet.p("3"), (fet.p("3")[0], y + 12.7))
    sh.gnd(fet.p("3")[0], y + 12.7)
    dx = fet.p("2")[0]
    relay = sh.part("Relay_SPDT", "K", "JD1914", anchor=("A2", dx, y - 15.24), fields="right")
    a2 = sh.node(*relay.p("A2"))
    sh.wire(fet.p("2"), a2)
    fly = sh.part("D", "D", "1N4007", rot=270, anchor=("2", dx - 10.16, a2[1]), fields="left")
    sh.wire(a2, fly.p("2"))
    a1 = relay.p("A1")
    ctop = sh.node(dx, a1[1] - 5.08)
    sh.wire(fly.p("1"), (dx - 10.16, ctop[1]), ctop)
    sh.wire(a1, ctop, (dx, ctop[1] - 5.08))
    sh.power("+12V", dx, ctop[1] - 5.08)
    com = relay.p("11")
    sh.wire(com, (com[0], com[1] + 5.08), (com[0] + 20.32, com[1] + 5.08), (com[0] + 20.32, com[1] - 2.54))
    sh.power("+12V", com[0] + 20.32, com[1] - 2.54)
    no = relay.p("14")
    sh.wire(no, (no[0], no[1] - 7.62), (x0 + 86.36, no[1] - 7.62))
    sh.label("VTEC", x0 + 86.36, no[1] - 7.62, "right", "output")
    sock = sh.part("Conn_01x05", "J", "soquete Faston 6,3 mm", at=(x0 + 132.08, y - 15.24))
    for index, (pin_name, net) in enumerate(
        (("A1", "+12V"), ("A2", "RLY_86"), ("11", "+12V"), ("14", "VTEC"), ("12", "RLY_87A")), start=1
    ):
        sp = sock.p(str(index))
        sh.wire(sp, (sp[0] - 2.54, sp[1]))
        sh.label(net, sp[0] - 2.54, sp[1], "left")
        if pin_name == "12":
            sh.label(net, *relay.p(pin_name), "left")
        elif pin_name == "A2":
            tap = (a2[0], (fet.p("2")[1] + a2[1]) / 2)
            sh.node(*tap)
            sh.label(net, *tap, "left")
    sh.text(x0 + 145, y + 5.08, "Soquete Faston 6,3 mm.\n87a (NC) sem uso.", 1.27, False, GRAY)
    caption(x0 - 20.32, y + 20.32, "VTEC: VTS (B15), high-side",
            "GPIO18. O relé JD1914 manda +12V protegido ao solenoide\n(14 a 30 Ohm, ~1 A). NC (pino 12) sem uso.")

    sh.text(45.72, 30.48, "As saídas low-side (bomba, ventoinha, IACV e NEP) repetem o canal do bico:\n100 R no gate, 10k de pull-down, IRLZ44N e 1N4007 para o +12V_IGP.", 1.27, False, GRAY, park=True)
    return sh


def build_connectors() -> Sheet:
    sh = Sheet("conectores.kicad_sch", "Folha 9: Conectores do chicote", 9)
    sh.header("Cada fio cortado do plugue Honda (A, B, E) chega à caixa por um engate. À esquerda: pino Honda, nome e cor; à direita: a net")

    def group(x: float, y: float, title: str, rows: list[tuple[str, str]]) -> None:
        start = sh.mark()
        count = len(rows)
        top_offset = {1: 0, 2: 0, 3: -2.54, 4: -2.54, 5: -5.08}[count]
        conn = sh.part(f"Conn_01x0{count}", "J", title, at=(x, y - top_offset), mirror=True, fields="none")
        conn.fields = [
            ("Reference", conn.ref, x + 1.27, conn.body[1] - 1.27, "left", False),
            ("Value", "engate JAVORINE macho/fêmea", x, conn.body[1] - 3.81, "left", True),
        ]
        sh.center_fields(conn)
        sh.text(x - 33.02, conn.body[1] - 5.08, title, 1.27, True)
        for index, (honda, net) in enumerate(rows, start=1):
            px, py = conn.p(str(index))
            color = RED if "CONFIRMAR" in honda else None
            sh.text(x - 2.54, py, honda, 1.27, False, color, "right")
            if net == "GND":
                sh.wire((px, py), (px + 5.08, py))
                sh.gnd(px + 5.08, py, rot=90)
            else:
                sh.wire((px, py), (px + 7.62, py))
                sh.label(net, px + 7.62, py, "right", "bidirectional")
        sh.add_block(title, start)

    col1, col2, col3 = 81.28, 213.36, 345.44
    group(col1, 43.18, "Alimentação da caixa", [
        ("E9 · IG1 · 12 V pós-chave", "+12V_IG1"),
        ("E7 · MRLY · relé principal 1", "MRLY"),
        ("IGP1/IGP2 · pino A CONFIRMAR", "+12V_IGP"),
    ])
    group(col1, 68.58, "Massas da central", [
        ("A5 · PG1 · potência", "PG"),
        ("A4 · PG2 · potência", "PG"),
        ("A24 · LG1 · lógica", "LG"),
        ("A23 · LG2 · lógica", "LG"),
    ])
    group(col1, 99.06, "Tela Waveshare (UART 3,3 V)", [
        ("RX da tela", "UART_TX"),
        ("TX da tela", "UART_RX"),
        ("GND da tela", "GND"),
    ])
    group(col1, 127.0, "Wideband RT LSU 4.9 (fora do plugue)", [
        ("12 V da régua protegida", "+12V"),
        ("saída 0 a 5 V do kit", "WB_SIG"),
        ("GND próprio do controlador", "GND_WB"),
    ])
    group(col2, 43.18, "MAP", [
        ("A19 · MAP · A CONFIRMAR", "MAP_SIG"),
        ("A21 · VCC1 · 5 V", "+5V_SENS"),
        ("A11 · SG1 · massa de sensor", "SG"),
    ])
    group(col2, 68.58, "TPS", [
        ("A15 · TPS · A CONFIRMAR", "TPS_SIG"),
        ("A20 · VCC2 · 5 V", "+5V_SENS"),
        ("A10 · SG2 · massa de sensor", "SG"),
    ])
    group(col2, 93.98, "CLT (temperatura do líquido)", [
        ("B8 · ECT", "CLT_IN"),
        ("retorno · pino A CONFIRMAR", "SG"),
    ])
    group(col2, 114.3, "IAT (temperatura do ar)", [
        ("B17 · IAT", "IAT_IN"),
        ("retorno SG2? · A CONFIRMAR", "SG"),
    ])
    group(col2, 139.7, "CKP (giro, 3 fios)", [
        ("pino 1 · 12 V IGP", "+12V_IGP"),
        ("A7 · sinal · azul", "CKP_SIG"),
        ("pino 3 · massa G101", "PG"),
    ])
    group(col2, 167.64, "CMP/TDC (fase, 3 fios)", [
        ("A26 · sinal · verde", "CMP_SIG"),
        ("pino 2 · massa G101", "PG"),
        ("pino 3 · 12 V IGP", "+12V_IGP"),
    ])
    group(col3, 43.18, "Bicos (low-side)", [
        ("B5 · INJ1 · A CONFIRMAR", "INJ1"),
        ("B4 · INJ2 · A CONFIRMAR", "INJ2"),
        ("B3 · INJ3 · A CONFIRMAR", "INJ3"),
        ("B2 · INJ4 · A CONFIRMAR", "INJ4"),
    ])
    group(col3, 76.2, "Bobinas (IGPLS, pulso 5 V)", [
        ("A30 · IGPLS1 · branco", "IGN1"),
        ("A29 · IGPLS2 · branco/verde", "IGN2"),
        ("A28 · IGPLS3 · branco/preto", "IGN3"),
        ("A27 · IGPLS4 · branco/azul", "IGN4"),
    ])
    group(col3, 109.22, "Relés e saídas auxiliares", [
        ("E10 · FPR · bomba", "PUMP"),
        ("B6 · FANC · ventoinha", "FAN"),
        ("A12 · IACV", "IACV"),
        ("E26 · NEP · azul", "NEP"),
        ("B15 · VTS · verde/amarelo", "VTEC"),
    ])
    notes = (
        "Como ler\n"
        "- Os nomes à direita (MAP_SIG, INJ1, IGN1...) são os mesmos das outras regiões.\n"
        "- Plano de 01/12/2026: cortar ~30 fios do chicote e emendar com engate (kit JAVORINE),\n"
        "  com a bateria desconectada, conferindo cor e continuidade, um fio por vez.\n"
        "- A tela leva só TX, RX e GND, em 3,3 V. Nunca 12 V nem sinal de motor na S3.\n"
        "- O 12 V e a massa de bicos, bobinas, IACV, CKP e CMP vêm do chicote do carro;\n"
        "  pela caixa passa só o fio de comando ou de sinal de cada um.\n"
        "- Pinos Honda do manual L15A1 (IN) / L15A6; os marcados em vermelho ainda não\n"
        "  foram conferidos no carro."
    )
    sh.text(25.4, 200.66, notes, 1.27, park=True)
    wave = sh.mark()
    lcd = sh.part("Waveshare_LCD", "U", "Waveshare ESP32-S3-Touch-LCD-4.3", at=(96.52, 175.26), fields="right")
    for number, net in (("1", "UART_TX"), ("2", "UART_RX")):
        pin = lcd.p(number)
        sh.wire(pin, (pin[0] - 5.08, pin[1]))
        sh.label(net, pin[0] - 5.08, pin[1], "left", "bidirectional")
    gnd = lcd.p("3")
    sh.wire(gnd, (gnd[0] - 5.08, gnd[1]))
    sh.gnd(gnd[0] - 5.08, gnd[1], rot=270)
    sh.add_block("Waveshare", wave)
    star = sh.mark()
    sh.text(25.4, 248.92, "Estrela de massa: PG, LG, SG e o GND do wideband se encontram num ponto e seguem separados até o engate.", 1.27, True)
    bus_x = 30.48
    for index, name in enumerate(("PG", "LG", "SG", "GND_WB")):
        y = 259.08 + index * 7.62
        tie = sh.part("NetTie_2", "NT", name, at=(48.26, y), fields="none", show_ref=False, show_value=False)
        sh.wire((bus_x, y), tie.p("1"))
        sh.wire(tie.p("2"), (tie.p("2")[0] + 5.08, y))
        sh.label(name, tie.p("2")[0] + 5.08, y, "right")
        if index == 0:
            sh.wire((bus_x, y), (bus_x, y - 5.08))
            sh.gnd(bus_x, y - 5.08)
        else:
            sh.wire((bus_x, y), (bus_x, y - 7.62))
    sh.add_block("estrela", star)
    sh.text(25.4, 292.1,
            "Tabela de terminais do kit JAVORINE 135PCAS (par macho/fêmea, com capa, sem vedação)\n"
            "- 6,3 mm: IG1, IGP, PG e os fios grossos de 12 V.\n"
            "- 4,8 mm: bicos e bobinas. Bitola a confirmar no carro.\n"
            "- 2,8 mm: sensores, UART, wideband, IACV, NEP e VTEC.\n"
            "- Cada fio cortado leva um par. A volta é reencaixar no fio original.",
            1.27, park=True)
    return sh


def build_notes() -> Sheet:
    sh = Sheet("notas", "Como ler e pendências", 1)
    sh.header("Leitura da folha e lista do que ainda falta conferir no carro")
    sh.text(15.24, 30.48,
        "Como ler\n"
        "- Folha única e plana: todos os componentes e ligações estão aqui, sem subfolhas.\n"
        "- Cada moldura azul é uma função. Entre regiões a ligação é por rótulo de rede\n"
        "  (MAP_IN, INJ1_GPIO, IGN1, OE_COILS...): rótulos com o mesmo nome são o mesmo fio.\n"
        "- Fluxo da esquerda para a direita: entradas, ESP32-S3, saídas. Alimentação em cima.\n"
        "- Grade de 2,54 mm. Referências por região: R3xx nas analógicas, Q5xx nos bicos etc.\n"
        "- Ligações: PR #202 e docs/docs/fatos.md (vale 02/12/2026 22:20).",
        2.0)
    sh.text(15.24, 71.12,
        "A CONFIRMAR (em vermelho na folha)\n"
        "- Pino Honda do sinal do MAP (A19?) e do TPS (A15?).\n"
        "- Pino Honda dos quatro bicos (B5 a B2?) e ohms do bico.\n"
        "- Pino IGP1/IGP2 que traz o +12V_IGP; retornos do CLT e do IAT.\n"
        "- Filtro do CKP/CMP (1k e 10 nF) e amplitude do pulso com o sensor ligado.\n"
        "- Transistor do MRLY (E7) e o resistor de base.\n"
        "- Tensão do pulso que a bobina aceita (5 V é o padrão FuelTech).\n"
        "- Valores do módulo MakerHero (fixo 5 V ou ajustável; L, diodo e C internos).\n"
        "- LED da DevKitC no GPIO38 (v1.1): se for o caso, /OE passa para o GPIO48.\n"
        "- GPIO35 (ADC2) para ler o +5V_SENS, só se a placa for N8R2 de verdade.\n"
        "- Bitola do terminal 4,8 mm nos bicos e nas bobinas.\n"
        "- De onde o kit wideband tira o 12 V (aqui é a régua protegida).\n"
        "- Frequência do PWM da IACV e pulsos por volta do NEP.",
        2.0, True, RED)
    return sh


def project_file() -> str:
    return (
        "{\n"
        '  "meta": { "filename": "ecu-techgears.kicad_pro", "version": 1 },\n'
        '  "schematic": { "drawing": { "intersheets_ref_show": false } },\n'
        '  "sheets": []\n'
        "}\n"
    )


# ---------------------------------------------------------------- lint


def text_box(x: float, y: float, text: str, size: float, justify: str) -> tuple[float, float, float, float]:
    lines = text.split("\n")
    width = max(len(line) for line in lines) * size * 0.92
    height = len(lines) * size * 1.62
    parts = justify.split()
    x1 = x - width if "right" in parts else x if "left" in parts else x - width / 2
    y1 = y if "top" in parts else y - height if "bottom" in parts else y - height / 2
    return (x1, y1, x1 + width, y1 + height)


def overlap(a, b, pad: float = 0.0) -> bool:
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def seg_hits_box(seg, box, pad: float = 0.25) -> bool:
    x1, y1, x2, y2 = seg
    bx1, by1, bx2, by2 = box[0] + pad, box[1] + pad, box[2] - pad, box[3] - pad
    if abs(y1 - y2) < 1e-6:
        return by1 < y1 < by2 and min(x1, x2) < bx2 and max(x1, x2) > bx1
    return bx1 < x1 < bx2 and min(y1, y2) < by2 and max(y1, y2) > by1


def lint(sheet: Sheet) -> list[str]:
    """Problemas de desenho que o ERC não acusa: fio cruzado, texto em cima de fio ou de peça."""
    problems: list[str] = []
    segs = sheet.segments
    for i, a in enumerate(segs):
        for b in segs[i + 1 :]:
            ah, bh = abs(a[1] - a[3]) < 1e-6, abs(b[1] - b[3]) < 1e-6
            if ah != bh:
                h, v = (a, b) if ah else (b, a)
                if min(h[0], h[2]) < v[0] < max(h[0], h[2]) and min(v[1], v[3]) < h[1] < max(v[1], v[3]):
                    problems.append(f"fio cruzado em ({num(v[0])}, {num(h[1])})")
            elif ah and abs(a[1] - b[1]) < 1e-6:
                if min(a[0], a[2]) < max(b[0], b[2]) - 1e-6 and min(b[0], b[2]) < max(a[0], a[2]) - 1e-6:
                    problems.append(f"fios sobrepostos em y={num(a[1])}")
            elif not ah and abs(a[0] - b[0]) < 1e-6:
                if min(a[1], a[3]) < max(b[1], b[3]) - 1e-6 and min(b[1], b[3]) < max(a[1], a[3]) - 1e-6:
                    problems.append(f"fios sobrepostos em x={num(a[0])}")
    points = []
    for part in sheet.parts:
        points += [(xy, f"pino de {part.ref}") for xy in part.pins.values()]
    points += [((x, y), f"rótulo {n}") for n, x, y, _a, _s in sheet.labels]
    for xy, what in points:
        for seg in segs:
            if on_interior(seg, *xy):
                problems.append(f"{what} encosta no meio de um fio em {xy}")
    counts = sheet.connection_counts()
    noconn = set(sheet.noconn)
    for point, count in counts.items():
        if count >= 4:
            problems.append(f"junção de 4 vias em {point}")
        if count == 1 and point not in noconn:
            problems.append(f"ponta de fio solta em {point}")
    boxes = []
    for part in sheet.parts:
        if not part.name.startswith(("GND", "+", "PWR")):
            boxes.append((part.body, f"corpo de {part.ref}", part.ref))
        for name, value, fx, fy, justify, hidden in part.fields:
            if not hidden:
                boxes.append((text_box(fx, fy, value, 1.27, justify if justify != "center" else ""), f"{name} de {part.ref}", part.ref))
    for name, x, y, angle, _shape in sheet.labels:
        length = len(name) * 1.27 * 0.92 + 3.2
        box = {
            0: (x, y - 1.2, x + length, y + 1.2),
            180: (x - length, y - 1.2, x, y + 1.2),
            90: (x - 1.2, y - length, x + 1.2, y),
            270: (x - 1.2, y, x + 1.2, y + length),
        }[angle]
        boxes.append((box, f"rótulo {name}", None))
    for t in sheet.texts:
        boxes.append((text_box(t.x, t.y, t.text, t.size, t.justify), "texto '" + t.text.split("\n")[0][:30] + "'", None))
    for i, (a, an, aown) in enumerate(boxes):
        for b, bn, bown in boxes[i + 1 :]:
            if aown and aown == bown:
                continue
            if overlap(a, b, 0.15):
                problems.append(f"sobreposição: {an} x {bn}")
    for box, name, _own in boxes:
        if name.startswith("corpo") or name.startswith("rótulo"):
            continue
        for seg in segs:
            if seg_hits_box(seg, box):
                problems.append(f"fio passa sobre {name}")
                break
    return problems


def label_box(name: str, x: float, y: float, angle: int) -> tuple[float, float, float, float]:
    length = len(name) * 1.27 * 0.92 + 3.2
    return {
        0: (x, y - 1.2, x + length, y + 1.2),
        180: (x - length, y - 1.2, x, y + 1.2),
        90: (x - 1.2, y - length, x + 1.2, y),
        270: (x - 1.2, y, x + 1.2, y + length),
    }[angle]


def extent(sheet: Sheet) -> tuple[float, float, float, float]:
    boxes = [p.body for p in sheet.parts]
    for p in sheet.parts:
        boxes += [text_box(fx, fy, v, 1.27, j if j != "center" else "") for _n, v, fx, fy, j, h in p.fields if not h]
    boxes += [(min(a, c), min(b, d), max(a, c), max(b, d)) for a, b, c, d in sheet.segments]
    boxes += [label_box(n, x, y, a) for n, x, y, a, _s in sheet.labels]
    boxes += [text_box(t.x, t.y, t.text, t.size, t.justify) for t in sheet.texts]
    boxes += list(sheet.rects)
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def snap(value: float) -> float:
    return round(value / G) * G


def paste(flat: Sheet, sheet: Sheet, x: float, y: float, pad: float = 7.62) -> tuple[float, float]:
    """Copia a região para a folha única com o canto de cima à esquerda em (x, y); devolve o canto oposto."""
    x1, y1, x2, y2 = extent(sheet)
    dx, dy = snap(x + pad - x1), snap(y + pad - y1)
    for p in sheet.parts:
        p.x, p.y = round(p.x + dx, 3), round(p.y + dy, 3)
        p.pins = {n: (round(a + dx, 3), round(b + dy, 3)) for n, (a, b) in p.pins.items()}
        p.body = (p.body[0] + dx, p.body[1] + dy, p.body[2] + dx, p.body[3] + dy)
        p.fields = [(n, v, fx + dx, fy + dy, j, h) for n, v, fx, fy, j, h in p.fields]
        flat.parts.append(p)
    flat.segments += [(round(a + dx, 3), round(b + dy, 3), round(c + dx, 3), round(d + dy, 3)) for a, b, c, d in sheet.segments]
    flat.labels += [(n, round(lx + dx, 3), round(ly + dy, 3), a, s) for n, lx, ly, a, s in sheet.labels]
    flat.noconn += [key(a + dx, b + dy) for a, b in sheet.noconn]
    flat.nodes |= {key(a + dx, b + dy) for a, b in sheet.nodes}
    for t in sheet.texts:
        text = re.sub(r"^Folha \d+: ", "", t.text)
        flat.texts.append(Text(t.x + dx, t.y + dy, text, t.size, t.bold, t.color, t.justify))
    flat.rects += [(a + dx, b + dy, c + dx, d + dy) for a, b, c, d in sheet.rects]
    w, h = snap(x2 - x1 + 2 * pad), snap(y2 - y1 + 2 * pad)
    flat.frames.append((x, y, x + w, y + h))
    return x + w, y + h


def _shift_part(part: Part, dx: float, dy: float) -> None:
    part.x, part.y = round(part.x + dx, 3), round(part.y + dy, 3)
    part.pins = {n: (round(a + dx, 3), round(b + dy, 3)) for n, (a, b) in part.pins.items()}
    part.body = (part.body[0] + dx, part.body[1] + dy, part.body[2] + dx, part.body[3] + dy)
    part.fields = [(n, v, fx + dx, fy + dy, j, h) for n, v, fx, fy, j, h in part.fields]


def _shift_range(sheet: Sheet, start: tuple, end: tuple, dx: float, dy: float) -> None:
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return
    moved = set()
    for part in sheet.parts[start[0] : end[0]]:
        for xy in part.pins.values():
            moved.add(key(*xy))
        _shift_part(part, dx, dy)
    for index in range(start[1], end[1]):
        a, b, c, d = sheet.segments[index]
        moved.add(key(a, b))
        moved.add(key(c, d))
        sheet.segments[index] = (round(a + dx, 3), round(b + dy, 3), round(c + dx, 3), round(d + dy, 3))
    relabeled = []
    for index, lab in enumerate(sheet.labels):
        if start[2] <= index < end[2]:
            moved.add(key(lab[1], lab[2]))
            relabeled.append((lab[0], round(lab[1] + dx, 3), round(lab[2] + dy, 3), lab[3], lab[4]))
        else:
            relabeled.append(lab)
    sheet.labels = relabeled
    for text in sheet.texts[start[3] : end[3]]:
        text.x, text.y = text.x + dx, text.y + dy
    noconn = []
    for index, pt in enumerate(sheet.noconn):
        if start[4] <= index < end[4]:
            noconn.append(key(pt[0] + dx, pt[1] + dy))
        else:
            noconn.append(pt)
    sheet.noconn = noconn
    rects = []
    for index, rect in enumerate(sheet.rects):
        if start[5] <= index < end[5]:
            rects.append((rect[0] + dx, rect[1] + dy, rect[2] + dx, rect[3] + dy))
        else:
            rects.append(rect)
    sheet.rects = rects
    sheet.nodes = {key(pt[0] + dx, pt[1] + dy) if pt in moved else pt for pt in sheet.nodes}


def _shift_all(sheet: Sheet, dx: float, dy: float) -> None:
    _shift_range(sheet, (0, 0, 0, 0, 0, 0), sheet.mark(), dx, dy)


def _block(sheet: Sheet, name: str) -> tuple[tuple, tuple]:
    return next(item for item in sheet.blocks if item[0] == name)[1:]


def _label_xy(sheet: Sheet, name: str) -> tuple[float, float]:
    return next((x, y) for lab, x, y, _a, _s in sheet.labels if lab == name)


def _move_block_to(sheet: Sheet, name: str, net: str, target: tuple[float, float]) -> None:
    start, end = _block(sheet, name)
    x, y = next((lx, ly) for index, (lab, lx, ly, _a, _s) in enumerate(sheet.labels) if start[2] <= index < end[2] and lab == net)
    _shift_range(sheet, start, end, target[0] - x, target[1] - y)


def _copy_sheet(flat: Sheet, sheet: Sheet) -> None:
    flat.parts += sheet.parts
    flat.segments += sheet.segments
    flat.labels += sheet.labels
    flat.noconn += sheet.noconn
    flat.nodes |= sheet.nodes
    flat.rects += sheet.rects
    flat.local_labels += sheet.local_labels
    flat.texts += [text for text in sheet.texts if not text.park]


def _frame(flat: Sheet, parts: list[Part], title: str) -> None:
    if not parts:
        return
    x1 = min(p.body[0] for p in parts) - 2.54
    y1 = min(p.body[1] for p in parts) - 6.5
    x2 = max(p.body[2] for p in parts) + 2.54
    y2 = max(p.body[3] for p in parts) + 2.54
    flat.frames.append((x1, y1, x2, y2))
    flat.text(x1 + 1.27, y1 + 1.2, title, 1.6, True, BLUE)


def _hits(flat: Sheet, x1: float, y1: float, x2: float, y2: float, allowed: set[tuple[float, float]], limit: int | None = None) -> bool:
    """Encosta num pino ou num fio que não seja o ponto de partida da própria net."""
    if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
        return False
    seg = (x1, y1, x2, y2)
    ends = {key(x1, y1), key(x2, y2)}
    for part in flat.parts:
        for xy in part.pins.values():
            k = key(*xy)
            if k in allowed:
                continue
            if k in ends or on_interior(seg, *xy):
                return True
    foreign = flat.segments if limit is None else flat.segments[:limit]
    for old in foreign:
        for px, py in ((old[0], old[1]), (old[2], old[3])):
            if key(px, py) in allowed:
                continue
            if key(px, py) in ends or on_interior(seg, px, py):
                return True
        if on_interior(old, x1, y1) and key(x1, y1) not in allowed:
            return True
        if on_interior(old, x2, y2) and key(x2, y2) not in allowed:
            return True
        same_h = abs(y1 - y2) < 1e-6 and abs(old[1] - old[3]) < 1e-6 and abs(y1 - old[1]) < 1e-6
        same_v = abs(x1 - x2) < 1e-6 and abs(old[0] - old[2]) < 1e-6 and abs(x1 - old[0]) < 1e-6
        if same_h and min(x1, x2) < max(old[0], old[2]) - 1e-6 and min(old[0], old[2]) < max(x1, x2) - 1e-6:
            return True
        if same_v and min(y1, y2) < max(old[1], old[3]) - 1e-6 and min(old[1], old[3]) < max(y1, y2) - 1e-6:
            return True
    return False


def _lay(flat: Sheet, path: list[tuple[float, float]], allowed: set[tuple[float, float]]) -> bool:
    pairs = list(zip(path, path[1:]))
    if not pairs or any(_hits(flat, *a, *b, allowed) for a, b in pairs):
        return False
    flat.wire(*path)
    for corner in path[1:-1]:
        flat.node(*corner)
    return True


def _to_gutter(flat: Sheet, pt: tuple[float, float], gutter: float, floor: float) -> float | None:
    """Leva o ponto até a coluna da margem sem encostar em outra net."""
    x, y = pt
    allowed = {key(*pt)}
    heights = [y, floor, 15.24, 22.86, 31.75]
    heights += [round(y + step, 3) for step in (
        5.08, -5.08, 10.16, -10.16, 15.24, -15.24, 20.32, -20.32, 25.4, -25.4, 30.48, -30.48, 40.64, -40.64,
    )]
    for ey in heights:
        if abs(ey - y) < 0.01:
            continue
        if _lay(flat, [(x, y), (x, ey), (gutter, ey)], allowed):
            return ey
    for hop_abs in (5.08, 10.16, 15.24, 20.32, 30.48):
        bend = round(x + (hop_abs if gutter > x else -hop_abs), 3)
        for ey in heights:
            if abs(ey - y) < 0.01:
                path = [(x, y), (gutter, y)]
            else:
                path = [(x, y), (bend, y), (bend, ey), (gutter, ey)]
            if _lay(flat, path, allowed):
                return path[-1][1]
    return None


def _route(flat: Sheet, mcu: Part) -> None:
    """Fio até a margem, coluna exclusiva por net, volta por baixo. Não encosta em pino alheio."""
    groups: dict[str, list[tuple]] = {}
    for lab in flat.labels:
        groups.setdefault(lab[0], []).append(lab)
    floor0 = g(max(max(seg[1], seg[3]) for seg in flat.segments) + 6.35)
    kept: list[tuple] = []
    pending: list[tuple[str, list[tuple[float, float]]]] = []
    cx = (mcu.body[0] + mcu.body[2]) / 2
    for name, labs in groups.items():
        pts = [(x, y) for _n, x, y, _a, _s in labs]
        if len(pts) >= 2 and max(p[0] for p in pts) - min(p[0] for p in pts) < 55 and max(p[1] for p in pts) - min(p[1] for p in pts) < 25:
            kept.extend(labs)
            continue
        pending.append((name, labs, pts))
    fresh: list[tuple] = []
    for index, (name, labs, pts) in enumerate(pending):
        left_x = g(6.35 + index * 1.27)
        right_x = g(1181.1 - index * 1.27)
        floor = g(floor0 + index * 1.27)
        arrived: list[tuple[float, float]] = []
        missed = 0
        owned = len(flat.segments)
        for x, y in pts:
            gutter = left_x if x < cx else right_x
            ey = _to_gutter(flat, (x, y), gutter, floor)
            if ey is None:
                gutter = right_x if gutter == left_x else left_x
                ey = _to_gutter(flat, (x, y), gutter, floor)
            if ey is None:
                missed += 1
                continue
            arrived.append((gutter, ey))
            flat.node(gutter, ey)
        gutters = sorted({gx for gx, _y in arrived})
        spine_ok = missed == 0 and len(arrived) == len(pts)
        for gutter in gutters:
            ys = [gy for gx, gy in arrived if gx == gutter]
            if max(ys) - min(ys) > 0.01:
                allowed = {key(gutter, gy) for gy in ys}
                if _hits(flat, gutter, min(ys), gutter, max(ys), allowed, owned):
                    spine_ok = False
                else:
                    flat.wire((gutter, min(ys)), (gutter, max(ys)))
        if len(gutters) == 2 and spine_ok:
            drops = []
            for gutter in gutters:
                ys = [gy for gx, gy in arrived if gx == gutter]
                top = max(ys)
                if abs(top - floor) > 0.01 and _hits(flat, gutter, top, gutter, floor, {key(gutter, top), key(gutter, floor)}, owned):
                    spine_ok = False
                drops.append((gutter, top))
            bridge_ok = spine_ok and not _hits(
                flat, gutters[0], floor, gutters[1], floor, {key(gutters[0], floor), key(gutters[1], floor)}, owned
            )
            if bridge_ok:
                for gutter, top in drops:
                    flat.node(gutter, floor)
                    if abs(top - floor) > 0.01:
                        flat.wire((gutter, top), (gutter, floor))
                flat.wire((gutters[0], floor), (gutters[1], floor))
            else:
                spine_ok = False
        if spine_ok and arrived:
            gx, gy = arrived[0]
            gy2 = round(gy + 2.54, 3)
            if gy2 != gy and not _hits(flat, gx, gy, gx, gy2, {key(gx, gy)}):
                flat.wire((gx, gy), (gx, gy2))
            else:
                gy2 = gy
            fresh.append((name, gx, gy, 0, "bidirectional"))
            fresh.append((name, gx, gy2, 0, "bidirectional"))
        else:
            kept.extend(labs)
    flat.labels = kept + fresh


def build_flat() -> Sheet:
    analog, power, inj = build_analog(), build_power(), build_injectors()
    ckp, mcu, coils = build_ckp(), build_mcu(), build_coils()
    notes, conn, relays = build_notes(), build_connectors(), build_relays()

    _shift_all(mcu, g(600 - 182.88), g(430 - 134.62))
    _shift_all(analog, g(450 - 121.92), g(300 - 50.80))
    _shift_all(ckp, g(450 - 137.16), g(520 - 66.04))
    _shift_all(inj, g(780 - 50.80), g(290 - 63.50))
    _shift_all(coils, g(780 - 132.08), g(470 - 50.80))
    _shift_all(relays, g(780 - 45.72), g(610 - 68.58))
    _shift_all(power, g(470 - 96.52), g(55 - 55.88))

    start, end = _block(power, "divisor")
    moved_tap = power.segments[start[1]][0], power.segments[start[1]][1]
    _move_block_to(power, "divisor", "SENS_5V_ADC", (g(450), g(680)))
    power.labels.append(("+5V_SENS", *power.segments[start[1]][:2], 0, "output"))

    def beside(block: str, net: str, gap: float) -> None:
        host = next(sh for sh in (analog, ckp, inj, coils, relays, power, mcu) if any(lab[0] == net for lab in sh.labels))
        hx, hy = _label_xy(host, net)
        _move_block_to(conn, block, net, (hx + gap, hy))

    beside("Alimentação da caixa", "+12V_IG1", g(-28))
    beside("MAP", "MAP_SIG", g(-28))
    beside("TPS", "TPS_SIG", g(-28))
    beside("CLT (temperatura do líquido)", "CLT_IN", g(-28))
    beside("IAT (temperatura do ar)", "IAT_IN", g(-28))
    beside("CKP (giro, 3 fios)", "CKP_SIG", g(-28))
    beside("CMP/TDC (fase, 3 fios)", "CMP_SIG", g(-28))
    _move_block_to(conn, "Wideband RT LSU 4.9 (fora do plugue)", "WB_SIG", (g(_label_xy(power, "WB_SIG")[0] + 30), _label_xy(power, "WB_SIG")[1]))
    beside("Bicos (low-side)", "INJ1", g(36))
    beside("Bobinas (IGPLS, pulso 5 V)", "IGN1", g(36))
    beside("Relés e saídas auxiliares", "PUMP", g(36))
    _move_block_to(conn, "Waveshare", "UART_TX", (g(600), g(560)))
    _move_block_to(conn, "Tela Waveshare (UART 3,3 V)", "UART_TX", (g(560), g(590)))
    _move_block_to(conn, "estrela", "PG", (g(250), g(740)))
    star_start, star_end = _block(conn, "estrela")
    sx, sy = next((lx, ly) for index, (lab, lx, ly, _a, _s) in enumerate(conn.labels) if star_start[2] <= index < star_end[2] and lab == "PG")
    _move_block_to(conn, "Massas da central", "PG", (g(sx - 45), sy))

    flat = Sheet(f"{PROJECT}.kicad_sch", "ECU TechGears: esquemático da caixa do motor", 1, paper="A0")
    flat.text(20, 14, flat.title, 4.0, True)
    flat.text(20, 22, "DevKit no centro. Cada GPIO chega por fio desenhado. Entre regiões não há rótulo global.", 1.6, False, GRAY)
    parked: list[Text] = []
    framed = (
        (mcu, "ESP32-S3 DevKitC-1"),
        (analog, "Entradas analógicas"),
        (ckp, "CKP e CMP"),
        (inj, "Bicos"),
        (coils, "Bobinas"),
        (relays, "Relés e saídas"),
        (power, "Alimentação"),
    )
    div_s, div_e = _block(power, "divisor")
    for sheet, title in framed:
        _copy_sheet(flat, sheet)
        parts = sheet.parts
        if sheet is power:
            parts = sheet.parts[: div_s[0]] + sheet.parts[div_e[0] :]
        _frame(flat, parts, title)
    _frame(flat, power.parts[div_s[0] : div_e[0]], "Leitura do +5V_SENS")
    _shift_all(notes, g(980), g(40))
    _copy_sheet(flat, notes)
    _copy_sheet(flat, conn)
    for block_name, title in (
        ("Alimentação da caixa", "12 V da caixa"),
        ("Massas da central", "Massas"),
        ("Tela Waveshare (UART 3,3 V)", "UART do chicote"),
        ("Wideband RT LSU 4.9 (fora do plugue)", "Wideband"),
        ("MAP", "MAP"), ("TPS", "TPS"),
        ("CLT (temperatura do líquido)", "CLT"),
        ("IAT (temperatura do ar)", "IAT"),
        ("CKP (giro, 3 fios)", "CKP"),
        ("CMP/TDC (fase, 3 fios)", "CMP"),
        ("Bicos (low-side)", "Conector dos bicos"),
        ("Bobinas (IGPLS, pulso 5 V)", "Conector das bobinas"),
        ("Relés e saídas auxiliares", "Conector das saídas"),
        ("Waveshare", "Tela"),
        ("estrela", "Estrela de massa"),
    ):
        b0, b1 = _block(conn, block_name)
        _frame(flat, conn.parts[b0[0] : b1[0]], title)
    for sheet in (analog, power, inj, ckp, mcu, coils, relays, conn, notes):
        parked += [t for t in sheet.texts if t.park]
    if "--noroute" not in sys.argv:
        _route(flat, next(p for p in flat.parts if p.name.startswith("ESP")))
    y = 800
    for text in parked:
        text.x, text.y, text.park = 20, y, False
        y += 3.2 * (text.text.count("\n") + 1)
    flat.texts = [t for t in flat.texts if not t.park] + parked
    return flat


def main() -> None:
    flat = build_flat()
    LIB.write_library()
    (ROOT / "sym-lib-table").write_text(
        "(sym_lib_table\n  (version 7)\n"
        f'  (lib (name "{LIB_NICK}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB_FILE.name}")(options "")(descr "ECU TechGears"))\n'
        ")\n",
        encoding="utf-8",
    )
    (ROOT / f"{PROJECT}.kicad_pro").write_text(project_file(), encoding="utf-8")
    for old in ROOT.glob("*.kicad_sch"):
        old.unlink()
    (ROOT / flat.filename).write_text(flat.render(), encoding="utf-8")
    problems = lint(flat)
    x2 = max(f[2] for f in flat.frames)
    y2 = max(f[3] for f in flat.frames)
    print(f"{flat.filename}: {len(flat.parts)} peças, regiões até ({x2:.0f}, {y2:.0f}) mm, {len(problems)} avisos de desenho")
    if "--lint" in sys.argv:
        for problem in problems:
            print("   ", problem)


if __name__ == "__main__":
    main()
