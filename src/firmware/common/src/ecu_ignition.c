#include "ecu/ecu_ignition.h"

#include <stddef.h>

bool ecu_angle_to_us(uint32_t angle_x10, uint16_t rpm, uint32_t *out_us)
{
    if (out_us == NULL || rpm == 0) {
        return false;
    }
    /* Uma volta (3600 decimos) leva 60e6/rpm us.
     * us = angle_x10 * 50000 / (3 * rpm). */
    const uint64_t num = (uint64_t)angle_x10 * 50000u;
    const uint64_t den = (uint64_t)rpm * 3u;
    const uint64_t us = (num + den / 2u) / den;
    *out_us = us > UINT32_MAX ? UINT32_MAX : (uint32_t)us;
    return true;
}

ecu_spark_status_t ecu_spark_schedule(const ecu_spark_in_t *in, ecu_spark_out_t *out)
{
    if (in == NULL || out == NULL || in->rpm == 0) {
        return ECU_SPARK_BAD_INPUT;
    }

    int32_t advance = in->advance_x10;
    if (advance > in->max_advance_x10) {
        advance = in->max_advance_x10;
    }
    if (advance < ECU_IGN_ADVANCE_MIN_X10) {
        advance = ECU_IGN_ADVANCE_MIN_X10;
    }
    if (advance > (int32_t)in->ref_btdc_x10) {
        return ECU_SPARK_TOO_EARLY;
    }

    uint32_t spark_us = 0;
    const uint32_t delta = (uint32_t)((int32_t)in->ref_btdc_x10 - advance);
    if (!ecu_angle_to_us(delta, in->rpm, &spark_us)) {
        return ECU_SPARK_BAD_INPUT;
    }

    out->advance_x10 = (int16_t)advance;
    out->spark_us = spark_us;
    if (spark_us < in->dwell_us) {
        out->dwell_start_us = 0;
        return ECU_SPARK_SHORT_DWELL;
    }
    out->dwell_start_us = spark_us - in->dwell_us;
    return ECU_SPARK_OK;
}
