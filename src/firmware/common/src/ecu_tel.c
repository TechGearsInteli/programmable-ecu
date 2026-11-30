#include "ecu/ecu_tel.h"

#include <stdio.h>
#include <string.h>

static bool take_int(const char **p, int *out, bool neg_ok)
{
    const char *s = *p;
    int sign = 1;
    if (neg_ok && *s == '-') {
        sign = -1;
        s++;
    }
    if (*s < '0' || *s > '9') {
        return false;
    }
    int v = 0;
    int digits = 0;
    while (*s >= '0' && *s <= '9') {
        v = v * 10 + (*s - '0');
        s++;
        if (++digits > 5) {
            return false;
        }
    }
    *out = v * sign;
    *p = s;
    return digits > 0;
}

static bool comma(const char **p)
{
    if (**p != ',') {
        return false;
    }
    (*p)++;
    return true;
}

/** Numero com exatamente @p places casas depois do ponto, em escala 10^places. */
static bool take_fixed(const char **p, int *scaled, int places, bool neg_ok)
{
    int ip = 0;
    if (!take_int(p, &ip, neg_ok) || **p != '.') {
        return false;
    }
    (*p)++;
    int frac = 0;
    for (int i = 0; i < places; i++) {
        char c = **p;
        if (c < '0' || c > '9') {
            return false;
        }
        frac = frac * 10 + (c - '0');
        (*p)++;
    }
    int scale = 1;
    for (int i = 0; i < places; i++) {
        scale *= 10;
    }
    int mag = ip < 0 ? -ip : ip;
    int v = mag * scale + frac;
    *scaled = ip < 0 ? -v : v;
    return true;
}

int ecu_tel_format(char *out, size_t n, uint16_t rpm, uint16_t pw_us, int16_t adv_x10, uint16_t map_kpa_x10,
                   int16_t clt_x10, bool sync, uint16_t bat_mv, int16_t iat_x10, bool pump)
{
    unsigned pw = ((unsigned)pw_us + 5u) / 10u;
    if (pw > 9999u) {
        pw = 9999u;
    }
    int adv = adv_x10;
    const char *asign = "";
    if (adv < 0) {
        asign = "-";
        adv = -adv;
    }
    int clt = clt_x10 >= 0 ? (clt_x10 + 5) / 10 : (clt_x10 - 5) / 10;
    int iat = iat_x10 >= 0 ? (iat_x10 + 5) / 10 : (iat_x10 - 5) / 10;
    unsigned bat = ((unsigned)bat_mv + 50u) / 100u;
    return snprintf(out, n, "TEL,%u,%u.%02u,%s%d.%d,%u.%u,%d,%u,%u.%u,%d,%u\n", (unsigned)rpm, pw / 100u,
                    pw % 100u, asign, adv / 10, adv % 10, (unsigned)map_kpa_x10 / 10u,
                    (unsigned)map_kpa_x10 % 10u, clt, sync ? 1u : 0u, bat / 10u, bat % 10u, iat, pump ? 1u : 0u);
}

bool ecu_tel_parse(const char *line, ecu_tel_t *out)
{
    if (!line || strncmp(line, "TEL,", 4) != 0) {
        return false;
    }
    const char *p = line + 4;
    int rpm, pw, adv, map_kpa, clt, sync, bat, iat, pump;
    if (!take_int(&p, &rpm, false) || !comma(&p)) {
        return false;
    }
    if (!take_fixed(&p, &pw, 2, false) || !comma(&p)) {
        return false;
    }
    if (!take_fixed(&p, &adv, 1, true) || !comma(&p)) {
        return false;
    }
    if (!take_fixed(&p, &map_kpa, 1, false) || !comma(&p)) {
        return false;
    }
    if (!take_int(&p, &clt, true) || !comma(&p)) {
        return false;
    }
    if (!take_int(&p, &sync, false) || !comma(&p)) {
        return false;
    }
    if (!take_fixed(&p, &bat, 1, false) || !comma(&p)) {
        return false;
    }
    if (!take_int(&p, &iat, true) || !comma(&p)) {
        return false;
    }
    if (!take_int(&p, &pump, false)) {
        return false;
    }
    if (*p != '\0' && *p != '\r') {
        return false;
    }
    if (rpm < 0 || rpm > 20000 || pw < 0 || pw > 10000) {
        return false;
    }
    if (sync != 0 && sync != 1) {
        return false;
    }
    if (pump != 0 && pump != 1) {
        return false;
    }
    if (bat < 0 || bat > 300 || map_kpa < 0 || map_kpa > 5000) {
        return false;
    }
    out->rpm = (uint16_t)rpm;
    out->pw_x100 = (uint16_t)pw;
    out->adv_x10 = (int16_t)adv;
    out->map_kpa_x10 = (int16_t)map_kpa;
    out->clt_c = (int16_t)clt;
    out->sync = (uint8_t)sync;
    out->bat_x10 = (uint16_t)bat;
    out->iat_c = (int16_t)iat;
    out->pump = (uint8_t)pump;
    return true;
}
