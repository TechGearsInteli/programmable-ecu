/* PW no ecu_engine_compute.
 * Celula em ms x100. Correcao em % x10, com 0 = sem correcao e -1000 = corte.
 * O teto e o tempo de ciclo que o teste informa, nao 65535. */
#include <string.h>

#include "ecu/ecu_engine.h"
#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

static void zero_curve(ecu_calib_t *c, unsigned t)
{
    for (unsigned i = 0; i < ECU_CURVE_POINTS; i++) {
        c->table[t].v[0][i] = 0;
    }
}

static void fill_curve(ecu_calib_t *c, unsigned t, int16_t value)
{
    for (unsigned i = 0; i < ECU_CURVE_POINTS; i++) {
        c->table[t].v[0][i] = value;
    }
}

static void flat_fuel(ecu_calib_t *c, int16_t cell_ms_x100)
{
    for (unsigned r = 0; r < ECU_MAP_ROWS; r++) {
        for (unsigned col = 0; col < ECU_MAP_COLS; col++) {
            c->table[ECU_TBL_FUEL].v[r][col] = cell_ms_x100;
        }
    }
}

static ecu_calib_t base_calib(int16_t cell_ms_x100, int16_t dead_us)
{
    ecu_calib_t c;
    ecu_calib_defaults(&c);
    for (unsigned t = ECU_TBL_WARMUP; t < ECU_TBL_COUNT; t++) {
        zero_curve(&c, t);
    }
    flat_fuel(&c, cell_ms_x100);
    fill_curve(&c, ECU_TBL_DEADTIME, dead_us);
    return c;
}

static ecu_inputs_t point(void)
{
    ecu_inputs_t in;
    memset(&in, 0, sizeof(in));
    in.rpm = 3000;
    in.map_kpa_x10 = 600;
    in.clt_x10 = 900;
    in.iat_x10 = 200;
    in.vbat_mv = 14000;
    in.sync = true;
    in.cycle_us = 1000000;
    return in;
}

static uint32_t pw_of(const ecu_calib_t *c, const ecu_inputs_t *in)
{
    ecu_engine_state_t s;
    ecu_outputs_t out;
    ecu_engine_init(&s);
    ecu_engine_compute(c, in, &s, 1000, &out);
    return out.pw_us;
}

static void test_mesa_455_ms_x100(void)
{
    /* 455 = 4,55 ms. Sem correcao, tempo morto 700 us -> 5250 us. */
    ecu_calib_t c = base_calib(455, 700);
    const ecu_inputs_t in = point();
    ecu_engine_state_t s;
    ecu_outputs_t out;
    ecu_engine_init(&s);
    ecu_engine_compute(&c, &in, &s, 1000, &out);
    TEST_ASSERT_EQUAL_INT(455, out.fuel_interp_x100);
    TEST_ASSERT_EQUAL_INT(0, out.corr_warm_x10);
    TEST_ASSERT_EQUAL_UINT32(5250, out.pw_us);
}

static void test_zero_e_sem_correcao(void)
{
    ecu_calib_t c = base_calib(455, 700);
    const ecu_inputs_t in = point();
    TEST_ASSERT_EQUAL_UINT32(5250, pw_of(&c, &in));
    fill_curve(&c, ECU_TBL_WARMUP, 0);
    fill_curve(&c, ECU_TBL_IAT, 0);
    TEST_ASSERT_EQUAL_UINT32(5250, pw_of(&c, &in));
}

static void test_correcoes_em_porcentagem_x10(void)
{
    ecu_calib_t c = base_calib(455, 700);
    const ecu_inputs_t in = point();
    fill_curve(&c, ECU_TBL_WARMUP, 200); /* +20 % */
    TEST_ASSERT_EQUAL_UINT32(6160, pw_of(&c, &in));

    fill_curve(&c, ECU_TBL_IAT, -30); /* -3 % depois do +20 % */
    /* 4550 * 1,20 = 5460; 5460 * 0,970 = 5296; + 700 */
    TEST_ASSERT_EQUAL_UINT32(5996, pw_of(&c, &in));
}

