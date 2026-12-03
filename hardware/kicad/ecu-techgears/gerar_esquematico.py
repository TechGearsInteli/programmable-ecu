"""Gera o esquemático hierárquico KiCad 8 da ECU TechGears.

Fontes, e a linha mais recente de fatos.md prevalece:
  docs/docs/pinout-s3-n8r2.md
  docs/docs/lista-compras-final.md
  docs/docs/fatos.md  (02/12/2026 22:20: /OE no GPIO 38, 23 GPIO)

Símbolos saem das bibliotecas padrão do KiCad 8 (pasta hardware/kicad/_libs,
copiada do pacote oficial; não entra no git). O que o carro ainda não mediu
fica com o texto "a confirmar".

Uso:
  python hardware/kicad/ecu-techgears/gerar_esquematico.py
"""

from __future__ import annotations

import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB_DIR = ROOT.parent / "_libs"
PROJECT = "ecu-techgears"

# Símbolo da biblioteca -> arquivo, e o pai quando o símbolo só faz extends.
LIB_FILES = {
    "Device:R": "Device.kicad_sym",
    "Device:C": "Device.kicad_sym",
    "Device:C_Polarized": "Device.kicad_sym",
    "Device:D": "Device.kicad_sym",
    "Device:D_Schottky": "Device.kicad_sym",
    "Device:D_Zener": "Device.kicad_sym",
    "Device:D_TVS": "Device.kicad_sym",
    "Device:Fuse": "Device.kicad_sym",
    "Device:L": "Device.kicad_sym",
    "Device:Q_NPN_BCE": "Device.kicad_sym",
    "Transistor_FET:IRLZ44N": "Transistor_FET.kicad_sym",
    "74xx:74HCT244": "74xx.kicad_sym",
    "Regulator_Switching:LM2576HVT-5": "Regulator_Switching.kicad_sym",
    "Connector_Generic:Conn_01x01": "Connector_Generic.kicad_sym",
    "Connector_Generic:Conn_01x02": "Connector_Generic.kicad_sym",
    "Connector_Generic:Conn_01x03": "Connector_Generic.kicad_sym",
    "Connector_Generic:Conn_01x04": "Connector_Generic.kicad_sym",
    "power:+12V": "power.kicad_sym",
    "power:+5V": "power.kicad_sym",
    "power:+3V3": "power.kicad_sym",
    "power:GND": "power.kicad_sym",
    "power:PWR_FLAG": "power.kicad_sym",
    "Relay:Relay_SPDT": "Relay.kicad_sym",
        "ECU:ESP32-S3-DevKitC-1": None,
}


def uid() -> str:
    return str(uuid.uuid4())


def num(value: float) -> str:
    value = round(float(value), 4)
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text


def snap(value: float) -> float:
    """Grade de 1,27 mm do KiCad. Fora dela o ERC marca o pino."""
    return round(float(value) / 1.27) * 1.27


def kicad_delta(px: float, py: float, deg: int) -> tuple[float, float]:
    """O esquemático inverte o Y do símbolo e depois gira no sentido do KiCad."""
    x, y = px, -py
    deg %= 360
    if deg == 90:
        x, y = y, -x
    elif deg == 180:
        x, y = -x, -y
    elif deg == 270:
        x, y = -y, x
    return x, y


def extract_symbol(text: str, name: str) -> str | None:
    key = f'\n\t(symbol "{name}"'
    start = text.find(key)
    if start < 0:
        return None
    start = text.find("(", start)
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def direct_children(block: str) -> list[str]:
    """Filhos diretos de um (symbol ...). O KiCad 8 recusa extends embutido."""
    quote = block.find('"', block.find("(symbol "))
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


def inline_extends(lib_id: str, child: str, parent_name: str, parent: str) -> str:
    """Copia o desenho do pai e troca as propriedades pelas do filho."""
    child_props: dict[str, str] = {}
    for kid in direct_children(child):
        if kid.startswith('(property "'):
            child_props[kid.split('"', 2)[1]] = kid
    merged: list[str] = []
    used: set[str] = set()
    for kid in direct_children(parent):
        if kid.startswith('(extends '):
            continue
        if kid.startswith('(property "'):
            name = kid.split('"', 2)[1]
            if name in child_props:
                merged.append(child_props[name])
                used.add(name)
                continue
        if kid.startswith('(symbol "'):
            # A unidade fica sem o prefixo da biblioteca. Com o ':' o KiCad recusa o arquivo.
            short = lib_id.split(":")[-1]
            kid = kid.replace(f'(symbol "{parent_name}_', f'(symbol "{short}_', 1)
        merged.append(kid)
    for name, kid in child_props.items():
        if name not in used:
            merged.append(kid)
    body = "\n".join(merged)
    return f'(symbol "{lib_id}"\n{body}\n)'


def parse_pins(block: str) -> dict[str, tuple[float, float]]:
    pins: dict[str, tuple[float, float]] = {}
    cursor = 0
    while True:
        pin_at = block.find("(pin ", cursor)
        if pin_at < 0:
            break
        number_at = block.find('(number "', pin_at)
        at_at = block.find("(at ", pin_at)
        if number_at < 0 or at_at < 0 or number_at > pin_at + 800:
            cursor = pin_at + 4
            continue
        number = block[number_at + 9 : block.find('"', number_at + 9)]
        coords = block[at_at + 4 : block.find(")", at_at)].split()
        pins[number] = (float(coords[0]), float(coords[1]))
        cursor = number_at + 1
    return pins


class Libraries:
    def __init__(self) -> None:
        self._cache: dict[str, str] = {}
        self.pins: dict[str, dict[str, tuple[float, float]]] = {}
        self.blocks: dict[str, str] = {}

    def text_of(self, filename: str) -> str:
        if filename not in self._cache:
            self._cache[filename] = (LIB_DIR / filename).read_text(encoding="utf-8")
        return self._cache[filename]

    def load(self, lib_id: str) -> None:
        if lib_id in self.blocks or lib_id == "ECU:ESP32-S3-DevKitC-1":
            return
        filename = LIB_FILES[lib_id]
        short = lib_id.split(":", 1)[1]
        block = extract_symbol(self.text_of(filename), short)
        if block is None:
            raise SystemExit(f"simbolo nao encontrado: {lib_id}")
        if "(extends " in block:
            parent = block.split('(extends "', 1)[1].split('"', 1)[0]
            parent_block = extract_symbol(self.text_of(filename), parent)
            if parent_block is None:
                raise SystemExit(f"pai nao encontrado: {parent} de {lib_id}")
            self.blocks[lib_id] = inline_extends(lib_id, block, parent, parent_block)
            self.pins[lib_id] = parse_pins(parent_block)
        else:
            renamed = block.replace(f'(symbol "{short}"', f'(symbol "{lib_id}"', 1)
            self.blocks[lib_id] = renamed
            self.pins[lib_id] = parse_pins(block)

    def lib_symbols(self, lib_ids: set[str]) -> str:
        for lib_id in list(lib_ids):
            if lib_id != "ECU:ESP32-S3-DevKitC-1":
                self.load(lib_id)
        ordered: list[str] = []
        seen: set[str] = set()
        for lib_id in sorted(lib_ids):
            if lib_id == "ECU:ESP32-S3-DevKitC-1" or lib_id in seen:
                continue
            ordered.append(self.blocks[lib_id])
            seen.add(lib_id)
        if "ECU:ESP32-S3-DevKitC-1" in lib_ids:
            ordered.append(esp_symbol())
        body = "\n".join(ordered)
        return f"\t(lib_symbols\n{body}\n\t)"


