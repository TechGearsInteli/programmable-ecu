/*
 * ecu_sensor.h - Conversao de tensao de sensor para unidade de engenharia.
 *
 * Task 1.5.1.3. Na bancada, potenciometros fazem o papel dos sensores. Cada
 * um vira um valor com unidade por uma reta entre dois pontos, e tensao fora
 * da faixa valida e marcada como invalida em vez de virar um numero qualquer.
 *
 * A funcao recebe MILIVOLTS, nao a contagem do ADC: quem le o pino converte
 * (no Arduino-ESP32, analogReadMilliVolts usa a calibracao do chip).
 *
 * C99 puro, so inteiros, sem Arduino.h.
 */
#ifndef ECU_SENSOR_H
#define ECU_SENSOR_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/*
 * Sensor linear: mv_min vale val_min e mv_max vale val_max. A faixa
 * [mv_min, mv_max] (com as pontas) e a unica valida. Precisa de
 * mv_min < mv_max. val_max pode ser menor que val_min (sensor invertido).
 * A unidade de val_min e val_max e a que o chamador quiser.
 */
typedef struct {
    uint16_t mv_min;
    uint16_t mv_max;
    int16_t val_min;
    int16_t val_max;
} ecu_sensor_linear_t;

typedef enum {
    ECU_SENSOR_OK = 0,
    /* Tensao abaixo da faixa: por exemplo, curto com o terra ou fio solto. */
    ECU_SENSOR_LOW,
    /* Tensao acima da faixa: por exemplo, curto com a alimentacao. */
    ECU_SENSOR_HIGH,
    /* Ponteiro nulo ou mv_min >= mv_max. */
    ECU_SENSOR_BAD_CONFIG
} ecu_sensor_status_t;

/*
 * Converte mv no valor de engenharia, arredondado para o inteiro mais proximo
 * (o meio se afasta do zero). So escreve em *out quando devolve ECU_SENSOR_OK,
 * entao um valor invalido nunca passa por bom.
 */
ecu_sensor_status_t ecu_sensor_convert(const ecu_sensor_linear_t *s, uint16_t mv,
                                       int16_t *out);

#ifdef __cplusplus
}
#endif

#endif /* ECU_SENSOR_H */
