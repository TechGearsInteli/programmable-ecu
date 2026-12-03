"""Gera os esquemáticos da ECU (ESP32-S3 DevKitC-1 N8R2).

Fontes, e a linha mais recente de fatos.md prevalece:
  docs/docs/pinout-s3-n8r2.md
  docs/docs/lista-compras-final.md
  docs/docs/fatos.md  (última linha: 02/12/2026 22:20)

Pino Honda sem número nessas fontes sai como "a confirmar no carro".
Não inventa valor de peça que a lista não tenha: o divisor analógico
usa 10 kΩ / 10 kΩ (2,5 V em 5 V), abaixo do teto de ~2,8 V do ADC1.

Uso:
  python docs/diagramas/gerar_esquematicos.py
Dependência: schemdraw >= 0.23 (matplotlib para o PNG).
"""

from __future__ import annotations

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

OUT = Path(__file__).resolve().parent
FONTE = "DejaVu Sans"
NOTA = (
    "Fontes: pinout-s3-n8r2.md, lista-compras-final.md e fatos.md "
    "(vale 02/12/2026 22:20). Pino Honda sem número: a confirmar no carro."
)


def novo() -> schemdraw.Drawing:
    d = schemdraw.Drawing(show=False)
    d.config(unit=2.4, fontsize=11, font=FONTE, bgcolor="white", lw=1.4)
    return d


def finalizar(d: schemdraw.Drawing, titulo: str, stem: str, nota: str = NOTA) -> None:
    caixa = d.get_bbox()
    meio = (caixa.xmin + caixa.xmax) / 2
    d += elm.Label().at((meio, caixa.ymax + 0.85)).label(titulo, fontsize=15)
    d += (
        elm.Label()
        .at((caixa.xmin, caixa.ymin - 0.55))
        .label(nota, fontsize=8, halign="left", valign="top")
    )
    d.save(str(OUT / f"{stem}.svg"), transparent=False)
    d.save(str(OUT / f"{stem}.png"), transparent=False, dpi=150)


def pino(
    nome: str,
    numero: str,
    lado: str,
    ancora: str,
    *,
    invert: bool = False,
    slot: str | None = None,
) -> elm.IcPin:
    return elm.IcPin(
        name=nome,
        pin=numero,
        side=lado,
        anchorname=ancora,
        invert=invert,
        slot=slot,
        lblsize=11,
        pinlblsize=10,
    )


def nome_acima(d: schemdraw.Drawing, bloco: elm.Element, texto: str) -> None:
    """O .label() do Ic cai no meio da caixa e cobre o nome dos pinos."""
    caixa = bloco.get_bbox(transform=True)
    meio = (caixa.xmin + caixa.xmax) / 2
    d += elm.Label().at((meio, caixa.ymax + 0.4)).label(texto, loc="top", fontsize=11)


