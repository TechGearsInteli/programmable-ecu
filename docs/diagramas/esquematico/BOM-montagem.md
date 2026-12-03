# Lista de montagem — folha única da ECU TechGears

Acompanha `ecu-techgears.kicad_sch` (revisão 0.3, 03/12/2026). A quantidade é a da folha. O item da lista aponta para `docs/docs/lista-compras-final.md` (01/12/2026 17:45); onde a lista pede mais peças, a sobra é reserva e não está desenhada.

A estrela de massa (PG, LG, SG e GND_WB) é um net tie no desenho. Não é peça e não entra nesta lista.

## O que está na folha

| Referência | Valor | Peça | Qtd | Para que serve | Região da folha | Item da lista de compras |
|---|---|---|---|---|---|---|
| J101 | PF-121-2 | Porta-fusível lâmina | 1 | Encaixa o fusível de 5 A na entrada de 12 V (IG1) | Alimentação | Porta-fusível lâmina PF-121-2 (a lista pede 2) |
| F101 | 5 A | Fusível lâmina médio | 1 | Protege a régua de 12 V | Alimentação | Fusível lâmina médio 5 A (a lista pede 10) |
| D101 | 1N5822 | Diodo Schottky | 1 | Em série: bateria invertida não chega ao resto | Alimentação | Diodo 1N5822 (a lista pede 5) |
| D102 | P6KE24CA | TVS bidirecional 24 V 600 W | 1 | Corta pico de load dump na régua | Alimentação | TVS P6KE24CA (a lista pede 5) |
| C101, C102 | 2200 µF 35 V | Capacitor eletrolítico | 2 | Seguram a queda de tensão na partida | Alimentação | Capacitor 2200 µF 35 V |
| U101 | MakerHero LM2576HV | Módulo buck pronto | 1 | Faz o +5V do DevKit e do 74HCT244 | Alimentação | Buck LM2576HV 60 V, MakerHero |
| U102 | MakerHero LM2576HV | Módulo buck pronto | 1 | Faz o +5V_SENS, só para MAP e TPS | Alimentação | Buck LM2576HV 60 V, MakerHero |
| J102 | 6×30 com rabicho | Porta-fusível | 1 | Encaixa o fusível do +5V_SENS | Alimentação | Porta-fusível 6×30 mm com rabicho (a lista pede 2) |
| F102 | 0,5 A | Fusível de vidro 6×30 | 1 | Protege o 5 V dos sensores | Alimentação | Fusível vidro 0,5 A 6×30 mm (a lista pede 5) |
| R101, R102 | 10 kΩ | Resistor 1/4 W | 2 | Divisor que deixa o ADC ler o +5V_SENS | Alimentação | Resistor 10 kΩ 1/4 W |
| D103 | 1N4728 | Zener 3,3 V | 1 | Trava o divisor do +5V_SENS em 3,3 V | Alimentação | Zener 3,3 V 1N4728 |
| U103 | RT LSU 4.9 | Controlador wideband | 1 | Mede a mistura e manda 0–5 V; 12 V da régua protegida e GND próprio | Alimentação | Kit wideband RT Performance LSU 4.9 (o colega compra) |
| U201 | ESP32-S3-DevKitC-1 N8R2 | Placa pronta | 1 | Cérebro: lê sensores, calcula injeção e ignição | ESP32-S3 | ESP32-S3 DevKitC-1 N8R2 (a lista pede 2; a segunda fica na mesa) |
| R301, R303, R305 | 10 kΩ | Resistor 1/4 W | 3 | Série do divisor de MAP, TPS e wideband | Analógicas | Resistor 10 kΩ 1/4 W |
| R302, R304, R306 | 10 kΩ | Resistor 1/4 W | 3 | Resistor para o GND do mesmo divisor (5 V viram 2,5 V) | Analógicas | Resistor 10 kΩ 1/4 W |
| R307, R308 | 10 kΩ | Resistor 1/4 W | 2 | Pull-up em 3,3 V do CLT e do IAT | Analógicas | Resistor 10 kΩ 1/4 W |
| D301–D305 | 1N4728 | Zener 3,3 V | 5 | Travas do ADC de MAP, TPS, wideband, CLT e IAT | Analógicas | Zener 3,3 V 1N4728 |
| R401, R403 | 1 kΩ | Resistor 1/4 W | 2 | Série do filtro de CKP e CMP | CKP/CMP | Não está na lista de compras |
| R402, R404 | 10 kΩ | Resistor 1/4 W | 2 | Pull-up em 3,3 V do CKP e do CMP | CKP/CMP | Resistor 10 kΩ 1/4 W |
| C401, C402 | 10 nF | Capacitor cerâmico | 2 | Filtro do pulso de CKP e CMP | CKP/CMP | Não está na lista de compras |
| D401, D402 | 1N4728 | Zener 3,3 V | 2 | Travas do GPIO de CKP e CMP | CKP/CMP | Zener 3,3 V 1N4728 |
| Q501–Q504 | IRLZ44N | MOSFET canal N | 4 | Low-side dos quatro bicos | Bicos | MOSFET IRLZ44N (a lista pede 12; a folha usa 9) |
| R501, R503, R505, R507 | 100 Ω | Resistor 1/4 W | 4 | Resistor de gate dos bicos | Bicos | Resistor 100 Ω 1/4 W |
| R502, R504, R506, R508 | 10 kΩ | Resistor 1/4 W | 4 | Pull-down de gate dos bicos | Bicos | Resistor 10 kΩ 1/4 W |
| D501–D504 | 1N4007 | Diodo | 4 | Retorno do pico do bico ao +12V_IGP | Bicos | Diodo 1N4007 |
| U601 | 74HCT244N | Circuito integrado DIP-20 | 1 | Sobe o pulso de 3,3 V para 5 V das bobinas | Bobinas | 74HCT244N DIP-20 (a lista pede 2) |
| C601 | 100 nF | Capacitor cerâmico | 1 | Desacoplamento entre VCC e GND do 74HCT244 | Bobinas | Não está na lista de compras |
| R601–R604 | 10 kΩ | Resistor 1/4 W | 4 | Pull-down das quatro entradas do 74HCT244 | Bobinas | Resistor 10 kΩ 1/4 W |
| R605 | 10 kΩ | Resistor 1/4 W | 1 | Pull-up do /OE (GPIO38) para as bobinas nascerem desligadas | Bobinas | Resistor 10 kΩ 1/4 W |
| Q701 | NPN | Transistor (tipo a confirmar) | 1 | Aterra a bobina do relé principal 1 (MRLY, E7) quando a chave liga | Relés | Não está na lista de compras |
| R701 | 1 kΩ | Resistor 1/4 W | 1 | Base do transistor do MRLY (valor a confirmar) | Relés | Não está na lista de compras |
| L701 | bobina do relé do carro | Relé principal 1, lado do carro | 1 | Bobina que o MRLY aterra. Não compramos: já está no Fit | Relés | Não se compra |
| Q702, Q703 | IRLZ44N | MOSFET canal N | 2 | Aterram o relé da bomba e o relé da ventoinha | Relés | MOSFET IRLZ44N |
| L702, L703 | bobina do relé do carro | Relé da bomba e relé da ventoinha | 2 | Bobinas no lado do carro. Não compramos | Relés | Não se compra |
| Q704, Q705 | IRLZ44N | MOSFET canal N | 2 | Low-side da IACV e do NEP | Relés | MOSFET IRLZ44N |
| Q706 | IRLZ44N | MOSFET canal N | 1 | Aciona a bobina do nosso relé do VTEC | Relés | MOSFET IRLZ44N |
| R702, R704, R706, R708, R710 | 100 Ω | Resistor 1/4 W | 5 | Gate de bomba, ventoinha, IACV, NEP e VTEC | Relés | Resistor 100 Ω 1/4 W |
| R703, R705, R707, R709, R711 | 10 kΩ | Resistor 1/4 W | 5 | Pull-down desses cinco gates | Relés | Resistor 10 kΩ 1/4 W |
| D701–D706 | 1N4007 | Diodo | 6 | Retorno do pico das bobinas de MRLY, bomba, ventoinha, IACV, NEP e VTEC | Relés | Diodo 1N4007 |
| K701 | JD1914 | Relé 12 V 30/40 A, 5 pinos | 1 | High-side do solenoide do VTEC. O pino 87a fica sem uso | Relés | Relé JD1914 |
| J701 | Faston fêmea 6,3 mm | Soquete de 5 terminais | 1 | Soquete do JD1914 (A1, A2, 30, 87 e 87a) | Relés | Terminal Faston fêmea 6,3 mm (a lista pede 10) |
| J801–J813 | engate macho/fêmea | Par de emenda por fio cortado | 13 | Um par por conector do chicote: alimentação, massas, UART, wideband, MAP, TPS, CLT, IAT, CKP, CMP, bicos, bobinas, relés | Conectores | Kit JAVORINE 135PCAS (2,8 / 4,8 / 6,3 mm) |
| U801 | Waveshare ESP32-S3-Touch-LCD-4.3 | Módulo de tela | 1 | Só a interface. Liga no DevKit por UART: TX, RX e GND, em 3,3 V | Conectores | Tela Waveshare, opção com toque, AliExpress |

