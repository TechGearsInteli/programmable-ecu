/**
 * @file ecu_engine.h
 * Calculo do motor a partir dos sensores e da calibracao.
 *
 *   combustivel = celula_interpolada x (vazao_ref / vazao_bico)
 *                  x (1 + aquecimento) x (1 + ar) x (1 + partida) x (1 + aceleracao)
 *   PW = 0
 *        se o combustivel ficou em zero (corte: correcao de -100 %, isto e -1000 em % x10)
 *   PW = min(combustivel + tempo_morto, tempo_do_ciclo)
 *        nos outros casos
 *
 * Unidades: celula de combustivel em ms x100; correcao em % x10, com 0 = sem
 * correcao; avanco em graus x10 com sinal (-100 = -10,0 graus, 450 = 45,0);
 * tempos em us.
 *
 * Com todas as correcoes em zero, vazoes iguais e tempo morto zero, o PW e
 * exatamente o valor da celula (criterio da task 1.6.1.6).
 *
 * O tempo do ciclo (teto do PW) vem de quem chama, em ecu_inputs_t.cycle_us.
 * ecu_spark_schedule (ecu_ignition.h) calcula o instante da faisca. Quem
 * programa timer, roda fonica e saida e o firmware do motor (1.5).
 * Pode rodar no laco do motor; nao aloca memoria e nao grava flash.
 */
#ifndef ECU_ENGINE_H
#define ECU_ENGINE_H

#include <stdbool.h>
#include <stdint.h>

#include "ecu/ecu_calib.h"

#ifdef __cplusplus
extern "C" {
#endif

/** Tempo que o enriquecimento de aceleracao fica valendo depois do pico. */
#define ECU_ACCEL_HOLD_MS 300u

/**
 * Ciclo de 4 tempos (720 graus) em us. Rpm 0 devolve 0: parado nao ha janela
 * de injecao, e quem chama escolhe o teto (por exemplo UINT32_MAX).
 */
static inline uint32_t ecu_cycle_us_from_rpm(uint16_t rpm)
{
    return rpm == 0 ? 0u : 120000000u / (uint32_t)rpm;
}

typedef struct {
    uint16_t rpm;
    uint16_t map_kpa_x10;
    uint8_t tps_pct;
    int16_t clt_x10;
    int16_t iat_x10;
    uint16_t vbat_mv;
    bool sync;
    /** Teto do PW, em us. Quem chama informa o tempo do ciclo do motor. */
    uint32_t cycle_us;
} ecu_inputs_t;

/** Memoria entre chamadas (so a aceleracao precisa). */
typedef struct {
    bool has_last;
    uint8_t last_tps;
    uint32_t last_ms;
    int16_t accel_x10;
    uint32_t accel_until_ms;
} ecu_engine_state_t;

typedef struct {
    uint32_t pw_us;
    int16_t advance_x10;
    uint16_t dwell_us;
    bool cranking;
    uint8_t fuel_row, fuel_col;
    int16_t fuel_cell;
    uint16_t fuel_interp_x100;
    uint8_t ign_row, ign_col;
    int16_t ign_cell;
    int16_t corr_warm_x10;
    int16_t corr_iat_x10;
    int16_t corr_crank_x10;
    int16_t corr_accel_x10;
    uint16_t dead_time_us;
    uint16_t inj_scale_x1000;
} ecu_outputs_t;

void ecu_engine_init(ecu_engine_state_t *s);
void ecu_engine_compute(const ecu_calib_t *c, const ecu_inputs_t *in, ecu_engine_state_t *s,
                        uint32_t now_ms, ecu_outputs_t *out);

/**
 * Eixo utilizavel: pelo menos 2 pontos, ponteiro presente e estritamente
 * crescente. Eixo repetido, decrescente ou curto e recusado.
 */
bool ecu_axis_valid(const int16_t *axis, uint8_t n);

/**
 * Interpolacao linear numa curva. O eixo esta em unidades inteiras e a
 * consulta @p q em unidades x @p scale (ex.: eixo em graus C, consulta em
 * graus C x10 -> scale = 10). Fora do eixo, usa o valor da ponta.
 * Eixo invalido ou escala <= 0 devolve 0.
 */
int32_t ecu_interp1d(const int16_t *axis, uint8_t n, int32_t scale, const int16_t *values, int32_t q);

/**
 * Igual a ecu_interp1d, mas devolve false sem escrever em @p out se o eixo
 * for invalido, a escala for <= 0 ou algum ponteiro for NULL.
 */
bool ecu_curve_lookup(const int16_t *axis, uint8_t n, int32_t scale, const int16_t *values, int32_t q,
                      int32_t *out);

/** Interpolacao bilinear numa tabela (colunas = x, linhas = y). Eixo invalido devolve 0. */
int32_t ecu_interp2d(const ecu_map_t *m, uint8_t rows, uint8_t cols, int32_t xq, int32_t x_scale,
                     int32_t yq, int32_t y_scale);

/**
 * Consulta bilinear. false, sem escrever em @p out, se o mapa ou um eixo
 * forem invalidos. A celula esta na unidade da tabela (combustivel: ms x100).
 */
bool ecu_map_lookup(const ecu_map_t *m, uint8_t rows, uint8_t cols, int32_t xq, int32_t x_scale,
                    int32_t yq, int32_t y_scale, int32_t *out);

/**
 * Segmento [i, i+1] que contem o ponto. Fora da faixa, a borda. O no interno
 * cai no segmento de cima. false, sem escrever, se o mapa for invalido.
 */
bool ecu_map_locate(const ecu_map_t *m, uint8_t rows, uint8_t cols, int32_t xq, int32_t x_scale,
                    int32_t yq, int32_t y_scale, uint8_t *col, uint8_t *row);

/** Indice do ponto do eixo mais perto da consulta (a celula "atual" da tela). */
uint8_t ecu_axis_nearest(const int16_t *axis, uint8_t n, int32_t scale, int32_t q);

/**
 * Ordem de ignicao para o numero de cilindros e o angulo entre disparos
 * (720 graus / cilindros, ciclo de 4 tempos). Devolve quantos cilindros
 * escreveu em @p order (0 se o numero nao e suportado).
 */
uint8_t ecu_firing_order(uint8_t cylinders, uint8_t order[8], uint16_t *spacing_deg);

#ifdef __cplusplus
}
#endif

#endif /* ECU_ENGINE_H */