def visao_geral() -> None:
    """Bloco do ESP do motor e os 22 GPIOs. A tela é outra placa, na UART."""
    entradas = [
        ("map", "MAP", "1", "MAP  0–5 V   ·   a confirmar no carro"),
        ("tps", "TPS", "2", "TPS  0–5 V   ·   a confirmar no carro"),
        ("clt", "CLT", "4", "CLT  termistor\nECT  B8"),
        ("iat", "IAT", "5", "IAT  termistor\nB17"),
        ("wb", "WB", "6", "wideband  0–5 V\nkit RT LSU 4.9"),
        ("ckp", "CKP", "7", "CKP  Hall\nA7  fio azul"),
        ("cmp", "CMP", "8", "CMP  Hall\nA26  fio verde"),
    ]
    saidas = [
        ("inj1", "INJ1", "9", "bico 1  IRLZ44N   ·   a confirmar no carro"),
        ("inj2", "INJ2", "10", "bico 2  IRLZ44N   ·   a confirmar no carro"),
        ("inj3", "INJ3", "11", "bico 3  IRLZ44N   ·   a confirmar no carro"),
        ("inj4", "INJ4", "12", "bico 4  IRLZ44N   ·   a confirmar no carro"),
        ("ign1", "IGN1", "13", "bobina 1  74HCT244\nIGPLS1  A30"),
        ("ign2", "IGN2", "14", "bobina 2  74HCT244\nIGPLS2  A29"),
        ("ign3", "IGN3", "21", "bobina 3  74HCT244\nIGPLS3  A28"),
        ("ign4", "IGN4", "47", "bobina 4  74HCT244\nIGPLS4  A27"),
        ("iacv", "IACV", "15", "marcha lenta  PWM\nIACV  A12"),
        ("nep", "NEP", "16", "conta-giros / EPS\nNEP  E26"),
        ("bomba", "BOMBA", "17", "bomba  low-side\nFPR  E10"),
        ("vtec", "VTEC", "18", "VTEC  relé JD1914\nVTS  B15"),
        ("vent", "VENT", "40", "ventoinha  low-side\nFANC  B6"),
        ("oe", "/OE", "38", "/OE  74HCT244\npull-up 10 kΩ a 5 V"),
    ]
    pinos = [pino(nome, gpio, "left", ancora) for ancora, nome, gpio, _ in reversed(entradas)]
    pinos += [pino(nome, gpio, "right", ancora) for ancora, nome, gpio, _ in reversed(saidas)]
    pinos += [
        pino("TX", "41", "bottom", "tx"),
        pino("RX", "42", "bottom", "rx"),
    ]

    d = novo()
    d += (esp := elm.Ic(pins=pinos, pinspacing=1.05, edgepadH=0.6, leadlen=0.4))
    nome_acima(d, esp, "ESP32-S3 DevKitC-1 N8R2   ·   ESP do motor")
    for ancora, _, _, texto in entradas:
        d += elm.Line().at(getattr(esp, ancora)).left(3.6).label(texto, loc="left", fontsize=9)
    for ancora, _, _, texto in saidas:
        d += elm.Line().at(getattr(esp, ancora)).right(4.0).label(texto, loc="right", fontsize=9)

    x1 = min(esp.tx.x, esp.rx.x) - 2.2
    x2 = max(esp.tx.x, esp.rx.x) + 2.2
    y_topo = min(esp.tx.y, esp.rx.y) - 3.6
    y_base = y_topo - 3.2
    d += elm.Line().at(esp.tx).to((esp.tx.x, y_topo))
    d += elm.Line().at(esp.rx).to((esp.rx.x, y_topo))
    d += elm.Line().at((x1, y_topo)).to((x2, y_topo))
    d += elm.Line().at((x2, y_topo)).to((x2, y_base))
    d += elm.Line().at((x2, y_base)).to((x1, y_base))
    d += elm.Line().at((x1, y_base)).to((x1, y_topo))
    d += elm.Label().at(((x1 + x2) / 2, (y_topo + y_base) / 2)).label(
        "Tela Waveshare  4,3\"  touch\n"
        "UART1  115200 8N1\n"
        "TX 41 → RX da tela\n"
        "RX 42 ← TX da tela\n"
        "só TX, RX e GND, em 3,3 V",
        fontsize=10,
    )
    d += elm.Ground().at(((x1 + x2) / 2, y_base)).label("GND", loc="right")

    finalizar(
        d,
        "1  Visão geral da ECU  —  23 GPIO no ESP do motor",
        "01-visao-geral",
        NOTA
        + "  Bico, bobina e IACV não passam pela régua de 5 A."
        + "  Pulsos do NEP e fios da bobina: a confirmar no carro.",
    )


def regulador(ancora_vin: str = "vin") -> elm.Ic:
    return elm.Ic(
        pins=[
            pino("IN", "", "left", ancora_vin),
            pino("GND", "", "bottom", "gnd"),
            pino("5 V", "", "right", "vout"),
        ],
        size=(3.2, 2.4),
        leadlen=0.35,
    )