LIBS = Libraries()


ESP_LEFT = [
    ("1", "GPIO1 MAP", "MAP_IN"),
    ("2", "GPIO2 TPS", "TPS_IN"),
    ("4", "GPIO4 CLT", "CLT_IN"),
    ("5", "GPIO5 IAT", "IAT_IN"),
    ("6", "GPIO6 WB", "WB_IN"),
    ("7", "GPIO7 CKP", "CKP_IN"),
    ("8", "GPIO8 CMP", "CMP_IN"),
    ("42", "GPIO42 RX", "UART_RX"),
]
ESP_RIGHT = [
    ("9", "GPIO9 INJ1", "INJ1_GPIO"),
    ("10", "GPIO10 INJ2", "INJ2_GPIO"),
    ("11", "GPIO11 INJ3", "INJ3_GPIO"),
    ("12", "GPIO12 INJ4", "INJ4_GPIO"),
    ("13", "GPIO13 IGN1", "IGN1_GPIO"),
    ("14", "GPIO14 IGN2", "IGN2_GPIO"),
    ("21", "GPIO21 IGN3", "IGN3_GPIO"),
    ("47", "GPIO47 IGN4", "IGN4_GPIO"),
    ("15", "GPIO15 IACV", "IACV_GPIO"),
    ("16", "GPIO16 NEP", "NEP_GPIO"),
    ("17", "GPIO17 BOMBA", "PUMP_GPIO"),
    ("40", "GPIO40 VENT", "FAN_GPIO"),
    ("18", "GPIO18 VTEC", "VTEC_GPIO"),
    ("38", "GPIO38 /OE", "OE_COILS"),
    ("41", "GPIO41 TX", "UART_TX"),
]


def esp_symbol() -> str:
    step = 5.08
    top = step * (len(ESP_RIGHT) - 1) / 2
    pins = []
    pin_pos: dict[str, tuple[float, float]] = {}
    for index, (number, name, _net) in enumerate(ESP_LEFT):
        y = top - index * step
        pins.append(_pin("bidirectional", -30.48, y, 0, name, number))
        pin_pos[number] = (-30.48, y)
    for index, (number, name, _net) in enumerate(ESP_RIGHT):
        y = top - index * step
        pins.append(_pin("bidirectional", 30.48, y, 180, name, number))
        pin_pos[number] = (30.48, y)
    for number, name, x in (
        ("5V", "5V", -15.24),
        ("3V3", "3V3", 0.0),
        ("GND", "GND", 15.24),
    ):
        y = -top - 7.62
        electrical = "power_out" if number == "3V3" else "power_in"
        pins.append(_pin(electrical, x, y, 270, name, number))
        pin_pos[number] = (x, y)
    LIBS.pins["ECU:ESP32-S3-DevKitC-1"] = pin_pos
    body_top = top + 5.08
    body_bot = -top - 2.54
    return f"""\t\t(symbol "ECU:ESP32-S3-DevKitC-1"
\t\t\t(pin_names (offset 0.254))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom yes)
\t\t\t(on_board yes)
\t\t\t(property "Reference" "U" (at 0 {num(body_top + 2.54)} 0) (effects (font (size 1.27 1.27))))
\t\t\t(property "Value" "ESP32-S3-DevKitC-1" (at 0 {num(body_bot - 2.54)} 0) (effects (font (size 1.27 1.27))))
\t\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(symbol "ESP32-S3-DevKitC-1_0_1"
\t\t\t\t(rectangle (start -25.4 {num(body_top)}) (end 25.4 {num(body_bot)})
\t\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))
\t\t\t)
\t\t\t(symbol "ESP32-S3-DevKitC-1_1_1"
{chr(10).join(pins)}
\t\t\t)
\t\t)"""


def _pin(electrical: str, x: float, y: float, angle: int, name: str, number: str) -> str:
    return (
        f'\t\t\t\t(pin {electrical} line (at {num(x)} {num(y)} {angle}) (length 2.54)\n'
        f'\t\t\t\t\t(name "{name}" (effects (font (size 1.016 1.016))))\n'
        f'\t\t\t\t\t(number "{number}" (effects (font (size 1.016 1.016)))))'
    )


