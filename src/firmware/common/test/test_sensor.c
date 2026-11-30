/* Conversao dos pots de 3,3 V da mesa. A faixa de mV mora em ECU_BENCH_POT_MV_*. */
#include <stdint.h>

#include "ecu/ecu_sensor.h"
#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

static void expect_value(const ecu_sensor_linear_t *s, uint16_t mv, int16_t want)
{
    int16_t got = 12345;
    TEST_ASSERT_EQUAL_INT(ECU_SENSOR_OK, ecu_sensor_convert(s, mv, &got));
    TEST_ASSERT_EQUAL_INT(want, got);
}

static void expect_invalid(const ecu_sensor_linear_t *s, uint16_t mv, ecu_sensor_status_t want)
{
    int16_t got = 12345;
    TEST_ASSERT_EQUAL_INT(want, ecu_sensor_convert(s, mv, &got));
    TEST_ASSERT_EQUAL_INT(12345, got);
}

static void test_faixa_da_mesa_num_lugar_so(void)
{
    const ecu_sensor_linear_t *todos[] = {&ECU_BENCH_MAP_KPA_X10, &ECU_BENCH_CLT_C_X10, &ECU_BENCH_TPS_PCT,
                                          &ECU_BENCH_RPM};
    for (unsigned i = 0; i < 4; i++) {
        TEST_ASSERT_EQUAL_UINT16(ECU_BENCH_POT_MV_MIN, todos[i]->mv_min);
        TEST_ASSERT_EQUAL_UINT16(ECU_BENCH_POT_MV_MAX, todos[i]->mv_max);
    }
}

static void test_cada_pot_da_mesa(void)
{
    expect_value(&ECU_BENCH_MAP_KPA_X10, ECU_BENCH_POT_MV_MIN, 200);
    expect_value(&ECU_BENCH_MAP_KPA_X10, 1650, 600);
    expect_value(&ECU_BENCH_MAP_KPA_X10, ECU_BENCH_POT_MV_MAX, 1000);

    expect_value(&ECU_BENCH_CLT_C_X10, ECU_BENCH_POT_MV_MIN, -100);
    expect_value(&ECU_BENCH_CLT_C_X10, 400, 0);
    expect_value(&ECU_BENCH_CLT_C_X10, 1650, 500);
    expect_value(&ECU_BENCH_CLT_C_X10, ECU_BENCH_POT_MV_MAX, 1100);

    expect_value(&ECU_BENCH_TPS_PCT, ECU_BENCH_POT_MV_MIN, 0);
    expect_value(&ECU_BENCH_TPS_PCT, 1650, 50);
    expect_value(&ECU_BENCH_TPS_PCT, ECU_BENCH_POT_MV_MAX, 100);

    expect_value(&ECU_BENCH_RPM, ECU_BENCH_POT_MV_MIN, 250);
    expect_value(&ECU_BENCH_RPM, ECU_BENCH_POT_MV_MAX, 7000);
}

static void test_arredondamento(void)
{
    expect_value(&ECU_BENCH_MAP_KPA_X10, (uint16_t)(ECU_BENCH_POT_MV_MIN + 1), 200);
    expect_value(&ECU_BENCH_MAP_KPA_X10, (uint16_t)(ECU_BENCH_POT_MV_MIN + 2), 201);
    expect_value(&ECU_BENCH_CLT_C_X10, (uint16_t)(ECU_BENCH_POT_MV_MIN + 1), -100);
    expect_value(&ECU_BENCH_CLT_C_X10, (uint16_t)(ECU_BENCH_POT_MV_MIN + 2), -99);

    const ecu_sensor_linear_t neg = {0, 2, -1, 0};
    const ecu_sensor_linear_t pos = {0, 2, 0, 1};
    expect_value(&neg, 1, -1);
    expect_value(&pos, 1, 1);
}

static void test_fora_da_faixa_nao_escreve(void)
{
    expect_invalid(&ECU_BENCH_MAP_KPA_X10, (uint16_t)(ECU_BENCH_POT_MV_MIN - 1), ECU_SENSOR_LOW);
    expect_invalid(&ECU_BENCH_MAP_KPA_X10, 0, ECU_SENSOR_LOW);
    expect_invalid(&ECU_BENCH_MAP_KPA_X10, (uint16_t)(ECU_BENCH_POT_MV_MAX + 1), ECU_SENSOR_HIGH);
    expect_invalid(&ECU_BENCH_MAP_KPA_X10, 3300, ECU_SENSOR_HIGH);
    expect_invalid(&ECU_BENCH_MAP_KPA_X10, 65535, ECU_SENSOR_HIGH);
    expect_invalid(&ECU_BENCH_CLT_C_X10, 100, ECU_SENSOR_LOW);
    expect_invalid(&ECU_BENCH_TPS_PCT, 3200, ECU_SENSOR_HIGH);
}

static void test_sensor_invertido(void)
{
    const ecu_sensor_linear_t inv = {ECU_BENCH_POT_MV_MIN, ECU_BENCH_POT_MV_MAX, 1000, 200};
    expect_value(&inv, ECU_BENCH_POT_MV_MIN, 1000);
    expect_value(&inv, 1650, 600);
    expect_value(&inv, ECU_BENCH_POT_MV_MAX, 200);
}

static void test_extremos_de_int16(void)
{
    const ecu_sensor_linear_t full = {0, 65535, INT16_MIN, INT16_MAX};
    expect_value(&full, 0, INT16_MIN);
    expect_value(&full, 65535, INT16_MAX);
    expect_value(&full, 32768, 0);
}

static void test_configuracao_invalida(void)
{
    const ecu_sensor_linear_t igual = {1000, 1000, 0, 100};
    const ecu_sensor_linear_t ao_contrario = {3000, 100, 0, 100};
    int16_t out = 12345;
    expect_invalid(&igual, 1000, ECU_SENSOR_BAD_CONFIG);
    expect_invalid(&ao_contrario, 1000, ECU_SENSOR_BAD_CONFIG);
    TEST_ASSERT_EQUAL_INT(ECU_SENSOR_BAD_CONFIG, ecu_sensor_convert(NULL, 1000, &out));
    TEST_ASSERT_EQUAL_INT(12345, out);
    TEST_ASSERT_EQUAL_INT(ECU_SENSOR_BAD_CONFIG, ecu_sensor_convert(&ECU_BENCH_TPS_PCT, 1000, NULL));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_faixa_da_mesa_num_lugar_so);
    RUN_TEST(test_cada_pot_da_mesa);
    RUN_TEST(test_arredondamento);
    RUN_TEST(test_fora_da_faixa_nao_escreve);
    RUN_TEST(test_sensor_invertido);
    RUN_TEST(test_extremos_de_int16);
    RUN_TEST(test_configuracao_invalida);
    return UNITY_END();
}