static void test_arredondamento_da_correcao(void)
{
    /* 101 = 1,01 ms -> 1010 us. -95,0 % (corr -950) cai em 50,5 us -> 51, + 700. */
    ecu_calib_t c = base_calib(101, 700);
    fill_curve(&c, ECU_TBL_WARMUP, -950);
    const ecu_inputs_t in = point();
    TEST_ASSERT_EQUAL_UINT32(751, pw_of(&c, &in));
}

static void test_tempo_morto_acompanha_a_bateria(void)
{
    ecu_calib_t c = base_calib(455, 0);
    const int16_t axis[8] = {80, 100, 120, 140, 160, 180, 200, 220};
    const int16_t dead[8] = {1600, 1200, 900, 700, 600, 600, 600, 600};
    memcpy(c.table[ECU_TBL_DEADTIME].x, axis, sizeof(axis));
    memcpy(c.table[ECU_TBL_DEADTIME].v[0], dead, sizeof(dead));

    ecu_inputs_t in = point();
    in.vbat_mv = 12000;
    TEST_ASSERT_EQUAL_UINT32(5450, pw_of(&c, &in));
    in.vbat_mv = 13000;
    TEST_ASSERT_EQUAL_UINT32(5350, pw_of(&c, &in));
    in.vbat_mv = 8000;
    TEST_ASSERT_EQUAL_UINT32(6150, pw_of(&c, &in));
    in.vbat_mv = 5000;
    TEST_ASSERT_EQUAL_UINT32(6150, pw_of(&c, &in));
    in.vbat_mv = 20000;
    TEST_ASSERT_EQUAL_UINT32(5150, pw_of(&c, &in));
}

static void test_tempo_morto_zero(void)
{
    ecu_calib_t c = base_calib(455, 0);
    const ecu_inputs_t in = point();
    TEST_ASSERT_EQUAL_UINT32(4550, pw_of(&c, &in));
}

static void test_corte_nao_soma_tempo_morto(void)
{
    ecu_calib_t c = base_calib(455, 700);
    const ecu_inputs_t in = point();
    fill_curve(&c, ECU_TBL_WARMUP, -1000); /* -100 %: corte */
    TEST_ASSERT_EQUAL_UINT32(0, pw_of(&c, &in));

    fill_curve(&c, ECU_TBL_WARMUP, 200);
    fill_curve(&c, ECU_TBL_IAT, -1000);
    TEST_ASSERT_EQUAL_UINT32(0, pw_of(&c, &in));

    ecu_calib_t sem_celula = base_calib(0, 700);
    TEST_ASSERT_EQUAL_UINT32(0, pw_of(&sem_celula, &in));
}

static void test_teto_e_o_tempo_do_ciclo(void)
{
    ecu_calib_t c = base_calib(455, 700);
    ecu_inputs_t in = point();
    in.cycle_us = 5000;
    TEST_ASSERT_EQUAL_UINT32(5000, pw_of(&c, &in));
    in.cycle_us = 5250;
    TEST_ASSERT_EQUAL_UINT32(5250, pw_of(&c, &in));
    in.cycle_us = 0;
    TEST_ASSERT_EQUAL_UINT32(0, pw_of(&c, &in));
}

static void test_pw_pode_passar_de_65535(void)
{
    /* 20,00 ms, +200 % e +30 % = 78000 us. O teto antigo era 65535. */
    ecu_calib_t c = base_calib(2000, 0);
    fill_curve(&c, ECU_TBL_WARMUP, 2000);
    fill_curve(&c, ECU_TBL_IAT, 300);
    ecu_inputs_t in = point();
    in.cycle_us = 200000;
    TEST_ASSERT_EQUAL_UINT32(78000, pw_of(&c, &in));
    in.cycle_us = 70000;
    TEST_ASSERT_EQUAL_UINT32(70000, pw_of(&c, &in));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_mesa_455_ms_x100);
    RUN_TEST(test_zero_e_sem_correcao);
    RUN_TEST(test_correcoes_em_porcentagem_x10);
    RUN_TEST(test_arredondamento_da_correcao);
    RUN_TEST(test_tempo_morto_acompanha_a_bateria);
    RUN_TEST(test_tempo_morto_zero);
    RUN_TEST(test_corte_nao_soma_tempo_morto);
    RUN_TEST(test_teto_e_o_tempo_do_ciclo);
    RUN_TEST(test_pw_pode_passar_de_65535);
    return UNITY_END();
}