class Sheet:
    def __init__(self, filename: str, title: str, paper: str, page: str) -> None:
        self.filename = filename
        self.title = title
        self.paper = paper
        self.page = page
        self.file_uuid = uid()
        self.sheet_uuid = uid()
        self.comps: list[dict] = []
        self.wires: list[tuple[float, float, float, float]] = []
        self.labels: list[tuple[str, float, float, int, str]] = []
        self.noconn: list[tuple[float, float]] = []
        self.junctions: set[tuple[float, float]] = set()
        self.notes: list[tuple[float, float, str]] = []
        self.used: set[str] = set()

    def comp(
        self,
        lib_id: str,
        ref: str,
        value: str,
        x: float,
        y: float,
        rot: int = 0,
        hide_value: bool = False,
    ) -> dict:
        self.used.add(lib_id)
        x, y = snap(x), snap(y)
        pins = {}
        for number, (px, py) in LIBS.pins[lib_id].items():
            rx, ry = kicad_delta(px, py, rot)
            pins[number] = (x + rx, y + ry)
        item = {
            "lib_id": lib_id,
            "ref": ref,
            "value": value,
            "x": x,
            "y": y,
            "rot": rot,
            "pins": pins,
            "hide_value": hide_value,
            "uuid": uid(),
        }
        self.comps.append(item)
        return item

    def pin(self, comp: dict, number: str) -> tuple[float, float]:
        return comp["pins"][number]

    def wire(self, x1: float, y1: float, x2: float, y2: float) -> None:
        x1, y1, x2, y2 = (snap(v) for v in (x1, y1, x2, y2))
        if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
            return
        if abs(x1 - x2) > 1e-6 and abs(y1 - y2) > 1e-6:
            self.wire(x1, y1, x2, y1)
            self.wire(x2, y1, x2, y2)
            return
        ends = tuple(sorted(((x1, y1), (x2, y2))))
        segment = (ends[0][0], ends[0][1], ends[1][0], ends[1][1])
        if segment not in self.wires:
            self.wires.append(segment)

    def label(self, name: str, x: float, y: float, angle: int = 0, shape: str = "bidirectional") -> None:
        self.labels.append((name, snap(x), snap(y), angle, shape))

    def flag(self, kind: str, name: str, x: float, y: float, rot: int = 0) -> dict:
        lib = {"gnd": "power:GND", "pwr": "power:PWR_FLAG", "+12V": "power:+12V", "+5V": "power:+5V", "+3V3": "power:+3V3"}[kind]
        ref = next_ref("#PWR")
        return self.comp(lib, ref, name, x, y, rot, hide_value=False)

    def gnd(self, x: float, y: float) -> None:
        self.flag("gnd", "GND", x, y, 0)

    def nc(self, x: float, y: float) -> None:
        self.noconn.append((snap(x), snap(y)))

    def note(self, x: float, y: float, text: str) -> None:
        self.notes.append((x, y, text))

    def stub(self, comp: dict, number: str, name: str, dx: float, shape: str = "bidirectional") -> None:
        x, y = self.pin(comp, number)
        end_x = x + dx
        self.wire(x, y, end_x, y)
        angle = 180 if dx < 0 else 0
        self.label(name, end_x, y, angle, shape)

    def render(self, root_uuid: str, path_prefix: str) -> str:
        self._junctions()
        instances_path = path_prefix
        lines = [
            "(kicad_sch",
            "\t(version 20231120)",
            '\t(generator "ecu-techgears")',
            '\t(generator_version "8.0")',
            f'\t(uuid "{self.file_uuid}")',
            f'\t(paper "{self.paper}")',
            "\t(title_block",
            f'\t\t(title "{self.title}")',
            '\t\t(date "2026-12-03")',
            '\t\t(rev "0.1")',
            '\t\t(company "TechGears")',
            '\t\t(comment 1 "pinout-s3-n8r2.md, lista-compras-final.md, fatos.md 2026-12-02 22:20")',
            '\t\t(comment 2 "Pino ou valor desconhecido: a confirmar")',
            "\t)",
            LIBS.lib_symbols(self.used),
        ]
        for comp in self.comps:
            lines.append(self._symbol(comp, instances_path))
        for x1, y1, x2, y2 in self.wires:
            lines.append(
                "\t(wire\n"
                f"\t\t(pts (xy {num(x1)} {num(y1)}) (xy {num(x2)} {num(y2)}))\n"
                "\t\t(stroke (width 0) (type default))\n"
                f'\t\t(uuid "{uid()}")\n'
                "\t)"
            )
        for name, x, y, angle, shape in self.labels:
            justify = "right" if angle == 180 else "left"
            lines.append(
                f'\t(global_label "{name}"\n'
                f"\t\t(shape {shape})\n"
                f"\t\t(at {num(x)} {num(y)} {angle})\n"
                f"\t\t(effects (font (size 1.27 1.27)) (justify {justify}))\n"
                f'\t\t(uuid "{uid()}")\n'
                '\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}"\n'
                f"\t\t\t(at {num(x)} {num(y)} 0)\n"
                "\t\t\t(effects (font (size 1.27 1.27)) (hide yes))\n"
                "\t\t)\n"
                "\t)"
            )
        for x, y in sorted(self.junctions):
            lines.append(
                "\t(junction\n"
                f"\t\t(at {num(x)} {num(y)})\n"
                "\t\t(diameter 0)\n"
                "\t\t(color 0 0 0 0)\n"
                f'\t\t(uuid "{uid()}")\n'
                "\t)"
            )
        for x, y in self.noconn:
            lines.append(f'\t(no_connect (at {num(x)} {num(y)}) (uuid "{uid()}"))')
        for x, y, text in self.notes:
            escaped = text.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(
                f'\t(text "{escaped}"\n'
                "\t\t(exclude_from_sim no)\n"
                f"\t\t(at {num(x)} {num(y)} 0)\n"
                "\t\t(effects (font (size 1.27 1.27)) (justify left))\n"
                f'\t\t(uuid "{uid()}")\n'
                "\t)"
            )
        page_path = "/" if path_prefix == f"/{root_uuid}" and False else path_prefix
        # Folha raiz usa path "/". Filha usa o uuid da raiz.
        if self.page == "1":
            inst = '\t\t(path "/" (page "1"))'
        else:
            inst = f'\t\t(path "/{root_uuid}" (page "{self.page}"))'
        lines.append("\t(sheet_instances\n" + inst + "\n\t)\n)")
        return "\n".join(lines) + "\n"

    def _symbol(self, comp: dict, instances_path: str) -> str:
        hide_ref = comp["ref"].startswith("#PWR")
        ref_hide = " (hide yes)" if hide_ref else ""
        value_hide = " (hide yes)" if comp["hide_value"] else ""
        rx, ry = comp["x"], comp["y"] + (4.5 if comp["rot"] % 180 == 90 else 6)
        vx, vy = comp["x"], comp["y"] - (4.5 if comp["rot"] % 180 == 90 else 6)
        if comp["lib_id"].startswith("power:"):
            rx, ry = comp["x"], comp["y"] - 3.2
            vx, vy = comp["x"] + 1.5, comp["y"] + 3.2
        pins = "\n".join(
            f'\t\t\t(pin "{number}" (uuid "{uid()}"))' for number in comp["pins"]
        )
        return (
            "\t(symbol\n"
            f'\t\t(lib_id "{comp["lib_id"]}")\n'
            f'\t\t(at {num(comp["x"])} {num(comp["y"])} {comp["rot"]})\n'
            "\t\t(unit 1)\n"
            "\t\t(exclude_from_sim no)\n"
            f'\t\t(in_bom {"no" if hide_ref else "yes"})\n'
            f'\t\t(on_board {"no" if hide_ref else "yes"})\n'
            "\t\t(dnp no)\n"
            f'\t\t(uuid "{comp["uuid"]}")\n'
            f'\t\t(property "Reference" "{comp["ref"]}" (at {num(rx)} {num(ry)} 0)\n'
            f"\t\t\t(effects (font (size 1.27 1.27)){ref_hide}))\n"
            f'\t\t(property "Value" "{comp["value"]}" (at {num(vx)} {num(vy)} 0)\n'
            f"\t\t\t(effects (font (size 1.27 1.27)){value_hide}))\n"
            f'\t\t(property "Footprint" "" (at {num(comp["x"])} {num(comp["y"])} 0)\n'
            "\t\t\t(effects (font (size 1.27 1.27)) (hide yes)))\n"
            f'\t\t(property "Datasheet" "~" (at {num(comp["x"])} {num(comp["y"])} 0)\n'
            "\t\t\t(effects (font (size 1.27 1.27)) (hide yes)))\n"
            f"{pins}\n"
            "\t\t(instances\n"
            f'\t\t\t(project "{PROJECT}"\n'
            f'\t\t\t\t(path "{instances_path}"\n'
            f'\t\t\t\t\t(reference "{comp["ref"]}")\n'
            "\t\t\t\t\t(unit 1)\n"
            "\t\t\t\t)\n"
            "\t\t\t)\n"
            "\t\t)\n"
            "\t)"
        )

    def _junctions(self) -> None:
        counts: dict[tuple[float, float], int] = {}
        for x1, y1, x2, y2 in self.wires:
            for point in ((x1, y1), (x2, y2)):
                counts[point] = counts.get(point, 0) + 1
        for point, count in counts.items():
            if count >= 3:
                self.junctions.add(point)


REFS: dict[str, int] = {}


def next_ref(prefix: str) -> str:
    REFS[prefix] = REFS.get(prefix, 0) + 1
    if prefix == "#PWR":
        return f"#PWR{REFS[prefix]:03d}"
    return f"{prefix}{REFS[prefix]}"