def alimentacao() -> None:
    d = novo()
    d += elm.Line().length(1.2).label("12 V pós-chave\nIG1  E9", loc="left", fontsize=10)
    d += elm.Fuse().label("F1  5 A", loc="top", fontsize=10)
    d += elm.Schottky().label("D1  1N5822", loc="top", fontsize=10)
    d += elm.Dot()
    d.push()
    d += elm.Line().down(1.1)
    d += (c1 := elm.Capacitor(polar=True).down())
    d += elm.Label().at((c1.center.x - 0.9, c1.center.y)).label(
        "C1\n2200 µF\n35 V", fontsize=10, halign="right"
    )
    d += elm.Ground().label("GND", loc="right")
    d.pop()
    d += elm.Line().right(3.4)
    d += elm.Dot()
    d.push()
    d += elm.Line().down(1.1)
    d += (tvs := elm.DiodeTVS().down())
    d += elm.Label().at((tvs.center.x + 0.85, tvs.center.y)).label(
        "D2  P6KE24CA\n24 V  600 W", fontsize=10, halign="left"
    )
    d += elm.Ground().label("GND", loc="right")
    d.pop()
    d += elm.Line().right(1.5)
    d += elm.Dot()
    d.push()
    d += elm.Line().up(1.5)
    d += elm.Dot().label("12 V protegido\nJD1914 → VTS B15", loc="top", fontsize=9)
    d.pop()
    d += elm.Line().right(2.6)
    d += elm.Dot()
    d.push()
    d += elm.Line().up(2.4)
    d += elm.Line().right(1.6)
    d += (u1 := regulador().anchor("vin"))
    nome_acima(d, u1, "U1  LM2576HV\n60 V → 5 V")
    d += elm.Ground().at(u1.gnd).label("GND", loc="right")
    d += elm.Line().at(u1.vout).right(0.7)
    d += elm.Vdd().label("VCC", loc="right")
    d += elm.Label().at((u1.vout.x + 1.8, u1.vout.y - 0.85)).label(
        "DevKit\n(faz o 3,3 V)",
        fontsize=9,
        halign="left",
    )
    d.pop()
    d += elm.Line().down(3.4)
    d += elm.Line().right(1.6)
    d += (u2 := regulador().anchor("vin"))
    nome_acima(d, u2, "U2  LM2576HV\n5 V dos sensores")
    d += elm.Ground().at(u2.gnd).label("GND", loc="right")
    d += elm.Line().at(u2.vout).right(0.45)
    d += elm.Fuse().label("F2  0,5 A\n6×30", loc="top", fontsize=9)
    d += elm.Vdd().label("VCC", loc="right")
    d += elm.Label().at((u2.vout.x + 3.4, u2.vout.y - 0.85)).label(
        "MAP / TPS",
        fontsize=9,
        halign="left",
    )

    finalizar(
        d,
        "2  Alimentação e proteção",
        "02-alimentacao",
        NOTA
        + "  F1 cobre ESP, regulador e VTEC. Bico, bobina e IACV usam os fusíveis do carro."
        + "  E7 (MRLY) é aterrado por transistor no IG1, sem GPIO.",
    )


def canal_bico() -> None:
    d = novo()
    d += elm.Vdd().label("+12 V IGP", loc="left", fontsize=10)
    d += elm.Line().down(0.55)
    topo = d.here
    d += (bob := elm.Inductor().down())
    d += elm.Label().at((bob.center.x - 0.55, bob.center.y)).label("bico 1", halign="right", fontsize=10)
    drenador = d.here
    d += elm.Line().down(0.55)
    d += (q := elm.NFet().flip().anchor("drain"))
    d += elm.Label().at((q.center.x + 1.45, q.center.y + 0.15)).label(
        "Q1\nIRLZ44N", fontsize=10, halign="left"
    )
    d += elm.Line().at(q.source).down(0.4)
    d += elm.Ground().label("GND", loc="right")

    d += elm.Line().at(drenador).right(1.8)
    d += elm.Diode().up().label("D1\n1N4007", loc="right", ofst=0.15, fontsize=10)
    d += elm.Line().tox(topo.x)
    d += elm.Dot().at(topo)
    d += elm.Dot().at(drenador)

    d += elm.Line().at(q.gate).left(0.4)
    d += (r1 := elm.Resistor().left())
    d += elm.Label().at((r1.center.x, r1.center.y + 0.38)).label("R1  100 Ω", fontsize=10)
    d += elm.Dot()
    d.push()
    d += (r2 := elm.Resistor().down())
    d += elm.Label().at((r2.center.x + 0.5, r2.center.y)).label("R2  10 kΩ", halign="left", fontsize=10)
    d += elm.Ground().label("GND", loc="right")
    d.pop()
    d += elm.Line().left(1.6).label("GPIO 9\n3,3 V", loc="left", fontsize=11)

    d += elm.Label().at((topo.x + 5.4, topo.y - 1.2)).label(
        "Pino Honda do bico:\na confirmar no carro\n\n"
        "Manual: 10–13 Ω\n(ohms a confirmar no carro)\n\n"
        "Os 12 V não passam\npelo fusível de 5 A.\n"
        "Bicos 2–4: GPIO 10, 11 e 12,\nmesmo circuito.",
        fontsize=10,
        halign="left",
    )
    finalizar(d, "3  Um canal de bico  —  low-side", "03-canal-bico")


