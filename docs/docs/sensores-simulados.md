---
title: Sensores Simulados na Bancada
slug: /sensores-simulados
sidebar_position: 8
---

# Sensores Simulados na Bancada

<div style={{textAlign: 'justify'}}>

&emsp;Na bancada, potenciômetros fazem o papel dos sensores do motor. Esta página descreve a conversão da task 1.5.1.3: como a tensão de cada potenciômetro vira um valor com unidade, e como uma tensão fora da faixa é marcada como **inválida**. Não é a leitura de todos os sensores do carro.

## Onde está o código

- `src/firmware/core/ecu_sensor.h` e `ecu_sensor.c`: a conversão, em C99 puro, sem `Arduino.h`
- `src/firmware/test/test_sensor.c`: os testes que rodam no computador

## A conversão

&emsp;Cada sensor é uma reta entre dois pontos. A tensão `mv_min` vale `val_min` e a tensão `mv_max` vale `val_max`:

```text
se mv < mv_min  -> inválido (LOW)
se mv > mv_max  -> inválido (HIGH)
senão  valor = val_min + (mv - mv_min) × (val_max - val_min) / (mv_max - mv_min)
```

&emsp;O resultado é arredondado para o inteiro mais próximo, com o meio se afastando do zero. Quando a tensão é inválida, **nada é escrito na saída**, então um valor ruim nunca passa por bom. `LOW` e `HIGH` são separados porque apontam defeitos diferentes: fio solto ou curto com o terra de um lado, curto com a alimentação do outro.

## Faixas de bancada

&emsp;A faixa válida vai de 150 a 3150 mV. A folga nas pontas é o que permite detectar defeito: um sinal preso em 0 V ou em 3,3 V cai fora dela. As grandezas e unidades são as mesmas da bancada da HMI, para os dois lados falarem a mesma língua. **Os limites de 150 e 3150 mV são valores de bancada escolhidos para este teste**, e não a faixa de nenhum sensor do carro.

<div align="center">

<small><strong>Quadro 1 - Conversão de tensão para grandeza nos potenciômetros de bancada</strong></small>

| Potenciômetro | 150 mV | 1650 mV | 3150 mV | Unidade no código | Passo |
|---|---|---|---|---|---|
| MAP (carga) | 20,0 kPa | 60,0 kPa | 100,0 kPa | kPa x10 | 1 mV ≈ 0,027 kPa |
| CLT (temperatura do motor) | -10,0 °C | 50,0 °C | 110,0 °C | °C x10 | 1 mV = 0,04 °C |
| TPS (borboleta) | 0 % | 50 % | 100 % | % | 30 mV = 1 % |

<small>Fonte: Autoria própria (`src/firmware/test/test_sensor.c`).</small>

</div>

&emsp;O potenciômetro de rotação não entra aqui: a leitura de rotação é da task 1.5.1.2, pelo sinal da roda fônica.

## Como usar no ESP

```c
static const ecu_sensor_linear_t map_cfg = {150, 3150, 200, 1000}; /* kPa x10 */

const uint16_t mv = (uint16_t)analogReadMilliVolts(PIN_POT_MAP);
int16_t map_kpa_x10;

if (ecu_sensor_convert(&map_cfg, mv, &map_kpa_x10) == ECU_SENSOR_OK) {
    Serial.printf("MAP = %d.%d kPa\n", map_kpa_x10 / 10, map_kpa_x10 % 10);
} else {
    Serial.println("MAP invalido");
}
```

&emsp;A função recebe **milivolts**, e não a contagem do ADC. No Arduino-ESP32, `analogReadMilliVolts` aplica a calibração do chip. O ADC do ESP32 é menos linear perto das pontas da faixa, então os limites de 150 e 3150 mV precisam ser **conferidos na placa** com um multímetro e ajustados se necessário.

## Como rodar os testes

```bash
make -C src/firmware/test
```

&emsp;Os testes cobrem as três conversões, o arredondamento (inclusive em valores negativos), as bordas da faixa, sensor invertido, valores extremos e configuração inválida. Para conferir que reprovam quando a conta muda, o código foi alterado de propósito de dez formas, e o teste reprovou em todas.

## Limitações atuais

- **Não foi executado em um ESP32.** O critério de cada potenciômetro virar um valor com unidade **no Serial** depende da placa.
- **As faixas são de bancada.** Cada sensor real vai ter a sua própria configuração, e um NTC de temperatura não é linear: vai precisar de uma curva, e não desta reta.
- **Sem filtro** de ruído nem debounce de falha. Uma única leitura fora da faixa já é marcada como inválida.

## Referências

- ESPRESSIF. _Arduino-ESP32: ADC._ Disponível em: [https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html). Acesso em: 30 nov. 2026.
- ISO/IEC 9899:1999. _Programming languages — C._ Padrão C99, usado para manter o núcleo portável entre o ESP32 e o computador.
- Páginas deste projeto: [Estudo de Hardware](/estudo-hardware-ecu) (sensores) e [Teoria do Motor](/teoria-do-motor).

</div>