def series_h(sch: Sheet, lib: str, value: str, x: float, y: float) -> dict:
    """Peça horizontal, pino 1 à esquerda e pino 2 à direita (R, fusível, L)."""
    return sch.comp(lib, next_ref(value[:1] if False else _prefix(lib)), value, x, y, 90)


def _prefix(lib_id: str) -> str:
    return {
        "Device:R": "R",
        "Device:C": "C",
        "Device:C_Polarized": "C",
        "Device:D": "D",
        "Device:D_Schottky": "D",
        "Device:D_Zener": "D",
        "Device:D_TVS": "D",
        "Device:Fuse": "F",
        "Device:L": "L",
        "Device:Q_NPN_BCE": "Q",
        "Transistor_FET:IRLZ44N": "Q",
        "74xx:74HCT244": "U",
        "Regulator_Switching:LM2576HVT-5": "U",
        "Relay:Relay_SPDT": "K",
        "ECU:ESP32-S3-DevKitC-1": "U",
    }.get(lib_id, "J")


def hpart(sch: Sheet, lib_id: str, value: str, x: float, y: float, rot: int = 90) -> dict:
    return sch.comp(lib_id, next_ref(_prefix(lib_id)), value, x, y, rot)


def vpart(sch: Sheet, lib_id: str, value: str, x: float, y: float) -> dict:
    # 180 deixa o pino 1 em cima: + do capacitor, pull-up, catodo visual do desenho.
    return sch.comp(lib_id, next_ref(_prefix(lib_id)), value, x, y, 180)


def build_power(root_uuid: str) -> Sheet:
    sch = Sheet("alimentacao.kicad_sch", "1 Alimentacao e protecao", "A3", "2")
    y = 230
    # +12V_IG1 -> fusivel 5 A -> 1N5822 -> +12V protegido
    src_x = 30
    sch.label("+12V_IG1", src_x, y, 180, "input")
    fuse = hpart(sch, "Device:Fuse", "5A", 48, y)
    sch.wire(src_x, y, *sch.pin(fuse, "1"))
    # rot 180: pino 2 (anodo) a esquerda, pino 1 (catodo) a direita.
    diode = hpart(sch, "Device:D_Schottky", "1N5822", 78, y, 180)
    sch.wire(*sch.pin(fuse, "2"), *sch.pin(diode, "2"))
    rail_x = 105
    cath = sch.pin(diode, "1")
    sch.wire(*cath, rail_x, y)
    sch.label("+12V", rail_x + 2, y, 0, "output")
    sch.flag("pwr", "PWR_FLAG", rail_x, y, 0)
    sch.junctions.add((rail_x, y))

    # Capacitores de entrada comprados: 2200 uF 35 V, um em cada modulo.
    for index, cap_x in enumerate((125, 155)):
        cap = vpart(sch, "Device:C_Polarized", "2200uF 35V", cap_x, y - 12)
        sch.wire(rail_x, y, cap_x, y)
        sch.wire(cap_x, y, *sch.pin(cap, "1"))
        sch.wire(*sch.pin(cap, "2"), cap_x, y - 28)
        sch.gnd(cap_x, y - 28)
    # TVS bidirecional no 12 V protegido.
    tvs = vpart(sch, "Device:D_TVS", "P6KE24CA", 185, y - 12)
    sch.wire(rail_x, y, 185, y)
    sch.wire(185, y, *sch.pin(tvs, "1"))
    sch.wire(*sch.pin(tvs, "2"), 185, y - 28)
    sch.gnd(185, y - 28)

    sch.note(
        25,
        250,
        "D1 1N5822 em serie: bateria invertida. D2 P6KE24CA bidirecional para GND.\\n"
        "C1 e C2 2200 uF 35 V seguram a queda na partida. Este 12 V protegido\\n"
        "nao alimenta bico, bobina nem IACV (fusivel e rele do carro).",
    )

    def buck(origin_x: float, origin_y: float, out_name: str, with_fuse: bool) -> None:
        reg = hpart(sch, "Regulator_Switching:LM2576HVT-5", "LM2576HV-5", origin_x, origin_y, 0)
        vin = sch.pin(reg, "1")
        sch.wire(rail_x, y, rail_x, vin[1])
        sch.wire(rail_x, vin[1], *vin)
        on_off = sch.pin(reg, "5")
        sch.wire(*on_off, on_off[0], on_off[1] - 12)
        sch.gnd(on_off[0], on_off[1] - 12)
        gnd_pin = sch.pin(reg, "3")
        sch.wire(*gnd_pin, gnd_pin[0], origin_y - 28)
        sch.gnd(gnd_pin[0], origin_y - 28)
        switch = sch.pin(reg, "2")
        inductor = hpart(sch, "Device:L", "100uH a confirmar", switch[0] + 18, switch[1])
        sch.wire(*switch, *sch.pin(inductor, "1"))
        vout = sch.pin(inductor, "2")
        # Catodo (pino 1) no no de chave, anodo (pino 2) no GND.
        catch = hpart(sch, "Device:D_Schottky", "1N5822 a confirmar", switch[0] + 8, switch[1] - 10, 90)
        sch.wire(*switch, sch.pin(catch, "1")[0], switch[1])
        sch.wire(sch.pin(catch, "1")[0], switch[1], *sch.pin(catch, "1"))
        sch.wire(*sch.pin(catch, "2"), sch.pin(catch, "2")[0], origin_y - 28)
        sch.gnd(sch.pin(catch, "2")[0], origin_y - 28)
        fb = sch.pin(reg, "4")
        end_x = vout[0] + (16 if with_fuse else 8)
        if with_fuse:
            fuse_out = hpart(sch, "Device:Fuse", "0.5A", vout[0] + 14, vout[1])
            sch.wire(*vout, *sch.pin(fuse_out, "1"))
            end = sch.pin(fuse_out, "2")
            sch.label(out_name, end[0] + 4, end[1], 0, "output")
            sch.wire(*end, end[0] + 4, end[1])
            cap_x = end[0]
            cap_y_top = end[1]
        else:
            sch.label(out_name, end_x, vout[1], 0, "output")
            sch.wire(*vout, end_x, vout[1])
            sch.flag("pwr", "PWR_FLAG", end_x, vout[1])
            cap_x = vout[0]
            cap_y_top = vout[1]
        cap = vpart(sch, "Device:C", "100uF a confirmar", cap_x, cap_y_top - 12)
        sch.wire(cap_x, cap_y_top, *sch.pin(cap, "1"))
        sch.wire(*sch.pin(cap, "2"), cap_x, origin_y - 28)
        sch.gnd(cap_x, origin_y - 28)
        # FB no +5 V de saida (versao fixa de 5 V).
        sch.wire(*fb, fb[0] + 6, fb[1])
        sch.wire(fb[0] + 6, fb[1], fb[0] + 6, cap_y_top)
        sch.wire(fb[0] + 6, cap_y_top, cap_x, cap_y_top)

    buck(230, 200, "+5V", False)
    buck(230, 120, "+5V_SENS", True)

    # MRLY E7: transistor no IG1, sem GPIO.
    base_r = hpart(sch, "Device:R", "1k a confirmar", 48, 175)
    sch.wire(src_x, y, src_x, 175)
    sch.wire(src_x, 175, *sch.pin(base_r, "1"))
    # rot 180: coletor para cima, emissor para baixo, base a direita.
    q = hpart(sch, "Device:Q_NPN_BCE", "NPN a confirmar", 90, 175, 180)
    sch.wire(*sch.pin(base_r, "2"), *sch.pin(q, "1"))
    emitter = sch.pin(q, "3")
    sch.wire(*emitter, emitter[0], emitter[1] - 8)
    sch.gnd(emitter[0], emitter[1] - 8)
    collector = sch.pin(q, "2")
    sch.wire(*collector, collector[0], collector[1] + 8)
    sch.label("MRLY", collector[0] + 6, collector[1] + 8, 0, "output")
    sch.wire(collector[0], collector[1] + 8, collector[0] + 6, collector[1] + 8)
    sch.note(25, 145, "Q do MRLY (E7) aterra o rele principal direto no IG1.\\nO tipo do transistor esta a confirmar. Nao usa GPIO.")
    sch.note(
        25,
        40,
        "U1 e U2: simbolo LM2576HVT-5 (60 V, 5 V fixo). O que se compra e o modulo MakerHero.\\n"
        "L, diodo de roda livre e capacitor de saida ja vem no modulo. 100 uH e 100 uF sao\\n"
        "o exemplo do datasheet, a confirmar no modulo. +5V vai ao DevKit e ao 74HCT244.\\n"
        "+5V_SENS passa pelo fusivel de 0,5 A e alimenta MAP e TPS.",
    )
    sch.gnd(20, 30)
    sch.flag("pwr", "PWR_FLAG", 20, 30, 0)
    return sch