def bobinas() -> None:
    # Slot N/5: 5 fica no alto, 1 embaixo. Saídas na mesma linha da entrada.
    canais = [
        ("a1", "y1", "4/5", "GPIO 13", "bobina 1", "A30 WHT\nIGPLS1"),
        ("a2", "y2", "3/5", "GPIO 14", "bobina 2", "A29 WHT/GRN\nIGPLS2"),
        ("a3", "y3", "2/5", "GPIO 21", "bobina 3", "A28 WHT/BLK\nIGPLS3"),
        ("a4", "y4", "1/5", "GPIO 47", "bobina 4", "A27 WHT/BLU\nIGPLS4"),
    ]
    pinos = [pino("/1OE", "1", "left", "oe", invert=True, slot="5/5")]
    for entrada, saida, slot, _, _, _ in canais:
        n = {"4/5": "1", "3/5": "2", "2/5": "3", "1/5": "4"}[slot]
        pinos.append(pino(f"1A{n}", {"1": "2", "2": "4", "3": "6", "4": "8"}[n], "left", entrada, slot=slot))
        pinos.append(pino(f"1Y{n}", {"1": "18", "2": "16", "3": "14", "4": "12"}[n], "right", saida, slot=slot))
    pinos += [
        pino("VCC", "20", "top", "vcc"),
        pino("GND", "10", "bottom", "gnd"),
    ]

    d = novo()
    d += (u := elm.Ic(pins=pinos, size=(4.4, 10.2), leadlen=0.4))
    nome_acima(d, u, "U1  74HCT244     (não é 74HC244)")

    for entrada, saida, _, gpio, nome, honda in canais:
        d += elm.Line().at(getattr(u, entrada)).left(2.3)
        d += elm.Dot()
        d.push()
        d += (rp := elm.Resistor().down(1.05))
        d += elm.Label().at((rp.center.x - 0.4, rp.center.y)).label("10 kΩ", halign="right", fontsize=9)
        d += elm.Ground()
        d.pop()
        d += elm.Line().left(1.15).label(gpio, loc="left", fontsize=10)

        d += elm.Line().at(getattr(u, saida)).right(1.05)
        d += elm.Inductor().right(1.2).label(nome, loc="top", fontsize=9)
        d += elm.Dot().label(honda + "\npino 1", loc="right", fontsize=8)

    d += elm.Line().at(u.vcc).up(0.7)
    d += elm.Vdd().label("VCC  5 V", loc="right")
    d += elm.Ground().at(u.gnd).label("GND", loc="right")

    d += elm.Line().at(u.oe).left(1.8)
    d += elm.Dot()
    d.push()
    d += elm.Resistor().up(1.05).label("10 kΩ", loc="left", fontsize=9)
    d += elm.Vdd().label("VCC  5 V", loc="left")
    d.pop()
    d += elm.Line().left(1.6).label("GPIO 38\n/OE", loc="left", fontsize=9)

    caixa_u = u.get_bbox(transform=True)
    d += elm.Label().at((caixa_u.xmax + 5.4, caixa_u.ymin + 0.4)).label(
        "Pino 2 da bobina: GND (G101)\n"
        "Pino 3: 12 V do carro,\nfusível 24 (15 A)\n\n"
        "Pulso em 5 V (FuelTech).\n"
        "O manual Honda só diz pulses.\n"
        "Fios no plugue deste Fit:\na confirmar no carro.\n\n"
        "/2OE (pino 19) ligado ao VCC:\n"
        "a metade B fica parada.\n"
        "/OE no GPIO 38, pull-up\n"
        "de 10 kΩ para 5 V.\n"
        "Bobinas desligadas no boot\n"
        "até o firmware sincronizar.",
        fontsize=9,
        halign="left",
    )
    finalizar(d, "4  Bobinas pelo 74HCT244", "04-bobinas-74hct244")


