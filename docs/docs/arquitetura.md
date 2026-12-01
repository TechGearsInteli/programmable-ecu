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
    sensores["Carro: sensores\nCKP e CMP Hall, MAP, TPS, ECT, IAT\nwideband RT, LSU 4.9, 0 a 5 V"]
    cond["Condicionamento\ndivisor e protecao"]
    esp["ESP32 do motor\nnucleo em src/firmware/common\ncalcula bico e ignicao"]
    mos["MOSFETs dos bicos"]
    buf["Buffer 74HCT244\nbobinas com ICM"]
    rel["Reles\nbomba e VTEC"]
    nep["Saida NEP\nconta-giros e EPS"]
    s3["ESP32-S3\ntela 4,3 pol touch, LVGL\nso mostra e calibra"]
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

&emsp;O condicionamento fica no meio, entre o carro e o ESP do motor. A S3 não aparece nesse caminho. O notebook entra só por USB, nas duas placas, para gravar o programa e olhar o que a UART já está mandando.

## O que entra no ESP do motor

&emsp;Os sensores do Fit vão direto para o ESP32 do motor, depois do divisor e da proteção. O pino do ESP trabalha em 3,3 V. Sinal de 5 V ou pulso de 12 V não encosta no GPIO cru.

<div align="center">

<small><strong>Quadro 1 - Entradas do ESP do motor</strong></small>

| Sinal | O que é | Como chega no ESP |
| --- | --- | --- |
| CKP | Posição do virabrequim, sensor Hall | Pulso, com proteção, para a entrada de giro |
| CMP | Posição do comando, sensor Hall | Pulso, com proteção, para a fase |
| MAP | Pressão do coletor | Tensão analógica, com divisor e proteção |
| TPS | Posição da borboleta | Tensão analógica, com divisor e proteção |
| ECT | Temperatura do líquido de arrefecimento | Tensão analógica, com divisor e proteção |
| IAT | Temperatura do ar admitido | Tensão analógica, com divisor e proteção |
| Wideband RT | Controlador da sonda Bosch LSU 4.9 | Saída 0–5 V, com divisor para a faixa de 3,3 V |

Fonte: elaborado pelos autores, a partir do recorte da ECU TechGears (task 1.10.1.7).

</div>

&emsp;A sonda LSU 4.9 não liga no ADC. Quem entrega 0–5 V é o controlador wideband RT. Esse valor serve para ver a mistura. Malha fechada que reescreve o mapa sozinha está fora deste desenho: o tempo de bico continua saindo da tabela do ESP do motor.

&emsp;No núcleo e na tela, a temperatura do líquido ainda se chama CLT. É o mesmo canal do ECT desta página.

## O que o ESP do motor comanda

&emsp;O ESP32 sem tela é a calculadora. A cada posição do virabrequim ele lê a célula de combustível e a de ignição, aplica as correções e programa o pulso. A gravação do mapa na flash só ocorre com o motor parado.

<div align="center">

<small><strong>Quadro 2 - Saídas do ESP do motor</strong></small>

| Saída | Peça no meio | O que aciona |
| --- | --- | --- |
| Bicos | MOSFET de cada injetor | Pulso de injeção. O relé não pulsa bico |
| Bobinas | Buffer 74HCT244 | Pulso para a bobina que já tem módulo de ignição (ICM) |
| Bomba e VTEC | Relé | Carga que liga e permanece ligada |
| Conta-giros e EPS | Saída NEP | Pulso de rotação para o painel e para a direção elétrica |

Fonte: elaborado pelos autores, a partir do recorte da ECU TechGears (task 1.10.1.7).

</div>

&emsp;O GPIO do ESP é 3,3 V. O MOSFET de bico liga com esse nível no gate. O 74HCT244 fica na ignição para entregar ao ICM um pulso no nível que o módulo da bobina espera. Relé não substitui esse pulso: relé é para bomba e VTEC.

## A tela

&emsp;A HMI é uma ESP32-S3 com tela de 4,3 polegadas, touch capacitivo, desenhada com LVGL. Ela mostra o painel e pede mudança de célula, correção e ficha. Quem aceita ou recusa é o ESP do motor.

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
| MOSFET de bico, 74HCT244 com ICM, relé de bomba e VTEC, saída NEP | Malha fechada de lambda que aprende o mapa sozinha |
| Notebook só para gravar e acompanhar | Emular a rede Honda ou o imobilizador |

Fonte: elaborado pelos autores, alinhado ao contexto de decisões da equipe e à task 1.10.1.7.

</div>

## Referências

- BOSCH MOTORSPORT. _Lambda Sensor LSU 4.9._ Abstatt: Bosch Engineering. Disponível em: [https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/](https://www.bosch-motorsport.com/products/sensors/lambda/lambda-sensor-lsu-4-9/). Acesso em: 1 dez. 2026. A sonda só opera com controlador próprio; a página da ECU lê a saída 0–5 V desse controlador.
- ESPRESSIF. _ESP32 Series Datasheet._ Xangai: Espressif Systems, 2026. Disponível em: [https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf). Acesso em: 1 dez. 2026.
- NXP. _74HC244; 74HCT244: Octal buffer/line driver; 3-state._ Eindhoven: NXP Semiconductors, 2021. Disponível em: [https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf](https://www.nxp.com/docs/en/data-sheet/74HC_HCT244.pdf). Acesso em: 1 dez. 2026.
- TECHGEARS. Contexto das decisões, protocolo UART, núcleo de calibração e HMI na S3. Neste repositório: `docs/docs/contexto-decisoes.md`, `docs/docs/protocolo-uart.md`, `docs/docs/nucleo-calibracao.md` e `docs/docs/hmi-s3.md`.

</div>