def divider_channel(sch: Sheet, x: float, y: float, sig: str, adc: str, pullup_3v3: bool) -> None:
    # Termistor: um so nome. O segundo label no mesmo no vira multiple_net_names.
    sch.label(adc if pullup_3v3 else sig, x, y, 180, "input")
    if pullup_3v3:
        res = vpart(sch, "Device:R", "10k", x + 20, y + 10)
        sch.wire(x, y, x + 20, y)
        sch.wire(x + 20, y, *sch.pin(res, "2"))
        top = sch.pin(res, "1")
        sch.wire(*top, top[0], top[1] + 6)
        plus = sch.flag("+3V3", "+3V3", top[0], top[1] + 6, 0)
        node = (x + 20, y)
    else:
        res = hpart(sch, "Device:R", "10k", x + 18, y)
        sch.wire(x, y, *sch.pin(res, "1"))
        node = sch.pin(res, "2")
        shunt = vpart(sch, "Device:R", "10k", node[0], node[1] - 12)
        sch.wire(*node, *sch.pin(shunt, "1"))
        low = sch.pin(shunt, "2")
        sch.wire(*low, low[0], y - 28)
        sch.gnd(low[0], y - 28)
    zener = hpart(sch, "Device:D_Zener", "1N4728", node[0] + 12, node[1] - 10, 90)
    # Pino 1 e o catodo, pino 2 e o anodo.
    cathode = sch.pin(zener, "1")
    sch.wire(*node, cathode[0], node[1])
    sch.wire(cathode[0], node[1], *cathode)
    anode = sch.pin(zener, "2")
    sch.wire(*anode, anode[0], y - 28)
    sch.gnd(anode[0], y - 28)
    if not pullup_3v3:
        sch.label(adc, node[0] + 22, node[1], 0, "output")
    sch.wire(*node, node[0] + 22, node[1])
    sch.junctions.add(node)


def build_analog(root_uuid: str) -> Sheet:
    sch = Sheet("analogicas.kicad_sch", "2 Entradas analogicas", "A3", "3")
    channels = [
        (250, "MAP_SIG", "MAP_IN", False, "MAP 0-5 V, pino Honda a confirmar. GPIO 1"),
        (205, "TPS_SIG", "TPS_IN", False, "TPS 0-5 V, pino Honda a confirmar. GPIO 2"),
        (160, "WB_SIG", "WB_IN", False, "Wideband 0-5 V, kit RT LSU 4.9, nao e pino Honda. GPIO 6"),
        (115, "CLT_SIG", "CLT_IN", True, "CLT termistor ECT B8. Pull-up 10k a 3,3 V. GPIO 4"),
        (70, "IAT_SIG", "IAT_IN", True, "IAT termistor B17. Pull-up 10k a 3,3 V. GPIO 5"),
    ]
    for y, sig, adc, pullup, caption in channels:
        divider_channel(sch, 40, y, sig, adc, pullup)
        sch.note(230, y + 2, caption)
    sch.note(
        25,
        40,
        "MAP, TPS e wideband: serie 10k, 10k para GND, zener 1N4728 no no do ADC.\\n"
        "5 V no sensor vira 2,5 V, abaixo do teto de cerca de 2,8 V do ADC1.\\n"
        "CLT e IAT nao levam o segundo divisor: o termistor esta no carro e o pull-up e em 3,3 V (fatos).\\n"
        "+5V_SENS, com fusivel de 0,5 A, alimenta MAP e TPS na folha dos conectores.",
    )
    return sch


def build_ckp(root_uuid: str) -> Sheet:
    sch = Sheet("ckp-cmp.kicad_sch", "3 CKP e CMP", "A3", "4")
    for y, sig, adc, caption in (
        (200, "CKP_SIG", "CKP_IN", "CKP Hall A7, fio azul. GPIO 7. Alimentacao do sensor: a confirmar."),
        (120, "CMP_SIG", "CMP_IN", "CMP Hall A26, fio verde. GPIO 8. Alimentacao do sensor: a confirmar."),
    ):
        sch.label(sig, 35, y, 180, "input")
        series = hpart(sch, "Device:R", "1k a confirmar", 55, y)
        sch.wire(35, y, *sch.pin(series, "1"))
        node = sch.pin(series, "2")
        pull = vpart(sch, "Device:R", "10k", node[0], node[1] + 12)
        sch.wire(*node, *sch.pin(pull, "2"))
        top = sch.pin(pull, "1")
        sch.flag("+3V3", "+3V3", top[0], top[1] + 6)
        sch.wire(*top, top[0], top[1] + 6)
        zener = hpart(sch, "Device:D_Zener", "1N4728", node[0] + 14, node[1] - 10, 90)
        cathode = sch.pin(zener, "1")
        sch.wire(*node, cathode[0], node[1])
        sch.wire(cathode[0], node[1], *cathode)
        anode = sch.pin(zener, "2")
        sch.wire(*anode, anode[0], y - 28)
        sch.gnd(anode[0], y - 28)
        cap = vpart(sch, "Device:C", "10nF a confirmar", node[0] + 28, node[1] - 12)
        sch.wire(*node, sch.pin(cap, "1")[0], node[1])
        sch.wire(sch.pin(cap, "1")[0], node[1], *sch.pin(cap, "1"))
        sch.wire(*sch.pin(cap, "2"), sch.pin(cap, "2")[0], y - 28)
        sch.gnd(sch.pin(cap, "2")[0], y - 28)
        sch.label(adc, node[0] + 42, node[1], 0, "output")
        sch.wire(*node, node[0] + 42, node[1])
        sch.junctions.add(node)
        sch.note(250, y, caption)
    sch.note(
        25,
        45,
        "Hall de 3 fios, coletor aberto: pull-up em 3,3 V, zener e filtro.\\n"
        "O filtro (1k e 10 nF) esta a confirmar. Os 12 V do sensor vem do carro, nao desta folha.",
    )
    return sch


