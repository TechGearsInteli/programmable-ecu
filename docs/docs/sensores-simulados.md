---
title: Sensores simulados na bancada
slug: /sensores-simulados
sidebar_position: 8
---

<div style={{textAlign: 'justify'}}>

# Sensores simulados na bancada

Projeto: Programmable ECU - TechGears Inteli  
Task: 1.5.1.3 (leitura dos sensores simulados, #135)  
Código: `src/firmware/common/` (`ecu_sensor`) e `src/firmware/motor-bench/`

## O que esta página cobre

&emsp;Na mesa, potenciômetros de 3,3 V fazem o papel dos sensores. `ecu_sensor_convert()` transforma milivolts numa grandeza e marca tensão fora da faixa como inválida, sem escrever na saída. A bancada (`motor-bench`) usa essa função no lugar do `map()` do Arduino.

&emsp;A faixa **150 a 3150 mV** é só desse pot de 3,3 V. Os sensores do Fit são 0–5 V e não usam esses números. A faixa da mesa está num lugar só, `ECU_BENCH_POT_MV_MIN` e `ECU_BENCH_POT_MV_MAX` em `ecu_sensor.h`. MAP, CLT, TPS e RPM da bancada leem esses dois defines.

## Onde está o código

- `src/firmware/common/include/ecu/ecu_sensor.h` e `src/firmware/common/src/ecu_sensor.c`: a conversão e a faixa da mesa
- `src/firmware/common/test/test_sensor.c`: testes no computador, no mesmo CI dos outros testes do common
- `src/firmware/motor-bench/src/main.cpp`: lê o pot em milivolts e chama `ecu_sensor_convert`

## A conversão

&emsp;Cada sensor é uma reta. A tensão `mv_min` vale `val_min` e `mv_max` vale `val_max`. O meio do arredondamento se afasta do zero, porque a temperatura pode ser negativa.

```text
se mv < mv_min  -> inválido (LOW), a saída não muda
se mv > mv_max  -> inválido (HIGH), a saída não muda
senão  valor = val_min + (mv - mv_min) × (val_max - val_min) / (mv_max - mv_min)
```

&emsp;`LOW` e `HIGH` separam curto com o terra de curto com a alimentação. Na mesa, leitura inválida deixa o RPM em 0 (motor parado, dá para gravar) e MAP, CLT e TPS no início da escala. O Serial avisa qual pot saiu da faixa.

## Faixa da mesa, não a do Fit

&emsp;O pot da mesa é alimentado em 3,3 V. A folga abaixo de 150 mV e acima de 3150 mV existe para um fio preso em 0 V ou em 3,3 V cair fora da reta. Um sensor do carro em 0–5 V, quando for ligado, ganha a própria `ecu_sensor_linear_t`. Não se reaproveita 150–3150.

<div align="center">

<small><strong>Quadro 1 - Pots de 3,3 V da mesa, com a faixa atual de 150 a 3150 mV</strong></small>

| Potenciômetro | 150 mV | 1650 mV | 3150 mV | Unidade no código |
|---|---|---|---|---|
| MAP (carga) | 20,0 kPa | 60,0 kPa | 100,0 kPa | kPa ×10 |
| CLT (temperatura do motor) | −10,0 °C | 50,0 °C | 110,0 °C | °C ×10 |
| TPS (borboleta) | 0 % | 50 % | 100 % | % |
| RPM | 250 rpm | — | 7000 rpm | rpm |

Fonte: elaborado pelos autores, a partir de `ECU_BENCH_POT_MV_MIN` e `ECU_BENCH_POT_MV_MAX`.

</div>

&emsp;A roda fônica de verdade continua na task de rotação. O pot de RPM desta página é só o da mesa.

## Como a bancada chama

```c
const uint16_t mv = (uint16_t)analogReadMilliVolts(PIN_POT_MAP);
int16_t map_kpa_x10;
if (ecu_sensor_convert(&ECU_BENCH_MAP_KPA_X10, mv, &map_kpa_x10) == ECU_SENSOR_OK) {
    /* usa map_kpa_x10 */
}
```

&emsp;A função recebe milivolts. No Arduino-ESP32, `analogReadMilliVolts` aplica a calibração do chip. O ADC fica menos linear nas pontas, então 150 e 3150 mV ainda precisam ser conferidos na placa com um multímetro. Se a folga mudar, o ajuste é nos dois defines.

## Limitações

- A conta foi conferida no computador. O valor no Serial da placa ainda depende da bancada.
- Um NTC de verdade não é esta reta. Ele pede uma curva.
- Uma leitura fora da faixa já vale como inválida. Não há filtro nem debounce.

## Referências

- ESPRESSIF. _Arduino-ESP32: ADC._ Disponível em: [https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html). Acesso em: 30 nov. 2026.
- ISO/IEC 9899:1999. _Programming languages — C._ Padrão C99.
- Páginas deste projeto: [Núcleo de cálculo e calibração](/nucleo-calibracao), [Estudo de Hardware](/estudo-hardware-ecu) e [Teoria do Motor](/teoria-do-motor).

</div>