def entrada_analogica() -> None:
    d = novo()
    d += (
        sensor := elm.Ic(
            pins=[
                pino("5 V", "", "top", "vcc"),
                pino("sinal", "", "right", "sinal"),
                pino("SG", "", "bottom", "sg"),
            ],
            size=(3.2, 2.6),
            leadlen=0.4,
        )
    )
    d += elm.Label().at(sensor.center).label("MAP", fontsize=12)
    d += elm.Line().at(sensor.vcc).up(1.15)
    d += elm.Vdd().label("VCC", loc="right")
    d += elm.Label().at((sensor.vcc.x + 1.5, sensor.vcc.y + 1.35)).label(
        "5 V\nfusível 0,5 A",
        fontsize=10,
        halign="left",
    )
    d += elm.Line().at(sensor.sg).down(0.45)
    d += elm.Ground().label("GND", loc="left")
    d += elm.Line().at(sensor.sinal).right(0.55)
    d += elm.Resistor().right().label("R1  10 kΩ", loc="top", fontsize=10)
    d += elm.Dot()
    no = d.here
    d.push()
    d += (r2 := elm.Resistor().down())
    d += elm.Label().at((r2.center.x - 0.4, r2.center.y)).label("R2\n10 kΩ", halign="right", fontsize=10)
    d += elm.Ground().label("GND", loc="right")
    d.pop()
    d += elm.Line().right(2.1)
    d += elm.Dot()
    grampo = d.here
    d.push()
    d += (z1 := elm.Zener().reverse().down())
    d += elm.Label().at((z1.center.x + 0.7, z1.center.y)).label(
        "D1  1N4728\n3,3 V", halign="left", fontsize=10
    )
    d += elm.Ground().label("GND", loc="right")
    d.pop()
    d += elm.Line().right(1.3).label("GPIO 1\nADC1", loc="right", fontsize=11)
    d += elm.Label().at((no.x + 0.2, no.y + 1.25)).label(
        "2,5 V em 5 V\n(teto ≈ 2,8 V)",
        fontsize=10,
        halign="left",
    )

    d += elm.Label().at((grampo.x + 3.5, grampo.y - 3.2)).label(
        "R2 / (R1 + R2) = 0,5.\n"
        "5,0 V no sensor → 2,5 V no ADC,\nabaixo do teto de ~2,8 V\n(ADC1, ATTEN3).\n\n"
        "O exemplo 0,6 do pinout\n(0,3–2,7 V) vale até 4,5 V.\n"
        "Em 0–5 V, 0,6 passaria de 2,8 V.\n\n"
        "Pino Honda do sinal do MAP:\na confirmar no carro.\n"
        "TPS (GPIO 2) e wideband\n(GPIO 6): o mesmo divisor.\n"
        "CLT (B8) e IAT (B17):\npull-up em 3,3 V, sem este divisor.",
        fontsize=9,
        halign="left",
    )
    finalizar(d, "5  Entrada analógica  —  divisor até 2,8 V", "05-entrada-analogica")


def _fio(d: schemdraw.Drawing, x1: float, x2: float, y: float, cor: str) -> None:
    d += elm.Line(lw=1.7, color=cor).at((x1, y)).to((x2, y))


def _moldura(
    d: schemdraw.Drawing, x: float, y: float, w: float, h: float, titulo: str, acima: bool = False
) -> None:
    d += elm.Rect(corner1=(0, 0), corner2=(w, h), ls="--", lw=1.3).at((x, y))
    if not titulo:
        return
    if acima:
        d += elm.Label().at((x + w / 2, y + h + 0.85)).label(titulo, fontsize=10)
    else:
        d += elm.Label().at((x + 0.3, y + h - 0.75)).label(titulo, halign="left", fontsize=10)