def low_side(sch: Sheet, x: float, y: float, gpio: str, out: str, fly_net: str) -> None:
    sch.label(gpio, x, y, 180, "input")
    gate_r = hpart(sch, "Device:R", "100", x + 18, y)
    sch.wire(x, y, *sch.pin(gate_r, "1"))
    gate = sch.pin(gate_r, "2")
    pulldown = vpart(sch, "Device:R", "10k", gate[0], gate[1] - 12)
    sch.wire(*gate, *sch.pin(pulldown, "1"))
    low = sch.pin(pulldown, "2")
    sch.wire(*low, low[0], y - 36)
    sch.gnd(low[0], y - 36)
    fet = hpart(sch, "Transistor_FET:IRLZ44N", "IRLZ44N", gate[0] + 16, y, 0)
    sch.wire(*gate, *sch.pin(fet, "1"))
    source = sch.pin(fet, "3")
    sch.wire(*source, source[0], y - 36)
    sch.gnd(source[0], y - 36)
    drain = sch.pin(fet, "2")
    sch.label(out, drain[0] + 16, drain[1], 0, "output")
    sch.wire(*drain, drain[0] + 16, drain[1])
    # Pino 1 catodo para o +12 V, pino 2 anodo no dreno.
    diode = hpart(sch, "Device:D", "1N4007", drain[0] + 10, drain[1] + 3.81, 90)
    anode = sch.pin(diode, "2")
    sch.wire(*drain, anode[0], drain[1])
    sch.wire(anode[0], drain[1], *anode)
    cathode = sch.pin(diode, "1")
    sch.wire(*cathode, cathode[0], cathode[1] + 6)
    sch.label(fly_net, cathode[0] + 4, cathode[1] + 6, 0, "input")
    sch.wire(cathode[0], cathode[1] + 6, cathode[0] + 4, cathode[1] + 6)
    sch.junctions.add(gate)
    sch.junctions.add(drain)


def build_injectors(root_uuid: str) -> Sheet:
    sch = Sheet("bicos.kicad_sch", "4 Bicos", "A3", "5")
    for index, gpio in enumerate((9, 10, 11, 12)):
        low_side(sch, 30, 240 - index * 52, f"INJ{index + 1}_GPIO", f"INJ{index + 1}", "+12V_IGP")
    sch.note(
        25,
        30,
        "Quatro IRLZ44N em low-side. 100 ohm na porta, pull-down de 10k, 1N4007 no pico.\\n"
        "O +12V_IGP do bico vem do rele do carro, nao da nossa regua de 5 A.\\n"
        "Pino Honda de cada bico: a confirmar. Ohms do bico (manual 10-13): a confirmar. GPIO 9 a 12.",
    )
    return sch


def build_coils(root_uuid: str) -> Sheet:
    sch = Sheet("bobinas.kicad_sch", "5 Bobinas", "A3", "6")
    ic = hpart(sch, "74xx:74HCT244", "74HCT244", 150, 160, 0)
    vcc = sch.pin(ic, "20")
    sch.wire(*vcc, vcc[0], vcc[1] + 8)
    sch.flag("+5V", "+5V", vcc[0], vcc[1] + 8)
    gnd = sch.pin(ic, "10")
    sch.wire(*gnd, gnd[0], gnd[1] - 8)
    sch.gnd(gnd[0], gnd[1] - 8)
    # /2OE em +5 V, no proprio pino. Um fio longo ate o VCC cruzaria as entradas.
    oe2 = sch.pin(ic, "19")
    sch.wire(*oe2, oe2[0] - 12, oe2[1])
    sch.flag("+5V", "+5V", oe2[0] - 12, oe2[1])
    for number in ("11", "13", "15", "17"):
        pin = sch.pin(ic, number)
        sch.wire(*pin, pin[0] - 8, pin[1])
        sch.gnd(pin[0] - 8, pin[1])
    for number in ("3", "5", "7", "9"):
        sch.nc(*sch.pin(ic, number))
    # /1OE no GPIO 38, pull-up de 10k para 5 V.
    oe = sch.pin(ic, "1")
    pull = vpart(sch, "Device:R", "10k", oe[0] - 16, oe[1] + 10)
    sch.wire(*oe, oe[0] - 16, oe[1])
    sch.wire(oe[0] - 16, oe[1], *sch.pin(pull, "2"))
    top = sch.pin(pull, "1")
    sch.wire(*top, top[0], top[1] + 6)
    sch.flag("+5V", "+5V", top[0], top[1] + 6)
    sch.label("OE_COILS", oe[0] - 28, oe[1], 180, "input")
    sch.wire(oe[0] - 16, oe[1], oe[0] - 28, oe[1])
    sch.junctions.add((oe[0] - 16, oe[1]))
    pairs = (("2", "18", 1), ("4", "16", 2), ("6", "14", 3), ("8", "12", 4))
    for in_pin, out_pin, index in pairs:
        pin_in = sch.pin(ic, in_pin)
        # Os pinos ficam a 2,54 mm. Um pull-down em cada um curto-circuita o vizinho.
        sch.label(f"IGN{index}_GPIO", pin_in[0] - 16, pin_in[1], 180, "input")
        sch.wire(*pin_in, pin_in[0] - 16, pin_in[1])
        pin_out = sch.pin(ic, out_pin)
        sch.label(f"IGN{index}", pin_out[0] + 12, pin_out[1], 0, "output")
        sch.wire(*pin_out, pin_out[0] + 12, pin_out[1])
    sch.note(
        25,
        40,
        "74HCT244, nao 74HC244. VCC em 5 V. /OE (pino 1) no GPIO 38, pull-up de 10k para 5 V:\\n"
        "as bobinas nascem desligadas e o firmware so habilita depois de sincronizar (2026-12-02 22:20).\\n"
        "Metade B parada: /2OE em 5 V e entradas em GND. Saidas: IGN1 A30, IGN2 A29, IGN3 A28, IGN4 A27.\\n"
        "GPIO 13, 14, 21 e 47. O 12 V da bobina e o fusivel do carro, nao esta nesta folha.",
    )
    return sch


