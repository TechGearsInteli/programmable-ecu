/**
 * @file ecu_ignition.h
 * Agenda da faisca a partir do avanco lido no mapa.
 *
 * O avanco e int16 com sinal, na mesma unidade da tabela de ignicao
 * (ecu_calib): graus x10, de -10,0 a 45,0. Quem chama informa quantos
 * decimos de grau a referencia do virabrequim vem antes do PMS.
 *
 *   avanco usado = limitado a [ECU_IGN_ADVANCE_MIN_X10, teto]
 *   atraso (us)  = (referencia - avanco) convertido em tempo
 *   inicio do dwell = atraso da faisca - dwell
 *
 * Nao programa o timer da bobina e nao corrige por sonda.
 */
#ifndef ECU_IGNITION_H
#define ECU_IGNITION_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** Limites da tabela de ignicao: -10,0 e 45,0 graus. */
#define ECU_IGN_ADVANCE_MIN_X10 (-100)
#define ECU_IGN_ADVANCE_MAX_X10 450

/**
 * Tempo para o virabrequim girar angle_x10 (decimos de grau) em rpm constante,
 * em us. Meio arredonda para cima. false, sem escrever, se rpm for 0 ou out for NULL.
 */
bool ecu_angle_to_us(uint32_t angle_x10, uint16_t rpm, uint32_t *out_us);

typedef struct {
    uint16_t rpm;
    /** Avanco do mapa, graus x10 com sinal. Negativo e faisca depois do PMS. */
    int16_t advance_x10;
    /** Teto de seguranca, graus x10. A tabela aceita no maximo 45,0 (450). */
    int16_t max_advance_x10;
    /** Decimos de grau que a referencia vem antes do PMS. */
    uint16_t ref_btdc_x10;
    uint32_t dwell_us;
} ecu_spark_in_t;

typedef struct {
    uint32_t dwell_start_us;
    uint32_t spark_us;
    int16_t advance_x10;
} ecu_spark_out_t;

typedef enum {
    ECU_SPARK_OK = 0,
    /**
     * Ha menos tempo que o dwell entre a referencia e a faisca. spark_us fica
     * certo e dwell_start_us fica 0: a bobina comeca na referencia, com carga
     * menor. Quem chama decide se aceita.
     */
    ECU_SPARK_SHORT_DWELL,
    /** O avanco passa da referencia. Nada e escrito em out. */
    ECU_SPARK_TOO_EARLY,
    /** Ponteiro nulo ou rpm 0. Nada e escrito em out. */
    ECU_SPARK_BAD_INPUT
} ecu_spark_status_t;

ecu_spark_status_t ecu_spark_schedule(const ecu_spark_in_t *in, ecu_spark_out_t *out);

#ifdef __cplusplus
}
#endif

#endif /* ECU_IGNITION_H */
