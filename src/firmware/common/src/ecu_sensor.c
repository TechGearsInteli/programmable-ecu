#include "ecu/ecu_sensor.h"

#include <stddef.h>

const ecu_sensor_linear_t ECU_BENCH_MAP_KPA_X10 = {
    ECU_BENCH_POT_MV_MIN, ECU_BENCH_POT_MV_MAX, 200, 1000};
const ecu_sensor_linear_t ECU_BENCH_CLT_C_X10 = {
    ECU_BENCH_POT_MV_MIN, ECU_BENCH_POT_MV_MAX, -100, 1100};
const ecu_sensor_linear_t ECU_BENCH_TPS_PCT = {
    ECU_BENCH_POT_MV_MIN, ECU_BENCH_POT_MV_MAX, 0, 100};
const ecu_sensor_linear_t ECU_BENCH_RPM = {
    ECU_BENCH_POT_MV_MIN, ECU_BENCH_POT_MV_MAX, 250, 7000};

ecu_sensor_status_t ecu_sensor_convert(const ecu_sensor_linear_t *s, uint16_t mv, int16_t *out)
{
    if (s == NULL || out == NULL || s->mv_min >= s->mv_max) {
        return ECU_SENSOR_BAD_CONFIG;
    }
    if (mv < s->mv_min) {
        return ECU_SENSOR_LOW;
    }
    if (mv > s->mv_max) {
        return ECU_SENSOR_HIGH;
    }

    const int64_t dx = (int64_t)s->mv_max - s->mv_min;
    const int64_t w = (int64_t)mv - s->mv_min;
    const int64_t num = (int64_t)s->val_min * (dx - w) + (int64_t)s->val_max * w;
    const int64_t half = dx / 2;
    *out = (int16_t)((num >= 0 ? num + half : num - half) / dx);
    return ECU_SENSOR_OK;
}