def build_aux(root_uuid: str) -> Sheet:
    sch = Sheet("auxiliares.kicad_sch", "6 Auxiliares", "A3", "7")
    low_side(sch, 25, 250, "PUMP_GPIO", "PUMP", "+12V_IGP")
    low_side(sch, 25, 198, "FAN_GPIO", "FAN", "+12V_IGP")
    low_side(sch, 25, 146, "IACV_GPIO", "IACV", "+12V_IGP")
    low_side(sch, 25, 94, "NEP_GPIO", "NEP", "+12V_IGP")
    sch.note(200, 250, "Bomba FPR E10. GPIO 17. Relé do carro.")
    sch.note(200, 198, "Ventoinha FANC B6. GPIO 40. Relé do carro.")
    sch.note(200, 146, "IACV A12, PWM. GPIO 15. Frequencia a confirmar.")
    sch.note(200, 94, "NEP E26, fio azul. GPIO 16. Pulsos por volta a confirmar.")

    # VTEC: MOSFET puxa a bobina do rele JD1914; o contato manda +12V protegido ao B15.
    y = 42
    sch.label("VTEC_GPIO", 25, y, 180, "input")
    gate_r = hpart(sch, "Device:R", "100", 43, y)
    sch.wire(25, y, *sch.pin(gate_r, "1"))
    gate = sch.pin(gate_r, "2")
    pulldown = vpart(sch, "Device:R", "10k", gate[0], gate[1] - 10)
    sch.wire(*gate, *sch.pin(pulldown, "1"))
    sch.wire(*sch.pin(pulldown, "2"), gate[0], y - 28)
    sch.gnd(gate[0], y - 28)
    fet = hpart(sch, "Transistor_FET:IRLZ44N", "IRLZ44N", gate[0] + 16, y, 0)
    sch.wire(*gate, *sch.pin(fet, "1"))
    source = sch.pin(fet, "3")
    sch.wire(*source, source[0], y - 28)
    sch.gnd(source[0], y - 28)
    drain = sch.pin(fet, "2")
    relay = hpart(sch, "Relay:Relay_SPDT", "JD1914", drain[0] + 28, y + 6, 0)
    sch.wire(*drain, *sch.pin(relay, "A2"))
    coil_top = sch.pin(relay, "A1")
    sch.wire(*coil_top, coil_top[0], coil_top[1] + 8)
    sch.label("+12V", coil_top[0] + 4, coil_top[1] + 8, 0, "input")
    sch.wire(coil_top[0], coil_top[1] + 8, coil_top[0] + 4, coil_top[1] + 8)
    diode = hpart(sch, "Device:D", "1N4007", drain[0] + 12, drain[1] + 3.81, 90)
    sch.wire(*drain, sch.pin(diode, "2")[0], drain[1])
    sch.wire(sch.pin(diode, "2")[0], drain[1], *sch.pin(diode, "2"))
    sch.wire(*sch.pin(diode, "1"), coil_top[0], coil_top[1] + 8)
    common = sch.pin(relay, "11")
    normally_open = sch.pin(relay, "14")
    normally_closed = sch.pin(relay, "12")
    sch.nc(*normally_closed)
    sch.wire(*common, common[0] + 10, common[1])
    sch.label("+12V", common[0] + 12, common[1], 0, "input")
    sch.wire(common[0] + 10, common[1], common[0] + 12, common[1])
    sch.label("VTEC", normally_open[0] + 12, normally_open[1], 0, "output")
    sch.wire(*normally_open, normally_open[0] + 12, normally_open[1])
    sch.note(
        250,
        70,
        "VTEC VTS B15, high-side. GPIO 18, rele JD1914.\\n"
        "Contato: +12V protegido para o solenoide. Pino 87a (NC, pino 12) sem uso.\\n"
        "Bobina do rele no mesmo 12 V, depois da protecao e antes do regulador.",
    )
    return sch


def build_mcu(root_uuid: str) -> Sheet:
    sch = Sheet("esp32-s3.kicad_sch", "7 ESP32-S3 DevKitC-1 N8R2", "A3", "8")
    # Garante os pinos do simbolo antes de colocar a peca.
    esp_symbol()
    mcu = hpart(sch, "ECU:ESP32-S3-DevKitC-1", "ESP32-S3 DevKitC-1 N8R2", 180, 175, 0)
    for number, _name, net in ESP_LEFT:
        sch.stub(mcu, number, net, -18, "input")
    for number, _name, net in ESP_RIGHT:
        sch.stub(mcu, number, net, 18, "output")
    five = sch.pin(mcu, "5V")
    sch.wire(*five, five[0], five[1] - 8)
    sch.flag("+5V", "+5V", five[0], five[1] - 8, 180)
    three = sch.pin(mcu, "3V3")
    sch.wire(*three, three[0], three[1] - 8)
    sch.flag("+3V3", "+3V3", three[0], three[1] - 8, 180)
    ground = sch.pin(mcu, "GND")
    sch.wire(*ground, ground[0], ground[1] - 8)
    sch.gnd(ground[0], ground[1] - 8)
    sch.note(
        25,
        30,
        "DevKitC-1 N8R2: o modulo faz o 3,3 V a partir do +5V. 23 GPIO (2026-12-02 22:20).\\n"
        "UART1 para a tela Waveshare: GPIO 41 TX e GPIO 42 RX, so TX, RX e GND, em 3,3 V.\\n"
        "Se a serigrafia mostrar o LED no GPIO 38 (DevKit v1.1), o /OE passa para o GPIO 48.",
    )
    return sch


def add_connector(sch: Sheet, x: float, y: float, title: str, nets: list[str]) -> None:
    count = len(nets)
    lib = f"Connector_Generic:Conn_01x0{count}"
    conn = hpart(sch, lib, title, x, y, 0)
    for index, net in enumerate(nets, start=1):
        px, py = sch.pin(conn, str(index))
        sch.label(net, px - 4, py, 180, "bidirectional")
        sch.wire(px, py, px - 4, py)
    sch.note(x - 20, y + 12, title)


def build_connectors(root_uuid: str) -> Sheet:
    sch = Sheet("conectores.kicad_sch", "8 Conectores do chicote", "A2", "9")
    columns = [
        (70, "J alimentacao", [
            ("+12V IG1 E9", ["+12V_IG1", "GND", "MRLY"]),
        ]),
    ]
    # Posicionamento em grade. O valor do conector leva o nome Honda.
    items = [
        ("IG1 E9 / GND / MRLY E7", ["+12V_IG1", "GND", "MRLY"]),
        ("MAP a confirmar", ["MAP_SIG", "+5V_SENS", "GND"]),
        ("TPS a confirmar", ["TPS_SIG", "+5V_SENS", "GND"]),
        ("CLT ECT B8", ["CLT_IN", "GND"]),
        ("IAT B17", ["IAT_IN", "GND"]),
        ("Wideband kit RT", ["WB_SIG", "GND"]),
        ("CKP A7", ["CKP_SIG", "GND"]),
        ("CMP A26", ["CMP_SIG", "GND"]),
        ("Bico 1 a confirmar", ["+12V_IGP", "INJ1"]),
        ("Bico 2 a confirmar", ["+12V_IGP", "INJ2"]),
        ("Bico 3 a confirmar", ["+12V_IGP", "INJ3"]),
        ("Bico 4 a confirmar", ["+12V_IGP", "INJ4"]),
        ("Bobina 1 A30", ["IGN1", "GND", "+12V_COIL"]),
        ("Bobina 2 A29", ["IGN2", "GND", "+12V_COIL"]),
        ("Bobina 3 A28", ["IGN3", "GND", "+12V_COIL"]),
        ("Bobina 4 A27", ["IGN4", "GND", "+12V_COIL"]),
        ("Bomba FPR E10", ["PUMP"]),
        ("Ventoinha FANC B6", ["FAN"]),
        ("IACV A12", ["IACV"]),
        ("NEP E26", ["NEP"]),
        ("VTEC VTS B15", ["VTEC"]),
        ("Tela UART 3V3", ["UART_TX", "UART_RX", "GND"]),
    ]
    for index, (title, nets) in enumerate(items):
        column = index // 8
        row = index % 8
        x = 90 + column * 180
        y = 360 - row * 42
        count = len(nets)
        lib = f"Connector_Generic:Conn_01x0{count}"
        conn = hpart(sch, lib, title, x, y, 0)
        for pin_index, net in enumerate(nets, start=1):
            px, py = sch.pin(conn, str(pin_index))
            sch.label(net, px - 6, py, 180, "passive")
            sch.wire(px, py, px - 6, py)
    sch.note(
        30,
        30,
        "Engates do chicote cortado (~30 fios, kit JAVORINE). Cada nome de net e o mesmo das outras folhas.\\n"
        "+12V_COIL e o 12 V do fusivel do carro nas bobinas. +12V_IGP e o 12 V dos bicos e da IACV, tambem do carro.\\n"
        "MAP, TPS e os quatro bicos: pino Honda a confirmar. A tela so leva TX, RX e GND, em 3,3 V.",
    )
    return sch


