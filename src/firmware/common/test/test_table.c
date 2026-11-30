/* Consulta de tabela no nucleo common.
 * Celula em ms x100 (100 = 1,00 ms). Eixo invalido e recusado.
 * Colunas = RPM, linhas = carga, como ecu_map_t. */
#include <string.h>

#include "ecu/ecu_engine.h"
#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

/* Grade 3x3, ms x100:
 *            30 kPa   60 kPa   100 kPa
 *  1000 rpm    100      200       300
 *  2000 rpm    150      250       350
 *  4000 rpm    300      400       500
 */
static void grade(ecu_map_t *m)
{
    memset(m, 0, sizeof(*m));
    const int16_t rpm[3] = {1000, 2000, 4000};
    const int16_t load[3] = {30, 60, 100};
    const int16_t cell[9] = {100, 200, 300, 150, 250, 350, 300, 400, 500};
    memcpy(m->x, rpm, sizeof(rpm));
    memcpy(m->y, load, sizeof(load));
    for (int rpm_i = 0; rpm_i < 3; rpm_i++) {
        for (int load_i = 0; load_i < 3; load_i++) {
            m->v[load_i][rpm_i] = cell[rpm_i * 3 + load_i];
        }
    }
}

static void expect_ms(const ecu_map_t *m, uint8_t rows, uint8_t cols, int32_t rpm, int32_t load, int32_t want)
{
    int32_t got = -1;
    TEST_ASSERT_TRUE(ecu_map_lookup(m, rows, cols, rpm, 1, load, 1, &got));
    TEST_ASSERT_EQUAL_INT(want, got);
}

static void test_cantos(void)
{
    ecu_map_t m;
    grade(&m);
    expect_ms(&m, 3, 3, 1000, 30, 100);
    expect_ms(&m, 3, 3, 1000, 100, 300);
    expect_ms(&m, 3, 3, 4000, 30, 300);
    expect_ms(&m, 3, 3, 4000, 100, 500);
}

static void test_cada_no(void)
{
    ecu_map_t m;
    grade(&m);
    const int16_t rpm[3] = {1000, 2000, 4000};
    const int16_t load[3] = {30, 60, 100};
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            expect_ms(&m, 3, 3, rpm[i], load[j], m.v[j][i]);
        }
    }
}

static void test_centro_de_quatro_celulas(void)
{
    ecu_map_t m;
    grade(&m);
    expect_ms(&m, 3, 3, 3000, 80, 375);
    expect_ms(&m, 3, 3, 1500, 45, 175);
}

static void test_fora_do_centro_e_arredondamento(void)
{
    ecu_map_t m;
    grade(&m);
    /* (2500, 70) pesa os quatro cantos e da 312,5 -> 313 (3,13 ms). */
    expect_ms(&m, 3, 3, 2500, 70, 313);

    ecu_map_t t;
    memset(&t, 0, sizeof(t));
    t.x[0] = 0;
    t.x[1] = 4;
    t.y[0] = 0;
    t.y[1] = 3;
    t.v[0][0] = 0;
    t.v[0][1] = 0;
    t.v[1][0] = 10;
    t.v[1][1] = 10;
    expect_ms(&t, 2, 2, 2, 1, 3);
    expect_ms(&t, 2, 2, 2, 2, 7);
}

static void test_arestas(void)
{
    ecu_map_t m;
    grade(&m);
    expect_ms(&m, 3, 3, 1000, 45, 150);
    expect_ms(&m, 3, 3, 1500, 30, 125);
    expect_ms(&m, 3, 3, 4000, 80, 450);
}

static void test_fora_da_faixa_usa_a_borda(void)
{
    ecu_map_t m;
    grade(&m);
    expect_ms(&m, 3, 3, 0, 0, 100);
    expect_ms(&m, 3, 3, 30000, 30000, 500);
    expect_ms(&m, 3, 3, 500, 80, 250);
    expect_ms(&m, 3, 3, 9999, 45, 350);
    expect_ms(&m, 3, 3, 1500, 5, 125);
    expect_ms(&m, 3, 3, 1500, 500, 325);
}

static void test_segmento_que_contem_o_ponto(void)
{
    ecu_map_t m;
    grade(&m);
    uint8_t col = 9;
    uint8_t row = 9;
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 3, 3, 3000, 1, 80, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(1, col);
    TEST_ASSERT_EQUAL_UINT8(1, row);
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 3, 3, 1500, 1, 45, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(0, col);
    TEST_ASSERT_EQUAL_UINT8(0, row);
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 3, 3, 2000, 1, 60, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(1, col);
    TEST_ASSERT_EQUAL_UINT8(1, row);
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 3, 3, 4000, 1, 100, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(1, col);
    TEST_ASSERT_EQUAL_UINT8(1, row);
}

static void test_celula_no_limite_do_int16(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    m.x[0] = 0;
    m.x[1] = 32767;
    m.y[0] = 0;
    m.y[1] = 32767;
    m.v[0][0] = 2000;
    m.v[0][1] = 2000;
    m.v[1][0] = 2000;
    m.v[1][1] = 2000;
    expect_ms(&m, 2, 2, 12345, 20000, 2000);

    m.v[0][0] = 0;
    m.v[0][1] = 32767;
    m.v[1][0] = 32767;
    m.v[1][1] = 0;
    expect_ms(&m, 2, 2, 0, 32767, 32767);
    expect_ms(&m, 2, 2, 32767, 32767, 0);
}

