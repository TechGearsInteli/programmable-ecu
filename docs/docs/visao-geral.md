---
title: Visão Geral
slug: /
sidebar_position: 1
---

# Programmable ECU

<div style={{textAlign: 'justify'}}>

&emsp;A **Programmable ECU** é a central de código aberto da [TechGears](https://techgears.app), clube universitário do Inteli. Ela entra no lugar da central Honda do **Fit EX 1.5 Manual 2006** da liga (motor L15A6), no mesmo plugue, sem cortar o chicote do carro até cada sensor. Isso só acontece depois que o programa funciona na mesa.

&emsp;São duas placas. O **ESP32 do motor** é a calculadora: lê os sensores, calcula o tempo de bico e o avanço, e comanda as saídas. O núcleo está em `src/firmware/common`. A **ESP32-S3 com tela de 4,3"** é só a interface (LVGL): mostra e pede. As duas conversam por UART, a 20 mensagens por segundo. Nenhum fio de sensor, bico ou bobina vai à tela. O notebook grava o firmware e acompanha os dados. Ele não é o calibrador, e não há página web nem Wi-Fi nesse caminho. A porta OBD do carro não comanda o motor.

<div align="center">

![Integração da ECU no Fit](./img/diagrama-sistema/carro.png)

<small><strong>Figura 1 - O que já está no Fit e o que a TechGears faz</strong></small>

Fonte: desenho da equipe. O detalhe, a mesa e a fonte editável estão na página de [Arquitetura](/arquitetura).

</div>

## O que você vai encontrar aqui

&emsp;O que já está escrito neste site:

- **[Contexto das decisões](/contexto-decisoes)**: o recorte em vigor
- **[Arquitetura](/arquitetura)**: as duas placas, o diagrama pictórico do carro e o da mesa
- **[Teoria do motor](/teoria-do-motor)**: o ciclo e o que a ECU calcula
- **[Protocolo UART](/protocolo-uart)**, **[núcleo de calibração](/nucleo-calibracao)** e **[HMI na S3](/hmi-s3)**: o que o código da `main` já faz

&emsp;Hardware, instalação no veículo, o passo a passo de calibração na tela e o troubleshooting ainda vão entrar. São as tasks seguintes da mesma história de documentação. Não há controle do motor pela porta OBD.

## Repositório

&emsp;O código-fonte está em [github.com/TechGearsInteli/programmable-ecu](https://github.com/TechGearsInteli/programmable-ecu).

</div>