def build_root(sheets: list[Sheet], root_uuid: str) -> str:
    lines = [
        "(kicad_sch",
        "\t(version 20231120)",
        '\t(generator "ecu-techgears")',
        '\t(generator_version "8.0")',
        f'\t(uuid "{root_uuid}")',
        '\t(paper "A2")',
        "\t(title_block",
        '\t\t(title "ECU TechGears — esquematico hierarquico")',
        '\t\t(date "2026-12-03")',
        '\t\t(rev "0.1")',
        '\t\t(company "TechGears")',
        '\t\t(comment 1 "ESP32-S3 DevKitC-1 N8R2. 23 GPIO. /OE das bobinas no GPIO 38.")',
        '\t\t(comment 2 "Nets globais. Alimentacao por power flag, sem fio longo entre folhas.")',
        "\t)",
        "\t(lib_symbols)",
    ]
    for index, sheet in enumerate(sheets):
        column = index // 4
        row = index % 4
        x = 40 + column * 280
        y = 360 - row * 80
        lines.append(
            "\t(sheet\n"
            f"\t\t(at {num(x)} {num(y)})\n"
            "\t\t(size 220 55)\n"
            "\t\t(fields_autoplaced yes)\n"
            "\t\t(stroke (width 0.1524) (type solid))\n"
            "\t\t(fill (color 0 0 0 0.0000))\n"
            f'\t\t(uuid "{sheet.sheet_uuid}")\n'
            f'\t\t(property "Sheetname" "{sheet.title}"\n'
            f"\t\t\t(at {num(x)} {num(y + 57)} 0)\n"
            "\t\t\t(effects (font (size 1.27 1.27)) (justify left bottom)))\n"
            f'\t\t(property "Sheetfile" "{sheet.filename}"\n'
            f"\t\t\t(at {num(x)} {num(y - 2)} 0)\n"
            "\t\t\t(effects (font (size 1.27 1.27)) (justify left top)))\n"
            "\t\t(instances\n"
            f'\t\t\t(project "{PROJECT}"\n'
            f'\t\t\t\t(path "/{root_uuid}"\n'
            f'\t\t\t\t\t(page "{sheet.page}")\n'
            "\t\t\t\t)\n"
            "\t\t\t)\n"
            "\t\t)\n"
            "\t)"
        )
    lines.append(
        '\t(text "As folhas conversam por label global (MAP_IN, INJ1, IGN1, OE_COILS, +12V, +5V, +5V_SENS, +3V3, GND).\\n'
        "Nao ha fio de uma folha ate a outra. Pino Honda sem numero fica no valor do conector como a confirmar.\\n"
        "Fontes: pinout-s3-n8r2.md, lista-compras-final.md e fatos.md. Vale 2026-12-02 22:20."
        '"\n'
        "\t\t(exclude_from_sim no)\n"
        "\t\t(at 40 40 0)\n"
        "\t\t(effects (font (size 1.27 1.27)) (justify left))\n"
        f'\t\t(uuid "{uid()}")\n'
        "\t)"
    )
    lines.append('\t(sheet_instances\n\t\t(path "/" (page "1"))\n\t)\n)')
    return "\n".join(lines) + "\n"


def project_file() -> str:
    return """{
  "board": { "design_settings": { "defaults": { "board_outline_line_width": 0.1 } } },
  "meta": { "filename": "ecu-techgears.kicad_pro", "version": 1 },
  "schematic": {
    "drawing": { "dashed_lines_margin": 0.0, "intersheets_ref_own_page": false, "intersheets_ref_prefix": "", "intersheets_ref_short": false, "intersheets_ref_show": false, "intersheets_ref_suffix": "", "operating_point_overlay_i_precision": 3, "operating_point_overlay_i_range": "~A", "operating_point_overlay_v_precision": 3, "operating_point_overlay_v_range": "~V" }
  }
}
"""


def main() -> None:
    if not LIB_DIR.exists():
        raise SystemExit(f"bibliotecas KiCad nao encontradas em {LIB_DIR}")
    for lib_id, filename in LIB_FILES.items():
        if filename:
            LIBS.load(lib_id)
    embedded = esp_symbol()
    library_symbol = embedded.replace('(symbol "ECU:ESP32-S3-DevKitC-1"', '(symbol "ESP32-S3-DevKitC-1"', 1)
    (ROOT / "ecu.kicad_sym").write_text(
        "(kicad_symbol_lib (version 20231120) (generator \"ecu-techgears\")\n"
        + library_symbol
        + "\n)\n",
        encoding="utf-8",
    )
    (ROOT / "sym-lib-table").write_text(
        "(sym_lib_table\n"
        "  (version 7)\n"
        "  (lib (name \"ECU\")(type \"KiCad\")(uri \"${KIPRJMOD}/ecu.kicad_sym\")(options \"\")(descr \"ECU TechGears\"))\n"
        ")\n",
        encoding="utf-8",
    )
    root_uuid = uid()
    builders = [
        build_power,
        build_analog,
        build_ckp,
        build_injectors,
        build_coils,
        build_aux,
        build_mcu,
        build_connectors,
    ]
    sheets = [builder(root_uuid) for builder in builders]
    root_text = build_root(sheets, root_uuid)
    (ROOT / "ecu-techgears.kicad_sch").write_text(root_text, encoding="utf-8")
    (ROOT / "ecu-techgears.kicad_pro").write_text(project_file(), encoding="utf-8")
    for sheet in sheets:
        path = f"/{root_uuid}/{sheet.sheet_uuid}"
        (ROOT / sheet.filename).write_text(sheet.render(root_uuid, path), encoding="utf-8")
        print(sheet.filename, "pecas", len(sheet.comps))
    print("raiz", root_uuid)


if __name__ == "__main__":
    main()