static void test_eixo_invalido_nao_escreve(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    m.x[0] = 0;
    m.x[1] = 10;
    m.y[0] = 0;
    m.y[1] = 10;
    TEST_ASSERT_TRUE(ecu_axis_valid(m.x, 2));

    m.x[0] = 0;
    m.x[1] = 5;
    m.x[2] = 5;
    TEST_ASSERT_FALSE(ecu_axis_valid(m.x, 3));
    m.x[0] = 0;
    m.x[1] = 9;
    m.x[2] = 5;
    TEST_ASSERT_FALSE(ecu_axis_valid(m.x, 3));
    TEST_ASSERT_FALSE(ecu_axis_valid(NULL, 2));
    TEST_ASSERT_FALSE(ecu_axis_valid(m.x, 1));
    TEST_ASSERT_FALSE(ecu_axis_valid(m.x, 0));

    m.x[0] = 0;
    m.x[1] = 10;
    int32_t out = 777;
    TEST_ASSERT_FALSE(ecu_map_lookup(NULL, 2, 2, 1, 1, 1, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_map_lookup(&m, 1, 2, 1, 1, 1, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    m.x[1] = 5;
    m.x[2] = 5;
    TEST_ASSERT_FALSE(ecu_map_lookup(&m, 2, 3, 1, 1, 1, 1, &out));
    TEST_ASSERT_EQUAL_INT(777, out);
    TEST_ASSERT_FALSE(ecu_map_lookup(&m, 2, 2, 1, 1, 1, 1, NULL));

    m.x[0] = 0;
    m.x[1] = 10;
    uint8_t col = 9;
    uint8_t row = 9;
    TEST_ASSERT_FALSE(ecu_map_locate(&m, 1, 2, 1, 1, 1, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(9, col);
    TEST_ASSERT_EQUAL_UINT8(9, row);
    TEST_ASSERT_FALSE(ecu_map_locate(&m, 2, 2, 1, 1, 1, 1, NULL, &row));
}

static void test_dois_por_dois(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    m.x[0] = 1000;
    m.x[1] = 3000;
    m.y[0] = 20;
    m.y[1] = 80;
    m.v[0][0] = 10;
    m.v[0][1] = 30;
    m.v[1][0] = 20;
    m.v[1][1] = 40;
    expect_ms(&m, 2, 2, 1000, 20, 10);
    expect_ms(&m, 2, 2, 3000, 80, 40);
    expect_ms(&m, 2, 2, 2000, 50, 25);
}

static void test_mais_colunas_que_linhas(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    m.x[0] = 1000;
    m.x[1] = 2000;
    m.y[0] = 10;
    m.y[1] = 20;
    m.y[2] = 30;
    m.y[3] = 40;
    const int16_t por_carga[4][2] = {{1, 11}, {2, 12}, {3, 13}, {4, 14}};
    for (int load = 0; load < 4; load++) {
        m.v[load][0] = por_carga[load][0];
        m.v[load][1] = por_carga[load][1];
    }
    expect_ms(&m, 4, 2, 1000, 40, 4);
    expect_ms(&m, 4, 2, 2000, 10, 11);
    expect_ms(&m, 4, 2, 1500, 25, 8);
    uint8_t col = 0;
    uint8_t row = 0;
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 4, 2, 1500, 1, 35, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(0, col);
    TEST_ASSERT_EQUAL_UINT8(2, row);
}

static void test_mais_linhas_de_rpm(void)
{
    ecu_map_t m;
    memset(&m, 0, sizeof(m));
    const int16_t rpm[4] = {1000, 2000, 3000, 4000};
    memcpy(m.x, rpm, sizeof(rpm));
    m.y[0] = 10;
    m.y[1] = 20;
    const int16_t cell[4][2] = {{1, 2}, {3, 4}, {5, 6}, {7, 8}};
    for (int i = 0; i < 4; i++) {
        m.v[0][i] = cell[i][0];
        m.v[1][i] = cell[i][1];
    }
    expect_ms(&m, 2, 4, 3500, 15, 7);
    expect_ms(&m, 2, 4, 1500, 15, 3);
    uint8_t col = 0;
    uint8_t row = 0;
    TEST_ASSERT_TRUE(ecu_map_locate(&m, 2, 4, 3500, 1, 15, 1, &col, &row));
    TEST_ASSERT_EQUAL_UINT8(2, col);
    TEST_ASSERT_EQUAL_UINT8(0, row);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_cantos);
    RUN_TEST(test_cada_no);
    RUN_TEST(test_centro_de_quatro_celulas);
    RUN_TEST(test_fora_do_centro_e_arredondamento);
    RUN_TEST(test_arestas);
    RUN_TEST(test_fora_da_faixa_usa_a_borda);
    RUN_TEST(test_segmento_que_contem_o_ponto);
    RUN_TEST(test_celula_no_limite_do_int16);
    RUN_TEST(test_eixo_invalido_nao_escreve);
    RUN_TEST(test_dois_por_dois);
    RUN_TEST(test_mais_colunas_que_linhas);
    RUN_TEST(test_mais_linhas_de_rpm);
    return UNITY_END();
}