Bitola dos terminais JAVORINE, desenhada na folha: 6,3 mm em IG1, IGP, PG e nos fios grossos de 12 V; 4,8 mm nos bicos e nas bobinas (bitola a confirmar); 2,8 mm em sensores, UART, wideband, IACV, NEP e VTEC.

## Só na montagem de mesa, ou nota — não vai na folha

| Peça | Qtd | Para que serve | Item da lista de compras |
|---|---|---|---|
| Segunda ESP32-S3 DevKitC-1 N8R2 | 1 | Simula a roda fônica na mesa e fica de reserva | ESP32-S3 DevKitC-1 N8R2 |
| LEDs com resistor de cerca de 1 kΩ (ou lâmpadas de 12 V) | ~8 | Fazem o papel dos 4 bicos e das 4 bobinas, piscando na mesa | Para a mesa: lâmpadas ou LEDs com ~1 kΩ |
| Potenciômetro 10 kΩ | 3 | Fingem MAP, TPS e temperatura | Para a mesa: potenciômetros 10 kΩ |
| TIP122 TO-220 | 3 | Reserva para acionar relé na mesa. Um já está com o Eduardo | TIP122 TO-220 |
| Borne 2 vias KF128 | 15 | Liga e solta fio na mesa sem soldar de novo | Borne 2 vias KF128 |
| Isolador USB ADuM3160 | 1 | Protege o notebook quando o ESP está no 12 V. Opcional | Isolador USB ADuM3160 |
| Placa de fenolite ilhada | 3 | Onde soldar o protótipo | Placa fenolite ilhada |
| Caixa plástica 200×120×75 mm | 1 | Guarda o protótipo. A caixa do carro ainda não está decidida | Caixa plástica 200×120×75 mm |
| Ferro de solda, fonte de 12 V, multímetro e osciloscópio | — | Montar e medir na mesa | Ferramentas: pegar no laboratório da Inteli |

## Fora da folha de propósito

Imobilizador, CAN do painel, ar-condicionado, sensor de detonação e condicionador VR (MAX9926). Os sensores de giro do Fit são Hall de 3 fios.
