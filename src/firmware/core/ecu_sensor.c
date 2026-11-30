#include "ecu_sensor.h"

#include <stddef.h>

ecu_sensor_status_t ecu_sensor_convert(const ecu_sensor_linear_t *s, uint16_t mv,
                                       int16_t *out)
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

    /* Media das duas pontas pesada pela distancia: um unico arredondamento. */
    const int64_t dx = (int64_t)s->mv_max - s->mv_min;
    const int64_t w = (int64_t)mv - s->mv_min;
    const int64_t num = (int64_t)s->val_min * (dx - w) + (int64_t)s->val_max * w;

    /* A divisao do C trunca para o zero, entao o meio se soma com o sinal de num. */
    const int64_t half = dx / 2;
    *out = (int16_t)((num >= 0 ? num + half : num - half) / dx);
    return ECU_SENSOR_OK;
}
