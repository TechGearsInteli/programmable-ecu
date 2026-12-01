---
title: Arquitetura
slug: /arquitetura
sidebar_position: 2
---

# Arquitetura do Sistema

<div style={{textAlign: 'justify'}}>

Task: 1.10.1.7 - Reescrever a arquitetura (retirar OBD como caminho de controle) (#191)

&emsp;A ECU TechGears do Fit da liga tem **duas placas**. O **ESP32 do motor** lê os sensores, calcula o tempo de bico e o avanço e comanda as saídas. A **ESP32-S3 com tela de 4,3" touch** só mostra e calibra. As duas conversam por UART, a 20 mensagens por segundo. Nenhum fio de sensor, bico ou bobina chega à S3. O notebook grava firmware e acompanha dados; ele não é o calibrador obrigatório.

&emsp;O cálculo mora no núcleo em C de `src/firmware/common`. A tela pede um número e o ESP do motor confere o limite e responde com o valor que está valendo. Detalhe do frame em [Protocolo UART](/protocolo-uart). Detalhe do tempo de injeção e dos mapas em [Núcleo de cálculo e calibração](/nucleo-calibracao). As telas em [HMI na S3](/hmi-s3).

## Diagrama

```mermaid
flowchart TB
    sensores["Carro: sensores\nCKP e CMP Hall, MAP, TPS, CLT, IAT\nwideband RT, LSU 4.9, 0 a 5 V"]
    cond["Condicionamento\ndivisor em MAP, TPS e wideband\npull-up 3,3 V em CLT, IAT, CKP e CMP"]
    esp["ESP32 do motor\nnucleo em src/firmware/common\ncalcula bico e ignicao"]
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

&emsp;O bloco acima é o resumo. O desenho abaixo mostra as peças como elas são: o que já está no Fit, o que a TechGears faz e o que ainda precisa ser medido neste carro. A fonte editável é o SVG; o PNG é a exportação.

<div align="center">

![Integração da ECU no Fit](./img/diagrama-sistema/carro.png)

<small><strong>Figura 1 - Integração no Fit EX 1.5 Manual 2006, motor L15A6</strong></small>

Fonte: desenho da equipe. Fonte editável: `docs/docs/img/diagrama-sistema/carro.svg` (invólucro diagrams.net em `carro.drawio`). Pinos citados são do manual e ainda estão a confirmar neste carro.

</div>

<div align="center">

![Bancada da ECU](./img/diagrama-sistema/mesa.png)

<small><strong>Figura 2 - Mesa: calculadora, roda simulada em 12+1, potenciômetros e lâmpadas</strong></small>

Fonte: desenho da equipe. Fonte editável: `docs/docs/img/diagrama-sistema/mesa.svg` (invólucro diagrams.net em `mesa.drawio`).

</div>

&emsp;O condicionamento fica no meio, entre o carro e o ESP do motor. MAP, TPS e a wideband 0–5 V passam por divisor e proteção. CLT e IAT são termistores: pull-up de 3,3 V e proteção, sem um segundo divisor. CKP e CMP, Hall de 3 fios segundo o manual, entram com pull-up de 3,3 V, resistor em série e clamp. A S3 não aparece nesse caminho. O notebook entra só por USB, para gravar o programa e olhar os dados.

## O que entra no ESP do motor

&emsp;Os sensores do Fit vão direto para o ESP32 do motor, depois do divisor e da proteção. O pino do ESP trabalha em 3,3 V. Sinal de 5 V ou pulso de 12 V não encosta no GPIO cru.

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

## Referências

- BOSCH MOTORSPORT. _Lambda Sensor LSU 4.9._ Abstatt: Bosch Engineering. Disponível em: [https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/](https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/). Acesso em: 1 dez. 2026. A sonda só opera com controlador próprio; a página da ECU lê a saída 0–5 V desse controlador.
- ESPRESSIF. _ESP32 Series Datasheet._ Xangai: Espressif Systems, 2026. Disponível em: [https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf). Acesso em: 1 dez. 2026.
- NXP. _74HC244; 74HCT244: Octal buffer/line driver; 3-state._ Eindhoven: NXP Semiconductors, 2021. Disponível em: [https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf](https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf). Acesso em: 1 dez. 2026.
- TECHGEARS. Contexto das decisões, protocolo UART, núcleo de calibração e HMI na S3. Neste repositório: `docs/docs/contexto-decisoes.md`, `docs/docs/protocolo-uart.md`, `docs/docs/nucleo-calibracao.md` e `docs/docs/hmi-s3.md`.

</div>
