/* Agenda da faisca. Avanco int16 com sinal, graus x10, de -10,0 a 45,0. */
#include <string.h>

#include "ecu/ecu_engine.h"
#include "ecu/ecu_ignition.h"
#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

static ecu_spark_in_t spark_in(uint16_t rpm, int16_t adv, uint16_t ref, uint32_t dwell)
{
    ecu_spark_in_t in;
    memset(&in, 0, sizeof(in));
    in.rpm = rpm;
    in.advance_x10 = adv;
    in.max_advance_x10 = ECU_IGN_ADVANCE_MAX_X10;
    in.ref_btdc_x10 = ref;
    in.dwell_us = dwell;
    return in;
}

static void test_angulo_em_us(void)
{
    uint32_t us = 0;
    TEST_ASSERT_TRUE(ecu_angle_to_us(3600, 1000, &us));
    TEST_ASSERT_EQUAL_UINT32(60000, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(1800, 1000, &us));
    TEST_ASSERT_EQUAL_UINT32(30000, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(3600, 6000, &us));
    TEST_ASSERT_EQUAL_UINT32(10000, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(0, 3000, &us));
    TEST_ASSERT_EQUAL_UINT32(0, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(100, 1000, &us));
    TEST_ASSERT_EQUAL_UINT32(1667, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(2, 1000, &us));
    TEST_ASSERT_EQUAL_UINT32(33, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(3, 32, &us));
    TEST_ASSERT_EQUAL_UINT32(1563, us);
}

static void test_angulo_recusado(void)
{
    uint32_t us = 0;
    TEST_ASSERT_TRUE(ecu_angle_to_us(65535, 1, &us));
    TEST_ASSERT_EQUAL_UINT32(1092250000u, us);
    TEST_ASSERT_TRUE(ecu_angle_to_us(UINT32_MAX, 1, &us));
    TEST_ASSERT_EQUAL_UINT32(UINT32_MAX, us);
    us = 777;
    TEST_ASSERT_FALSE(ecu_angle_to_us(100, 0, &us));
    TEST_ASSERT_EQUAL_UINT32(777, us);
    TEST_ASSERT_FALSE(ecu_angle_to_us(100, 1000, NULL));
}

static void test_celula_de_ignicao(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    const int16_t rpm[4] = {1000, 2000, 3000, 4000};
    const int16_t load[3] = {30, 60, 90};
    memcpy(m.x, rpm, sizeof(rpm));
    memcpy(m.y, load, sizeof(load));
    const int16_t adv[4][3] = {
        {150, 120, 100},
        {220, 180, 150},
        {280, 240, 200},
        {320, 280, 240},
    };
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 3; j++) {
            m.v[j][i] = adv[i][j];
        }
    }
    int32_t got = 0;
    TEST_ASSERT_TRUE(ecu_map_lookup(&m, 3, 4, 3000, 1, 60, 1, &got));
    TEST_ASSERT_EQUAL_INT(240, got);
    TEST_ASSERT_TRUE(ecu_map_lookup(&m, 3, 4, 1000, 1, 30, 1, &got));
    TEST_ASSERT_EQUAL_INT(150, got);
    TEST_ASSERT_TRUE(ecu_map_lookup(&m, 3, 4, 2500, 1, 75, 1, &got));
    TEST_ASSERT_EQUAL_INT(193, got);
}

static void test_do_mapa_ate_a_faisca(void)
{
    const ecu_spark_in_t in = spark_in(3000, 240, 600, 1500);
    ecu_spark_out_t out;
    memset(&out, 0, sizeof(out));
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(2000, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(500, out.dwell_start_us);
    TEST_ASSERT_EQUAL_INT(240, out.advance_x10);
}

static void test_outros_regimes(void)
{
    ecu_spark_out_t out;
    ecu_spark_in_t in = spark_in(1000, 100, 900, 3000);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(13333, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(10333, out.dwell_start_us);

    in = spark_in(6000, 300, 600, 500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(833, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(333, out.dwell_start_us);
}

static void test_teto_de_45_graus(void)
{
    ecu_spark_out_t out;
    ecu_spark_in_t in = spark_in(3000, 2500, 600, 500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_INT(450, out.advance_x10);
    TEST_ASSERT_EQUAL_UINT32(833, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(333, out.dwell_start_us);

    in = spark_in(3000, 240, 600, 500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_INT(240, out.advance_x10);
}

static void test_avanco_negativo_ate_menos_10(void)
{
    ecu_spark_out_t out;
    /* -10,0 graus: 70 graus entre a referencia de 60 e a faisca, a 3000 rpm. */
    ecu_spark_in_t in = spark_in(3000, -100, 600, 500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_INT(-100, out.advance_x10);
    TEST_ASSERT_EQUAL_UINT32(3889, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(3389, out.dwell_start_us);

    /* Abaixo de -10 graus encosta no limite da tabela. */
    in = spark_in(3000, -200, 600, 500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_INT(ECU_IGN_ADVANCE_MIN_X10, out.advance_x10);
    TEST_ASSERT_EQUAL_UINT32(3889, out.spark_us);
}

static void test_dwell_curto(void)
{
    ecu_spark_out_t out;
    out.dwell_start_us = 111;
    out.spark_us = 222;
    out.advance_x10 = 333;
    ecu_spark_in_t in = spark_in(6000, 300, 600, 2500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_SHORT_DWELL, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(833, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(0, out.dwell_start_us);

    in = spark_in(3000, 240, 600, 2000);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(2000, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(0, out.dwell_start_us);
}

static void test_avanco_passa_da_referencia(void)
{
    ecu_spark_out_t out;
    out.dwell_start_us = 111;
    out.spark_us = 222;
    out.advance_x10 = 333;
    ecu_spark_in_t in = spark_in(3000, 440, 400, 1500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_TOO_EARLY, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(111, out.dwell_start_us);
    TEST_ASSERT_EQUAL_UINT32(222, out.spark_us);
    TEST_ASSERT_EQUAL_INT(333, out.advance_x10);

    in = spark_in(3000, 400, 400, 0);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_OK, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(0, out.spark_us);
    TEST_ASSERT_EQUAL_UINT32(0, out.dwell_start_us);
}

static void test_entrada_invalida(void)
{
    ecu_spark_out_t out;
    out.dwell_start_us = 111;
    out.spark_us = 222;
    out.advance_x10 = 333;
    ecu_spark_in_t in = spark_in(3000, 240, 600, 1500);
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_BAD_INPUT, ecu_spark_schedule(NULL, &out));
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_BAD_INPUT, ecu_spark_schedule(&in, NULL));
    in.rpm = 0;
    TEST_ASSERT_EQUAL_INT(ECU_SPARK_BAD_INPUT, ecu_spark_schedule(&in, &out));
    TEST_ASSERT_EQUAL_UINT32(111, out.dwell_start_us);
    TEST_ASSERT_EQUAL_UINT32(222, out.spark_us);
    TEST_ASSERT_EQUAL_INT(333, out.advance_x10);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_angulo_em_us);
    RUN_TEST(test_angulo_recusado);
    RUN_TEST(test_celula_de_ignicao);
    RUN_TEST(test_do_mapa_ate_a_faisca);
    RUN_TEST(test_outros_regimes);
    RUN_TEST(test_teto_de_45_graus);
    RUN_TEST(test_avanco_negativo_ate_menos_10);
    RUN_TEST(test_dwell_curto);
    RUN_TEST(test_avanco_passa_da_referencia);
    RUN_TEST(test_entrada_invalida);
    return UNITY_END();
}
