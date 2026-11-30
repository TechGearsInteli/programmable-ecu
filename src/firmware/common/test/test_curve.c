/* Curva 1D do nucleo common.
 * Tempo morto em us. Correcao em % x10, com 0 = sem correcao.
 * Eixo x invalido e recusado e a saida nao e escrita. */
#include "ecu/ecu_engine.h"
#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

static const int16_t VX[5] = {8000, 10000, 12000, 14000, 16000};
static const int16_t VY[5] = {1600, 1200, 900, 700, 600};

static void expect_us(int32_t x, int32_t want)
{
    int32_t got = -1;
    TEST_ASSERT_TRUE(ecu_curve_lookup(VX, 5, 1, VY, x, &got));
    TEST_ASSERT_EQUAL_INT(want, got);
}

static void test_nos_exatos(void)
{
    for (int i = 0; i < 5; i++) {
        expect_us(VX[i], VY[i]);
    }
}

static void test_entre_os_nos(void)
{
    expect_us(11000, 1050);
    expect_us(13000, 800);
    expect_us(12500, 850);
    expect_us(8500, 1500);
}

static void test_arredondamento(void)
{
    expect_us(8001, 1600);
    expect_us(9999, 1200);
    expect_us(8003, 1599);

    const int16_t hx[2] = {0, 2};
    const int16_t up[2] = {0, 1};
    const int16_t down[2] = {1, 0};
    int32_t got = -1;
    TEST_ASSERT_TRUE(ecu_curve_lookup(hx, 2, 1, up, 1, &got));
    TEST_ASSERT_EQUAL_INT(1, got);
    TEST_ASSERT_TRUE(ecu_curve_lookup(hx, 2, 1, down, 1, &got));
    TEST_ASSERT_EQUAL_INT(1, got);
}

static void test_fora_da_faixa(void)
{
    expect_us(0, 1600);
    expect_us(7999, 1600);
    expect_us(16001, 600);
    expect_us(65535, 600);
}

static void test_limite_do_int16(void)
{
    const int16_t ax[2] = {0, 32767};
    const int16_t ramp[2] = {0, 32767};
    const int16_t flat[2] = {32767, 32767};
    int32_t got = -1;
    TEST_ASSERT_TRUE(ecu_curve_lookup(ax, 2, 1, ramp, 16384, &got));
    TEST_ASSERT_EQUAL_INT(16384, got);
    TEST_ASSERT_TRUE(ecu_curve_lookup(ax, 2, 1, ramp, 32767, &got));
    TEST_ASSERT_EQUAL_INT(32767, got);
    TEST_ASSERT_TRUE(ecu_curve_lookup(ax, 2, 1, flat, 12345, &got));
    TEST_ASSERT_EQUAL_INT(32767, got);
}

static void test_correcao_zero_nao_altera(void)
{
    /* % x10: 0 = sem correcao, 200 = +20 %, -100 = -10 %. */
    const int16_t clt[3] = {-10, 20, 90};
    const int16_t corr[3] = {0, 200, -100};
    int32_t got = -1;
    TEST_ASSERT_TRUE(ecu_curve_lookup(clt, 3, 1, corr, 20, &got));
    TEST_ASSERT_EQUAL_INT(200, got);
    TEST_ASSERT_TRUE(ecu_curve_lookup(clt, 3, 1, corr, -10, &got));
    TEST_ASSERT_EQUAL_INT(0, got);
    TEST_ASSERT_TRUE(ecu_curve_lookup(clt, 3, 1, corr, 90, &got));
    TEST_ASSERT_EQUAL_INT(-100, got);
}

static void test_eixo_invalido_nao_escreve(void)
{
    const int16_t ok[2] = {0, 10};
    const int16_t one[1] = {0};
    const int16_t flat[3] = {0, 5, 5};
    const int16_t down[3] = {0, 9, 5};
    int32_t out = 777;

    TEST_ASSERT_TRUE(ecu_axis_valid(ok, 2));
    TEST_ASSERT_FALSE(ecu_axis_valid(NULL, 2));
    TEST_ASSERT_FALSE(ecu_axis_valid(one, 1));
    TEST_ASSERT_FALSE(ecu_axis_valid(flat, 3));
    TEST_ASSERT_FALSE(ecu_axis_valid(down, 3));
    TEST_ASSERT_FALSE(ecu_axis_valid(ok, 0));

    TEST_ASSERT_FALSE(ecu_curve_lookup(NULL, 2, 1, ok, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_curve_lookup(one, 1, 1, one, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_curve_lookup(flat, 3, 1, flat, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_curve_lookup(ok, 2, 1, NULL, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_curve_lookup(ok, 2, 1, ok, 1, NULL));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_nos_exatos);
    RUN_TEST(test_entre_os_nos);
    RUN_TEST(test_arredondamento);
    RUN_TEST(test_fora_da_faixa);
    RUN_TEST(test_limite_do_int16);
    RUN_TEST(test_correcao_zero_nao_altera);
    RUN_TEST(test_eixo_invalido_nao_escreve);
    return UNITY_END();
}
