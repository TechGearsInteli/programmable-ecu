---
title: Arquitetura
slug: /arquitetura
sidebar_position: 2
---

# Arquitetura do Sistema

<div style={{textAlign: 'justify'}}>

Task: 1.10.1.7 - Reescrever a arquitetura (retirar OBD como caminho de controle) (#191)

&emsp;A calculadora do motor, decisão de 1º de dezembro de 2026, é a **ESP32-S3 DevKitC-1 N8R2** (clone OEM da Smartkits). São duas placas desse modelo: uma no motor e uma de reserva, que na mesa simula a roda fônica. Ela substitui a ESP32 DevKitC V4 clássica. A IHM é outra peça, a **Waveshare ESP32-S3-Touch-LCD-4.3**, e não é essa DevKit. A calculadora lê os sensores, calcula o tempo de bico e o avanço e comanda as saídas. A tela só mostra e calibra. As duas conversam por UART, a 20 mensagens por segundo. Nenhum fio de sensor, bico ou bobina chega à tela. O notebook grava firmware e acompanha dados; ele não é o calibrador obrigatório.

&emsp;O cálculo mora no núcleo em C de `src/firmware/common`. A tela pede um número e o ESP do motor confere o limite e responde com o valor que está valendo. Detalhe do frame em [Protocolo UART](/protocolo-uart). Detalhe do tempo de injeção e dos mapas em [Núcleo de cálculo e calibração](/nucleo-calibracao). As telas em [HMI na S3](/hmi-s3).

## Diagrama

```mermaid
flowchart TB
    sensores["Carro: sensores\nCKP e CMP Hall, MAP, TPS, CLT, IAT\nwideband RT, LSU 4.9, 0 a 5 V"]
    cond["Condicionamento\ndivisor em MAP, TPS e wideband\npull-up 3,3 V em CLT, IAT, CKP e CMP"]
    esp["ESP32-S3 DevKitC-1 N8R2\nnucleo em src/firmware/common\ncalcula bico e ignicao"]
    mos["MOSFETs\nbicos, ventoinha e IACV"]
    buf["Buffer 74HCT244\nbobinas com ignitor"]
    rel["Terra dos reles do carro\nE7 e E10\nmais rele high-side do VTEC"]
    nep["Saida NEP\nconta-giros e EPS"]
    s3["ESP32-S3 Waveshare\ntela 4,3 pol touch, LVGL\nso mostra e calibra"]
    note["Notebook\ngrava firmware e ve dados\nnao e calibrador obrigatorio"]

    sensores --> cond --> esp
    esp --> mos
    esp --> buf
    esp --> rel
    esp --> nep
    esp <-->|"UART, 20 mensagens/s\nTX, RX e GND em 3,3 V"| s3
    note -.->|"USB"| esp
    note -.->|"USB"| s3
```

&emsp;O bloco acima é o resumo. As figuras abaixo são fio a fio: cada faixa colorida é uma ligação, com o pino Honda no meio e o GPIO da S3 N8R2 na ponta. A fonte editável é o SVG. O firmware do repositório ainda usa os pinos da ESP32 clássica (pots em 35, 33, 32 e 34; UART em 17 e 16). O Lucas troca esses números num PR só de código. O desenho já é o mapa novo.

<div align="center">

![Entradas do carro, fio a fio](./img/diagrama-sistema/carro.png)

<small><strong>Figura 1 - Carro, entradas: sensor, plugue Honda, condicionamento e GPIO da S3 N8R2</strong></small>

Fonte: desenho da equipe. SVG editável: `docs/docs/img/diagrama-sistema/carro.svg`. Pinos Honda: manual L15A1 IN / L15A6, a confirmar neste carro.

</div>

<div align="center">

![Saídas do carro, fio a fio](./img/diagrama-sistema/carro-saidas.png)

<small><strong>Figura 2 - Carro, saídas: GPIO, driver com pull-down de 10 kΩ, plugue e peça</strong></small>

Fonte: desenho da equipe. SVG editável: `docs/docs/img/diagrama-sistema/carro-saidas.svg`.

</div>

<div align="center">

![Alimentação, terras e UART](./img/diagrama-sistema/carro-alimentacao.png)

<small><strong>Figura 3 - Carro, alimentação, terras e UART. O E7 não tem GPIO</strong></small>

Fonte: desenho da equipe. SVG editável: `docs/docs/img/diagrama-sistema/carro-alimentacao.svg`.

</div>

<div align="center">

![Mesa, fio a fio](./img/diagrama-sistema/mesa.png)

<small><strong>Figura 4 - Mesa: reserva S3 N8R2 na roda 12+1, potenciômetros, lâmpadas e os mesmos GPIOs</strong></small>

Fonte: desenho da equipe. SVG editável: `docs/docs/img/diagrama-sistema/mesa.svg`. O firmware de bancada ainda não acende essas lâmpadas.

</div>

&emsp;MAP, TPS e a wideband 0–5 V passam por divisor e proteção, com teto de cerca de 2,8 V no pino, porque o ADC da S3 é preciso só até cerca de 2,9 V. CLT e IAT são termistores: pull-up de 3,3 V e proteção, sem um segundo divisor, com o mesmo teto. CKP e CMP, Hall de 3 fios segundo o manual, entram com pull-up de 3,3 V, resistor em série e clamp. Todo gate de MOSFET e toda entrada do 74HCT244 levam pull-down de 10 kΩ. O /OE do 74HCT244, que liga ou desliga as quatro bobinas de uma vez, vai no GPIO 38 com pull-up de 10 kΩ para 5 V: as bobinas nascem desligadas e só ligam depois que o firmware sincroniza o giro (decisão de 2 de dezembro de 2026). Na DevKitC v1.1 o GPIO 38 é o LED RGB; se a placa for essa versão, o /OE passa para o 48. A tela não entra nesse caminho. O notebook entra só por USB.

## O que entra no ESP do motor

&emsp;Os sensores do Fit vão para a ESP32-S3 DevKitC-1 N8R2, depois do condicionamento. O pino trabalha em 3,3 V, e o analógico não passa de cerca de 2,8 V. Sinal de 5 V ou pulso de 12 V não encosta no GPIO cru.

<div align="center">

<small><strong>Quadro 1 - Entradas do ESP do motor</strong></small>

| Sinal | O que é | Como chega no ESP |
| --- | --- | --- |
| CKP | Posição do virabrequim, Hall de 3 fios (manual: A7) | Pull-up de 3,3 V, série e clamp. Pino a confirmar no carro |
| CMP | Posição do comando, Hall de 3 fios (manual: A26) | Pull-up de 3,3 V, série e clamp. Pino a confirmar no carro |
| MAP | Pressão do coletor, 0–5 V | Divisor e proteção. Os 5 V vêm de regulador dedicado |
| TPS | Posição da borboleta, 0–5 V | Divisor e proteção. Os 5 V vêm de regulador dedicado |
| CLT | Temperatura do líquido (manual: pino B8) | Pull-up de 3,3 V e proteção, sem segundo divisor |
| IAT | Temperatura do ar admitido (manual: B17) | Pull-up de 3,3 V e proteção, sem segundo divisor |
| Wideband RT | Kit RT Performance, sonda Bosch LSU 4.9 | Saída 0–5 V, com divisor. Leitura, não malha fechada |

Fonte: elaborado pelos autores, a partir do recorte da ECU TechGears (task 1.10.1.7).

</div>

&emsp;A sonda LSU 4.9 não liga no ADC. Quem entrega 0–5 V é o controlador do kit wideband RT Performance. Esse valor serve para ver a mistura e, depois, para o datalog. Malha fechada que reescreve o mapa sozinha está fora deste desenho: o tempo de bico continua saindo da tabela do ESP do motor.

&emsp;No núcleo, na tela e nesta documentação o canal se chama CLT. No manual Honda e na pinagem (B8) o mesmo sensor aparece como ECT (Engine Coolant Temperature).

## O que o ESP do motor comanda

&emsp;O ESP32 sem tela é a calculadora. A cada posição do virabrequim ele lê a célula de combustível e a de ignição, aplica as correções e programa o pulso. A gravação do mapa na flash só ocorre com o motor parado.

<div align="center">

<small><strong>Quadro 2 - Saídas do ESP do motor</strong></small>

| Saída | Peça no meio | O que aciona |
| --- | --- | --- |
| Bicos, ventoinha e IACV | MOSFET low-side (lista: IRLZ44N) | Pulso. O relé não pulsa bico. Ventoinha é a FANC (B6). IACV é PWM no A12 |
| Bobinas | Buffer 74HCT244 | Pulso de 5 V para o ignitor. Sem IGBT. Número de fios a confirmar no carro |
| Relé principal e bomba | Terra de relé que o carro já tem | E7 (MRLY) e E10 (FPR). A caixa não acrescenta outro relé de bomba |
| VTEC | Relé high-side nosso (ex.: DNI 0110) | Solenoide 12 V do carro (B15). Pode começar desligado |
| Conta-giros e EPS | Saída NEP (E26) | Pulso de rotação. Sem ele a EPS pode cortar a assistência |

Fonte: elaborado pelos autores, a partir do recorte da ECU TechGears (task 1.10.1.7).

</div>

&emsp;O GPIO do ESP é 3,3 V. O MOSFET de bico, de ventoinha e de IACV liga com esse nível no gate. O 74HCT244 fica na ignição para entregar ao ignitor um pulso de 5 V. A bomba já tem relé no carro: a caixa só aterra o comando. O relé que a TechGears acrescenta é o do VTEC, em high-side. Os números de pino são do manual do L15A6 e ainda serão conferidos neste Fit.

## A tela

&emsp;A HMI é a Waveshare ESP32-S3-Touch-LCD-4.3, versão com toque, escolhida em 1º de dezembro de 2026. Nada foi comprado ainda, e o Celso ainda confirma o LVGL nessa placa. O desenho das telas é LVGL. A tela mostra o painel e pede mudança de célula, correção e ficha. Quem aceita ou recusa é o ESP do motor.

&emsp;A ligação entre as placas são três fios em 3,3 V: TX, RX e GND. A telemetria sai 20 vezes por segundo (a cada 50 ms). Pedido de calibração usa a mesma UART, com resposta. Se a tela travar ou for desligada, o motor continua com o último mapa válido.

&emsp;Não há sensor, bico, bobina, 12 V nem wideband na S3.

## O notebook

&emsp;O notebook serve para gravar o firmware do ESP do motor e o da S3, e para ver dados enquanto se desenvolve. A calibração do carro é a tela. Não há página no navegador, não há Wi-Fi no caminho do mapa e não há calibrador de PC obrigatório.

## O que o OBD não faz

&emsp;A porta de diagnóstico do carro, OBD inclusive, entrega o que a central original já calculou. Ela não lê o sinal elétrico dos sensores da nossa ECU e não aciona bico, bobina, relé nem a saída NEP. Por isso o OBD não é caminho de leitura para o controle. A nossa caixa não consulta essa porta para decidir injeção ou ignição.

## O que fica de fora

<div align="center">

<small><strong>Quadro 3 - Dentro e fora deste desenho</strong></small>

| Dentro | Fora |
| --- | --- |
| Duas placas: ESP32 do motor e ESP32-S3 com tela | Uma placa só, com motor, tela e Wi-Fi |
| Sensores direto, com divisor e proteção | Ler o motor pela porta OBD para controlar |
| Núcleo em `src/firmware/common` como autoridade do mapa | Calibração por navegador |
| UART a 20 mensagens por segundo | Fio de sensor, bico ou bobina na S3 |
| MOSFET de bico, ventoinha e IACV; 74HCT244; terra dos relés do carro; relé do VTEC; NEP | Malha fechada de lambda que aprende o mapa sozinha |
| Notebook só para gravar e acompanhar | Emular a rede Honda ou o imobilizador |

Fonte: elaborado pelos autores, alinhado ao contexto de decisões da equipe e à task 1.10.1.7.

</div>

## Ligações fio a fio

&emsp;A coluna GPIO é o mapa da S3 N8R2, de 1º de dezembro de 2026. A coluna do pino Honda veio da tabela de conectores A, B e E do manual do L15A1 IN e do L15A6, e do diagrama de circuito da mesma seção. Ainda não foi medida neste Fit. O retorno do CLT não tem terminal numerado nessa extração: a tabela só nomeia o sinal em B8. O segundo fio do IAT aparece no diagrama junto de um GRN/BLK, a mesma cor do SG2 (A10), e fica marcado como confirmação.

<div align="center">

<small><strong>Quadro 4 - Ligações da calculadora S3 N8R2 até o Fit</strong></small>

| De | Para | Pino Honda | GPIO S3 N8R2 | Tipo | Status |
| --- | --- | --- | --- | --- | --- |
| CKP sinal | Condicionamento e GPIO | A7 | 7 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| CMP sinal | Condicionamento e GPIO | A26 | 8 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| MAP sinal | Divisor, teto ~2,8 V | A19 | 1 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| TPS sinal | Divisor, teto ~2,8 V | A15 | 2 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| CLT sinal | Pull-up 3,3 V, teto ~2,8 V | B8 | 4 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| IAT sinal | Pull-up 3,3 V, teto ~2,8 V | B17 | 5 | sinal | mapa S3 N8R2; pino a confirmar no carro |
| Wideband 0–5 V | Divisor, teto ~2,8 V | não passa no plugue | 6 | sinal | mapa S3 N8R2 |
| GPIO 9 | MOSFET e bico 1 | B5 INJ1 | 9 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 10 | MOSFET e bico 2 | B4 INJ2 | 10 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 11 | MOSFET e bico 3 | B3 INJ3 | 11 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 12 | MOSFET e bico 4 | B2 INJ4 | 12 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 13 | 74HCT244 e bobina 1 | A30 | 13 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 14 | 74HCT244 e bobina 2 | A29 | 14 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 21 | 74HCT244 e bobina 3 | A28 | 21 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 47 | 74HCT244 e bobina 4 | A27 | 47 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 38 | /OE do 74HCT244, chave geral das bobinas | não passa no plugue | 38 | nível | pull-up de 10 kΩ para 5 V (02/12/2026); conferir se o 38 é o LED RGB na v1.1 |
| GPIO 15 | MOSFET e IACV | A12 | 15 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 40 | Relé da ventoinha do carro | B6 | 40 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 17 | Relé da bomba do carro | E10 | 17 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 18 | Relé high-side do VTEC | B15 | 18 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| GPIO 16 | Conta-giros e EPS | E26 | 16 | pulso | mapa S3 N8R2; pino a confirmar no carro |
| IG1 | Caixa e base do transistor do E7 | E9 | sem GPIO | 12 V | a confirmar no carro |
| Transistor do E7 | Relé principal 1 | E7 | sem GPIO | terra | a confirmar no carro |
| Regulador 5 V | Alimentação do MAP | A21 VCC1 | sem GPIO | 5 V | a confirmar no carro |
| Regulador 5 V | Alimentação do TPS | A20 VCC2 | sem GPIO | 5 V | a confirmar no carro |
| Massa SG | MAP | A11 SG1 | sem GPIO | terra | a confirmar no carro |
| Massa SG | TPS | A10 SG2 | sem GPIO | terra | a confirmar no carro |
| Retorno do CLT | Massa de sensor | não numerado na tabela | sem GPIO | terra | a confirmar no carro |
| Retorno do IAT | SG2, cor GRN/BLK no diagrama | A10, a confirmar | sem GPIO | terra | a confirmar no carro |
| Terra PG | PG1 e PG2 | A5 e A4 | sem GPIO | terra | a confirmar no carro |
| Terra LG | LG1 e LG2 | A24 e A23 | sem GPIO | terra | a confirmar no carro |
| GPIO 41 TX | RX da tela Waveshare | não passa no plugue | 41 | UART | mapa S3 N8R2; a confirmar na tela Waveshare |
| GPIO 42 RX | TX da tela Waveshare | não passa no plugue | 42 | UART | mapa S3 N8R2; a confirmar na tela Waveshare |

Fonte: mapa de GPIO da equipe (1º dez. 2026) e Honda Fit/Jazz, Fuel and Emissions System Description, L15A1 IN e L15A6, em [hondafitjazz.com](https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html), mais o diagrama de circuito da mesma seção.

</div>

## Referências

- BOSCH MOTORSPORT. _Lambda Sensor LSU 4.9._ Abstatt: Bosch Engineering. Disponível em: [https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/](https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/). Acesso em: 1 dez. 2026. A sonda só opera com controlador próprio; a página da ECU lê a saída 0–5 V desse controlador.
- ESPRESSIF. _ESP32 Series Datasheet._ Xangai: Espressif Systems, 2026. Disponível em: [https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf). Acesso em: 1 dez. 2026.
- NXP. _74HC244; 74HCT244: Octal buffer/line driver; 3-state._ Eindhoven: NXP Semiconductors, 2021. Disponível em: [https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf](https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf). Acesso em: 1 dez. 2026.
- HONDA. _Fuel and Emissions System Description — L15A1 engine (IN model) and L15A6 engine._ Conectores A (31P), B (24P) e E (31P), e o diagrama de circuito da mesma seção. Disponível em: [https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html](https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html). Acesso em: 1 dez. 2026.
- TECHGEARS. Contexto das decisões, protocolo UART, núcleo de calibração e HMI na S3. Neste repositório: `docs/docs/contexto-decisoes.md`, `docs/docs/protocolo-uart.md`, `docs/docs/nucleo-calibracao.md` e `docs/docs/hmi-s3.md`.

</div>
