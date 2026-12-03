---
title: Pinagem da ESP32-S3 N8R2 no ESP do motor
slug: /pinout-s3-n8r2
sidebar_position: 10
---

<div style={{textAlign: 'justify'}}>

# ESP32-S3 DevKitC-1 N8R2 serve para o ESP do motor? (01/12/2026)

[F] = fonte primária Espressif (link) · [I] = inferência/conta minha

## Veredito
**Serve. Cabem os 23 sinais com pino sobrando**, sem usar pino de boot, USB nem UART0 de gravação. Os 5 analógicos ficam todos no ADC1, e os bicos e as bobinas vão em pinos que no boot só fazem glitch para nível BAIXO (desligado).
- **02/12/2026 22:20:** o mapa passou de 22 para 23. O GPIO 38 é o /OE do 74HCT244.
- **Folga 1:** o 39, em qualquer placa, sem depender de a placa ser N8R2 de verdade.
- **Folga 4:** com GPIO 35–37 livres (módulo N8R2). O 48 só entra na folga se não for o LED.

## 1. O que sai nos headers (DevKitC-1 v1.0 e v1.1)
[F] [User guide v1.1, tabelas J1/J3](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [v1.0](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html)
- J1: 4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14.
- J3: 43 (TX), 44 (RX), 1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19.
- **Total: 36 GPIOs.** 26–34 não saem no header (26–32 são flash/PSRAM; 33/34 nem existem no conector).
- LED RGB endereçável: **GPIO48 na v1.0, GPIO38 na v1.1** [F].
- A N8R2 da Espressif consta como **EOL**; o que se vende é clone [F, mesma página].

## 2. Pinos proibidos ou com cuidado

<div align="center">

<small><strong>Quadro 1 - Pinos proibidos ou com cuidado na DevKitC-1</strong></small>

| GPIO | Motivo | Fonte |
|---|---|---|
| 0, 46 | Strapping do modo de boot (0 = pull-up; 0 baixo no reset = modo gravação) | [F] [Datasheet S3 v2.2, tab. 3-1/3-3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf) |
| 45 | Strapping da tensão VDD_SPI (pull-down; alto no reset quebra a flash) | [F] datasheet |
| 3 | Strapping da fonte do JTAG (flutuante, só vale com eFuse) — evitar por garantia | [F] datasheet |
| 19, 20 | USB-JTAG nativo; glitch ALTO de 60 µs no power-up | [F] [ESP-IDF GPIO S3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html), datasheet tab. 2-2 |
| 43, 44 | UART0 (gravação/log), pull-up no reset | [F] datasheet tab. 2-1 |
| 26–32 | Flash/PSRAM SPI | [F] ESP-IDF GPIO |
| 33–37 | Só ficam presos com flash/PSRAM **Octal** (R8/R16V). O módulo **WROOM-1-N8R2 tem PSRAM Quad** → 35, 36 e 37 ficam livres (33/34 não saem no header) | [F] [WROOM-1 datasheet, tabela de variantes e nota b](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), ESP-IDF GPIO |
| 18 | **Glitch ALTO de 60 µs** no power-up → nunca em bico ou bobina; ok pra relé | [F] datasheet tab. 2-2 |
| 39 (MTCK) | Pull-up fraco no reset (se o eFuse DIS_PAD_JTAG = 0, o padrão) → só saída lenta, com pull-down externo | [F] datasheet tab. 2-1 nota 7 |
| 38 / 48 | Um deles é o LED RGB, conforme a versão | [F] user guide |
| 40, 41, 42 | JTAG por pads, mas o padrão do S3 é JTAG pela USB; sem pull no reset e sem glitch listado → GPIO normal | [F] datasheet tab. 2-1/2-2; [I] uso como GPIO |

Fonte: datasheet ESP32-S3 v2.2, datasheet WROOM-1, ESP-IDF e user guide da DevKitC-1.

</div>

**Glitch no boot** [F, datasheet tab. 2-2]: GPIO1–17 têm glitch **baixo** de ~60 µs; 18, 19 e 20 têm glitch **alto**; 21 e 35–48 não aparecem na tabela. Com driver low-side (gate alto = liga), um glitch baixo = desligado → **inofensivo** para bico e bobina [I]. Os pinos 1–17 ficam sem pull no reset (só IE), então **todo gate de MOSFET e toda entrada de ignitor precisam de pull-down externo de ~10 kΩ** [F nível no reset; I valor].

## 3. ADC
- ADC1 = GPIO1–10, ADC2 = GPIO11–20 [F, user guide J1/J3; [ESP-IDF ADC](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/adc/index.html)].
- ADC2 não pode ser usado junto com o Wi-Fi [F, datasheet 4.2.2.1]. Sem Wi-Fi ele funciona; o driver arbitra o acesso [F, [ESP-IDF adc_oneshot](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/adc/adc_oneshot.html)]. **Mesmo assim, os 5 analógicos vão no ADC1**, que tem 9 pinos utilizáveis (1, 2, 4–10; o 3 é strapping) [I].
- **Faixa:** com ATTEN3 (12 dB), a faixa efetiva com precisão especificada é **0–2900 mV (±50 mV)** [F, datasheet tab. 5-5].
  ⚠️ A bancada hoje usa 150–3150 mV (herança do ESP32). **Os divisores devem limitar o máximo em ~2,8 V** [I]. Ex.: MAP/TPS de 0,5–4,5 V com divisor ≈ 0,6 → 0,3–2,7 V.

## 4. Timers e periféricos (resposta à crítica do Speeduino)

<div align="center">

<small><strong>Quadro 2 - Timers e periféricos do ESP32-S3 e do ESP32 clássico</strong></small>

| Periférico | ESP32-S3 | ESP32 clássico | Fonte |
|---|---|---|---|
| Timers de uso geral | 4 × 54 bits | 4 × 64 bits | [F] datasheets S3 e [ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf) |
| MCPWM | 2 unidades × (3 timers + 3 operadores + captura) | 2 unidades | [F] |
| LEDC (PWM) | 8 canais | 16 canais | [F] |
| RMT | 4 TX + 4 RX | 8 canais | [F] |
| PCNT | 4 unidades | 8 unidades | [F] |
| Filtro de glitch na entrada | sim, por pino | — | [F] ESP-IDF GPIO S3 |

Fonte: datasheets do ESP32-S3 e do ESP32 e ESP-IDF.

</div>

O que isso significa [I]:
- **IACV PWM e NEP:** 2 canais LEDC (ou MCPWM), ficam no hardware sem ocupar a CPU.
- **CKP e CMP:** captura do MCPWM (marca de tempo em hardware de cada borda) ou interrupção de GPIO, com o filtro de glitch ligado. O PCNT também conta dentes.
- **4 bicos + 4 bobinas:** o MCPWM tem 6 timers e 12 saídas de hardware, e o RMT tem mais 4 TX. Há canais para gerar os 8 pulsos em hardware. O padrão mais simples, um gptimer com fila de eventos e uma ISR que vira o pino, também cabe.
- **A crítica do Speeduino** ("ESP32 só tem 4 timers") olha só os timers de uso geral. O MCPWM e o RMT somam mais canais de saída com tempo de hardware. Isso **reduz** a crítica mas não a elimina: o jitter real (meta abaixo de ~10 µs; 1° a 6000 rpm = 27,8 µs) e o reset por panic/watchdog **só se provam no teste de bancada** com o segundo ESP girando a roda.
- A S3 **não é pior** que o ESP32 clássico nisso: mesmo número de timers e MCPWM, menos LEDC/RMT/PCNT, mas sobra para o nosso caso.

## 5. Alocação proposta dos 23 sinais

<div align="center">

<small><strong>Quadro 3 - Alocação dos 23 sinais nos GPIO do ESP do motor</strong></small>

| Sinal | Tipo | GPIO | Por quê |
|---|---|---|---|
| MAP | analógica | 1 | ADC1_CH0 |
| TPS | analógica | 2 | ADC1_CH1 |
| CLT | analógica | 4 | ADC1_CH3 |
| IAT | analógica | 5 | ADC1_CH4 |
| Wideband 0–5 V (via divisor) | analógica | 6 | ADC1_CH5 |
| CKP (Hall, condicionado p/ 3,3 V) | entrada digital | 7 | captura MCPWM/interrupção; qualquer pino pela matriz |
| CMP (Hall, condicionado) | entrada digital | 8 | idem |
| Bico 1 | saída crítica | 9 | glitch só baixo |
| Bico 2 | saída crítica | 10 | idem |
| Bico 3 | saída crítica | 11 | idem |
| Bico 4 | saída crítica | 12 | idem |
| Bobina 1 | saída crítica | 13 | idem |
| Bobina 2 | saída crítica | 14 | idem |
| Bobina 3 | saída crítica | 21 | sem glitch |
| Bobina 4 | saída crítica | 47 | sem glitch (3,3 V no módulo não-V) |
| IACV (PWM) | saída PWM | 15 | LEDC; XTAL_32K não usado na DevKitC |
| Conta-giros NEP | saída pulso | 16 | LEDC |
| Bomba (relé) | saída lenta | 17 | glitch baixo = desligado |
| Ventoinha (relé) | saída lenta | 40 | sem glitch |
| VTEC (relé) | saída lenta | 18 | glitch alto de 60 µs não aciona relé [I] |
| /OE do 74HCT244 | chave das bobinas | 38 | pull-up de 10 kΩ para 5 V; saídas desligadas no boot até o firmware sincronizar (02/12/2026 22:20) |
| UART TX → tela | UART1 | 41 | qualquer pino pela matriz |
| UART RX ← tela | UART1 | 42 | idem |

Fonte: elaborado pelos autores (01/12/2026, com o /OE de 02/12/2026 22:20).

</div>

**Sobram:** 39 (só saída lenta, com pull-down) e **35, 36, 37** (se a placa for N8R2 de verdade). O 48 fica livre só se não for o LED. Não usados de propósito: 0, 3, 45, 46, 19, 20, 43, 44.
**Conta:** 22 pinos do mapa anterior (1, 2, 4–18, 21, 40–42, 47) + 38 = 23. Folga 1 (39) garantida; 4 com 35–37.

## 6. Ressalvas reais
1. **Clone pode não ser N8R2.** Ao receber, ler a gravação na lata do módulo ("ESP32-S3-WROOM-1 N8R2") e conferir no log de boot / `esptool flash_id` se a PSRAM é quad de 2 MB. Se vier R8 (octal), 35–37 somem, mas **a alocação acima não usa 35–37 e continua fechando** [I].
2. **Versão da placa:** o LED é o GPIO 48 na v1.0 e o GPIO 38 na v1.1 [F]. A decisão de 02/12/2026 22:20 usa o 38 no /OE. Na v1.1 esse pino é o LED: conferir a serigrafia antes de gravar e, se o 38 estiver no LED, o /OE passa para o 48.
3. **3,3 V, não tolera 5 V:** CKP/CMP Hall e o wideband 0–5 V precisam de condicionamento/divisor para ≤ 3,3 V (ADC ≤ ~2,8 V) [F para 3,3 V; I para a margem].
4. **Pull-down de ~10 kΩ em todo gate de MOSFET e em toda entrada de ignitor** — os pinos sobem sem pull no reset; sem isso, ruído pode acionar bico ou bobina enquanto o chip liga. É risco real no carro [I, baseado em F do estado no reset].
5. **Gate em 3,3 V:** o IRLZ44N é "logic level", mas a Rds(on) dele é especificada a 4–5 V. Pra bico (~1 A) deve servir, mas vale medir o aquecimento na mesa ou usar um driver de gate [I].
6. **Temperatura:** o módulo N8R2 é especificado para −40 a 85 °C; o R8 só até 65 °C [F, WROOM-1 datasheet]. Mais um ponto a favor da N8R2 numa caixa dentro do carro.
7. **Timing:** a capacidade de hardware existe, mas o desempenho tem que ser provado no teste de bancada (perda de dente, jitter, watchdog) [I].

</div>