def diagrama_geral() -> None:
    """Um desenho só: carro, chicote e a caixa, com os 23 GPIO."""
    vermelho = "#c0392b"
    preto = "#1a1a1a"
    azul = "#1a5276"
    verde = "#1e8449"
    ciano = "#00acc1"
    # texto no carro, cor, texto no S3, classe, etiqueta no driver
    linhas = [
        ("+12 V pós-chave\nIG1  E9", vermelho, "régua de 5 A", "pot", ""),
        ("GND", preto, "GND da caixa", "pot", ""),
        ("MAP  0–5 V\na confirmar no carro", azul, "GPIO 1   MAP", "sens", ""),
        ("TPS  0–5 V\na confirmar no carro", azul, "GPIO 2   TPS", "sens", ""),
        ("CLT  termistor\nECT  B8", azul, "GPIO 4   CLT", "sens", ""),
        ("IAT  termistor\nB17", azul, "GPIO 5   IAT", "sens", ""),
        ("wideband  0–5 V\nkit RT LSU 4.9", azul, "GPIO 6   WB", "sens", ""),
        ("CKP  Hall\nA7", azul, "GPIO 7   CKP", "sens", ""),
        ("CMP  Hall\nA26", azul, "GPIO 8   CMP", "sens", ""),
        ("bico 1\na confirmar no carro", verde, "GPIO 9   bico 1", "out", "IRLZ44N"),
        ("bico 2\na confirmar no carro", verde, "GPIO 10  bico 2", "out", "IRLZ44N"),
        ("bico 3\na confirmar no carro", verde, "GPIO 11  bico 3", "out", "IRLZ44N"),
        ("bico 4\na confirmar no carro", verde, "GPIO 12  bico 4", "out", "IRLZ44N"),
        ("bobina 1\nIGPLS1  A30", verde, "GPIO 13  bobina 1", "out", "74HCT244"),
        ("bobina 2\nIGPLS2  A29", verde, "GPIO 14  bobina 2", "out", "74HCT244"),
        ("bobina 3\nIGPLS3  A28", verde, "GPIO 21  bobina 3", "out", "74HCT244"),
        ("bobina 4\nIGPLS4  A27", verde, "GPIO 47  bobina 4", "out", "74HCT244"),
        ("", verde, "GPIO 38  /OE", "oe", "pull-up 10 kΩ a 5 V"),
        ("marcha lenta\nIACV  A12", verde, "GPIO 15  IACV", "out", "IRLZ44N"),
        ("conta-giros / EPS\nNEP  E26", verde, "GPIO 16  NEP", "out", "IRLZ44N"),
        ("bomba\nFPR  E10", verde, "GPIO 17  bomba", "out", "IRLZ44N"),
        ("VTEC\nVTS  B15", verde, "GPIO 18  VTEC", "out", "relé JD1914"),
        ("ventoinha\nFANC  B6", verde, "GPIO 40  ventoinha", "out", "IRLZ44N"),
        ("", ciano, "GPIO 41  TX", "uart", ""),
        ("", ciano, "GPIO 42  RX", "uart", ""),
    ]

    dy = 1.18
    y0 = 1.2 + (len(linhas) - 1) * dy + 1.6
    ys = [y0 - i * dy for i in range(len(linhas))]
    for i, linha in enumerate(linhas):
        if linha[3] != "pot":
            ys[i] -= 1.6
    primeira_saida = next(i for i, linha in enumerate(linhas) if linha[3] == "out")
    for i in range(primeira_saida, len(ys)):
        ys[i] -= 1.35

    def faixa(classe: str, folga_topo: float) -> tuple[float, float]:
        pontos = [y for y, linha in zip(ys, linhas) if linha[3] == classe]
        return min(pontos) - 0.7, max(pontos) + folga_topo

    carro = [y for y, linha in zip(ys, linhas) if linha[0]]
    y_carro_b, y_carro_t = min(carro) - 0.75, max(carro) + 2.3
    pot_b, pot_t = faixa("pot", 2.3)
    sens_b, sens_t = faixa("sens", 1.7)
    out_b, out_t = faixa("out", 1.7)
    oe_b, oe_t = faixa("oe", 0.55)
    uart_b, uart_t = faixa("uart", 0.85)
    s3_b = min(sens_b, out_b, oe_b, uart_b)
    s3_t = sens_t
    ecu_b, ecu_t = min(pot_b, s3_b) - 0.4, max(pot_t, s3_t) + 1.3

    d = novo()
    d.config(inches_per_unit=0.26)

    _moldura(d, 0.15, y_carro_b, 7.7, y_carro_t - y_carro_b, "CARRO", acima=True)
    _moldura(d, 8.15, y_carro_b, 4.15, y_carro_t - y_carro_b, "CHICOTE", acima=True)
    d += elm.Label().at((10.22, y_carro_t - 1.15)).label("~30 fios\ncom engate", fontsize=8)
    _moldura(d, 12.6, ecu_b, 22.3, ecu_t - ecu_b, "ECU TECHGEARS", acima=True)
    _moldura(d, 13.0, pot_b, 21.5, pot_t - pot_b, "ALIMENTAÇÃO E PROTEÇÃO")
    d += elm.Label().at((13.3, ys[0] + 0.85)).label(
        "F1 5 A · 1N5822 · P6KE24CA · 2× LM2576HV · VCC / GND",
        halign="left",
        fontsize=8,
    )
    drv_b, drv_t = min(out_b, oe_b), max(out_t, oe_t)
    _moldura(d, 13.0, drv_b, 6.3, drv_t - drv_b, "")
    d += elm.Label().at((13.35, drv_t - 0.42)).label("DRIVERS", halign="left", fontsize=10)
    _moldura(d, 19.6, s3_b, 8.4, s3_t - s3_b, "")
    d += elm.Label().at((19.85, s3_t - 0.4)).label("S3 N8R2", halign="left", fontsize=10)
    d += elm.Label().at((19.85, s3_t - 1.0)).label("motor, 23 GPIO", halign="left", fontsize=8)
    _moldura(d, 28.3, uart_b, 6.2, uart_t - uart_b + 0.15, "S3 TELA")
    d += elm.Label().at((31.4, (uart_b + uart_t) / 2 - 0.05)).label(
        "Waveshare 4,3\"\nUART 41 / 42",
        fontsize=8,
    )

    for (carro_txt, cor, gpio_txt, classe, driver), y in zip(linhas, ys):
        if carro_txt:
            d += elm.Label().at((7.55, y)).label(carro_txt, halign="right", fontsize=8)
            _fio(d, 7.7, 12.55, y, cor)
        if classe == "pot":
            _fio(d, 12.55, 33.6, y, cor)
        elif classe == "sens":
            _fio(d, 12.55, 19.55, y, cor)
        elif classe in ("out", "oe"):
            _fio(d, 12.55 if carro_txt else 13.3, 19.55, y, cor)
            if driver:
                d += elm.Label().at((16.15, y + 0.22)).label(driver, fontsize=7)
        elif classe == "uart":
            _fio(d, 26.6, 28.25, y, cor)
        if classe != "pot":
            d += elm.Label().at((19.85, y)).label(gpio_txt, halign="left", fontsize=8)

    ly = ecu_b - 1.7
    _moldura(d, 0.15, ly - 0.55, 28.5, 1.45, "LEGENDA")
    for i, (nome, cor) in enumerate(
        (("12 V", vermelho), ("GND", preto), ("sensor", azul), ("saída", verde), ("UART", ciano))
    ):
        x = 0.5 + i * 5.5
        _fio(d, x, x + 1.3, ly + 0.1, cor)
        d += elm.Label().at((x + 1.5, ly + 0.1)).label(nome, halign="left", fontsize=9)

    finalizar(
        d,
        "Diagrama geral  —  ECU TechGears e o que interage com ela",
        "00-diagrama-geral",
        NOTA
        + "  Mapa de 23 GPIO (02/12/2026 22:20): /OE do 74HCT244 no GPIO 38, pull-up de 10 kΩ para 5 V.",
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    visao_geral()
    alimentacao()
    canal_bico()
    bobinas()
    entrada_analogica()
    diagrama_geral()
    print(f"esquematicos em {OUT}")


if __name__ == "__main__":
    main()
