/*
 * Testes da conversao de sensores (task 1.5.1.3). Rodam no computador:
 * `make -C src/firmware/test`. Valores esperados calculados a mao.
 *
 * Configuracoes de bancada: potenciometro com faixa valida de 150 a 3150 mV
 * (3000 mV de curso util), com as mesmas grandezas e unidades da bancada da
 * HMI: MAP em kPa x10, temperatura em graus C x10 e TPS em %.
 */
#include <stddef.h>

#include "check.h"
#include "ecu_sensor.h"

static const ecu_sensor_linear_t MAP_KPA_X10 = {150, 3150, 200, 1000};
static const ecu_sensor_linear_t CLT_C_X10 = {150, 3150, -100, 1100};
static const ecu_sensor_linear_t TPS_PCT = {150, 3150, 0, 100};

#define CHECK_EQ_I(got, want, msg)                                             \
    do {                                                                       \
        const long gi_ = (long)(got);                                          \
        const long wi_ = (long)(want);                                         \
        g_checks++;                                                            \
        if (gi_ != wi_) {                                                      \
            g_failures++;                                                      \
            printf("FALHOU %s:%d: %s: deu %ld, esperado %ld\n", __FILE__,      \
                   __LINE__, (msg), gi_, wi_);                                 \
        }                                                                      \
    } while (0)

static void expect_value(const ecu_sensor_linear_t *s, uint16_t mv, int16_t want,
                         const char *what)
{
    int16_t got = 12345;
    CHECK(ecu_sensor_convert(s, mv, &got) == ECU_SENSOR_OK, what);
    CHECK_EQ_I(got, want, what);
}

/* Invalido: o status diz o motivo e a saida fica como estava. */
static void expect_invalid(const ecu_sensor_linear_t *s, uint16_t mv,
                           ecu_sensor_status_t want, const char *what)
{
    int16_t got = 12345;
    CHECK(ecu_sensor_convert(s, mv, &got) == want, what);
    CHECK_EQ_I(got, 12345, what);
}

/* Criterio: cada pot vira um valor com unidade. */
static void test_each_pot_has_a_value(void)
{
    expect_value(&MAP_KPA_X10, 150, 200, "MAP no minimo: 20,0 kPa");
    expect_value(&MAP_KPA_X10, 1650, 600, "MAP no meio: 60,0 kPa");
    expect_value(&MAP_KPA_X10, 3150, 1000, "MAP no maximo: 100,0 kPa");

    expect_value(&CLT_C_X10, 150, -100, "CLT no minimo: -10,0 C");
    expect_value(&CLT_C_X10, 400, 0, "CLT em 400 mV: 0,0 C");
    expect_value(&CLT_C_X10, 1650, 500, "CLT no meio: 50,0 C");
    expect_value(&CLT_C_X10, 3150, 1100, "CLT no maximo: 110,0 C");

    expect_value(&TPS_PCT, 150, 0, "TPS fechado");
    expect_value(&TPS_PCT, 1650, 50, "TPS no meio");
    expect_value(&TPS_PCT, 3150, 100, "TPS aberto");
}

static void test_rounding(void)
{
    /* 1 mV acima do minimo: 800/3000 = 0,27 -> 200; 2 mV: 0,53 -> 201 */
    expect_value(&MAP_KPA_X10, 151, 200, "200,27 arredonda para baixo");
    expect_value(&MAP_KPA_X10, 152, 201, "200,53 arredonda para cima");
    /* Negativos: 1200/3000 = 0,4 -> -99,6 -> -100; 0,8 -> -99,2 -> -99 */
    expect_value(&CLT_C_X10, 151, -100, "-99,6 vai para -100");
    expect_value(&CLT_C_X10, 152, -99, "-99,2 vai para -99");

    /* Meio exato se afasta do zero, nos dois sinais. */
    const ecu_sensor_linear_t neg = {0, 2, -1, 0};
    const ecu_sensor_linear_t pos = {0, 2, 0, 1};
    expect_value(&neg, 1, -1, "-0,5 vira -1");
    expect_value(&pos, 1, 1, "0,5 vira 1");
}

/* Criterio: valor fora da faixa e marcado como invalido. */
static void test_out_of_range_is_invalid(void)
{
    expect_invalid(&MAP_KPA_X10, 149, ECU_SENSOR_LOW, "1 mV abaixo");
    expect_invalid(&MAP_KPA_X10, 0, ECU_SENSOR_LOW, "curto com o terra");
    expect_invalid(&MAP_KPA_X10, 3151, ECU_SENSOR_HIGH, "1 mV acima");
    expect_invalid(&MAP_KPA_X10, 3300, ECU_SENSOR_HIGH, "curto com 3,3 V");
    expect_invalid(&MAP_KPA_X10, 65535, ECU_SENSOR_HIGH, "leitura maxima");
    expect_invalid(&CLT_C_X10, 100, ECU_SENSOR_LOW, "CLT abaixo");
    expect_invalid(&TPS_PCT, 3200, ECU_SENSOR_HIGH, "TPS acima");
}

static void test_inverted_sensor(void)
{
    const ecu_sensor_linear_t inv = {150, 3150, 1000, 200};
    expect_value(&inv, 150, 1000, "invertido no minimo");
    expect_value(&inv, 1650, 600, "invertido no meio");
    expect_value(&inv, 3150, 200, "invertido no maximo");
}

static void test_extremes(void)
{
    const ecu_sensor_linear_t full = {0, 65535, INT16_MIN, INT16_MAX};
    expect_value(&full, 0, INT16_MIN, "extremo inferior");
    expect_value(&full, 65535, INT16_MAX, "extremo superior");
    /* de -32768 a 32767 em 65535 passos: cada mV vale exatamente 1 */
    expect_value(&full, 32768, 0, "meio da faixa total");
}

static void test_bad_config(void)
{
    const ecu_sensor_linear_t equal = {1000, 1000, 0, 100};
    const ecu_sensor_linear_t reversed = {3000, 100, 0, 100};
    int16_t out = 12345;

    expect_invalid(&equal, 1000, ECU_SENSOR_BAD_CONFIG, "faixa de largura zero");
    expect_invalid(&reversed, 1000, ECU_SENSOR_BAD_CONFIG, "faixa ao contrario");
    CHECK(ecu_sensor_convert(NULL, 1000, &out) == ECU_SENSOR_BAD_CONFIG && out == 12345,
          "config NULL");
    CHECK(ecu_sensor_convert(&TPS_PCT, 1000, NULL) == ECU_SENSOR_BAD_CONFIG,
          "saida NULL");
}

int main(void)
{
    test_each_pot_has_a_value();
    test_rounding();
    test_out_of_range_is_invalid();
    test_inverted_sensor();
    test_extremes();
    test_bad_config();
    return check_finish();
}
