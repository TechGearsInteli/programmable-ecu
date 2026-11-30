/**
 * @file ecu_sensor.h
 * Converte milivolts de um sensor linear em valor de engenharia.
 *
 * A faixa ECU_BENCH_POT_MV_MIN..MAX e so do potenciometro de 3,3 V da mesa.
 * Os sensores do Fit sao 0-5 V e terao outra faixa. Para trocar a mesa, mude
 * esses dois numeros: MAP, CLT, TPS e RPM da bancada usam os dois.
 *
 * A funcao recebe milivolts, nao a contagem do ADC. C99, sem Arduino.h.
 */
#ifndef ECU_SENSOR_H
#define ECU_SENSOR_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** Pontas validas do pot de 3,3 V da mesa. Nao usar nos sensores 0-5 V do Fit. */
#define ECU_BENCH_POT_MV_MIN 150u
#define ECU_BENCH_POT_MV_MAX 3150u

typedef struct {
    uint16_t mv_min;
    uint16_t mv_max;
    int16_t val_min;
    int16_t val_max;
} ecu_sensor_linear_t;

/** Configuracoes da mesa. A faixa de mV e a dos defines acima. */
extern const ecu_sensor_linear_t ECU_BENCH_MAP_KPA_X10; /* 20,0 a 100,0 kPa */
extern const ecu_sensor_linear_t ECU_BENCH_CLT_C_X10;   /* -10,0 a 110,0 C */
extern const ecu_sensor_linear_t ECU_BENCH_TPS_PCT;     /* 0 a 100 % */
extern const ecu_sensor_linear_t ECU_BENCH_RPM;         /* 250 a 7000 rpm */

typedef enum {
    ECU_SENSOR_OK = 0,
    /** Abaixo da faixa: curto com o terra ou fio solto. */
    ECU_SENSOR_LOW,
    /** Acima da faixa: curto com a alimentacao. */
    ECU_SENSOR_HIGH,
    /** Ponteiro nulo ou mv_min >= mv_max. */
    ECU_SENSOR_BAD_CONFIG
} ecu_sensor_status_t;

/**
 * Converte mv. Arredonda para o inteiro mais proximo e o meio se afasta do
 * zero. So escreve em @p out quando devolve ECU_SENSOR_OK.
 */
ecu_sensor_status_t ecu_sensor_convert(const ecu_sensor_linear_t *s, uint16_t mv, int16_t *out);

#ifdef __cplusplus
}
#endif

#endif /* ECU_SENSOR_H */
