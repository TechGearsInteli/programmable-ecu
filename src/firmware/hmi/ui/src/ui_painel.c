/* Painel de instrumentos (1.7.1.1 / 1.7.1.2) e alertas (1.7.1.3). */
#include <stdio.h>
#include <string.h>

#include "hmi/ui_internal.h"

#define GAUGE_START_DEG 135
#define GAUGE_SWEEP_DEG 270
#define GAUGE_SLIDE_MS 80
#define GAUGE_CY 84
#define GAUGE_R 76
#define GAUGE_NEEDLE 58

static lv_obj_t *gauge;
static lv_obj_t *needle;
static lv_obj_t *rate_lbl;
static lv_obj_t *pump_lbl;
static lv_point_precise_t needle_pts[2];
static bool scale_built;
static int32_t shown_rpm;
static int32_t from_rpm;
static int32_t target_rpm = -1;
static uint32_t slide_t0;
static uint32_t rate_t0;
static uint32_t rate_msgs;
static uint32_t frames;
static char rpm_cache[8] = "";
static char rate_cache[48] = "";
static char sync_cache[48] = "";
static char pump_cache[24] = "";
static bool number_red;
static int32_t drawn_rpm;

static void on_frame(lv_event_t *e)
{
    (void)e;
    frames++;
}

/* Fundo da escala: 0 ate 7500. Marcas e a faixa vermelha usam este teto.
 * O ponteiro nao: ele para no corte, em move_needle. */
static int32_t gauge_deg(int32_t rpm)
{
    if (rpm < 0) {
        rpm = 0;
    }
    if (rpm > ECU_FIT_GAUGE_MAX_RPM) {
        rpm = ECU_FIT_GAUGE_MAX_RPM;
    }
    return GAUGE_START_DEG + (rpm * GAUGE_SWEEP_DEG) / ECU_FIT_GAUGE_MAX_RPM;
}

static void polar(int32_t cx, int32_t cy, int32_t ang, int32_t r, int32_t *x, int32_t *y)
{
    *x = cx + (int32_t)(((int64_t)lv_trigo_sin((int16_t)(ang + 90)) * r) >> 15);
    *y = cy + (int32_t)(((int64_t)lv_trigo_sin((int16_t)ang) * r) >> 15);
}

static void set_text_if(lv_obj_t *lbl, const char *text, char *cache, size_t cache_n)
{
    if (strcmp(cache, text) == 0) {
        return;
    }
    snprintf(cache, cache_n, "%s", text);
    lv_label_set_text(lbl, cache);
}

static const char *const TILE_NAME[8] = {
    "Tempo de injeção", "Avanço de ignição", "Carga (MAP)", "Borboleta (TPS)",
    "Motor (CLT)", "Ar (IAT)", "Bateria", "Célula de comb.",
};

void hmi_painel_create(lv_obj_t *parent)
{
    g_ui.p_alert = lv_obj_create(parent);
    lv_obj_set_size(g_ui.p_alert, LV_PCT(100), 40);
    lv_obj_set_pos(g_ui.p_alert, 0, 0);
    lv_obj_set_style_bg_color(g_ui.p_alert, HMI_C_PANEL, 0);
    lv_obj_set_style_border_width(g_ui.p_alert, 0, 0);
    lv_obj_set_style_radius(g_ui.p_alert, 6, 0);
    lv_obj_remove_flag(g_ui.p_alert, LV_OBJ_FLAG_SCROLLABLE);
    g_ui.p_alert_lbl = hmi_label(g_ui.p_alert, &hmi_font_16, HMI_C_MUTED, "");
    lv_obj_center(g_ui.p_alert_lbl);

    gauge = hmi_panel(parent);
    lv_obj_set_size(gauge, LV_PCT(100), 200);
    lv_obj_set_pos(gauge, 0, 40);
    g_ui.p_rpm = hmi_label(gauge, &lv_font_montserrat_48, HMI_C_TEXT, "0");
    g_ui.p_sync = hmi_label(gauge, &hmi_font_16, HMI_C_MUTED, "");
    lv_obj_align(g_ui.p_sync, LV_ALIGN_TOP_RIGHT, -4, 0);
    pump_lbl = hmi_label(gauge, &hmi_font_14, HMI_C_MUTED, "");
    lv_obj_align(pump_lbl, LV_ALIGN_TOP_LEFT, 4, 0);
    rate_lbl = hmi_label(gauge, &hmi_font_14, HMI_C_MUTED, "");
    lv_obj_align(rate_lbl, LV_ALIGN_BOTTOM_RIGHT, -4, 0);
    lv_display_add_event_cb(lv_display_get_default(), on_frame, LV_EVENT_RENDER_READY, NULL);

    const int32_t tw = (HMI_CONTENT_W - 8 - 3 * 6) / 4;
    for (int i = 0; i < 8; i++) {
        lv_obj_t *tile = hmi_panel(parent);
        lv_obj_set_size(tile, tw, 74);
        lv_obj_set_pos(tile, (i % 4) * (tw + 6), 246 + (i / 4) * 78);
        lv_obj_t *n = hmi_label(tile, &hmi_font_14, HMI_C_MUTED, TILE_NAME[i]);
        lv_obj_set_pos(n, 2, 0);
        g_ui.p_val[i] = hmi_label(tile, &hmi_font_28, HMI_C_TEXT, "--");
        lv_obj_align(g_ui.p_val[i], LV_ALIGN_BOTTOM_LEFT, 2, -4);
    }

    lv_obj_t *corr = hmi_panel(parent);
    lv_obj_set_size(corr, LV_PCT(100), 40);
    lv_obj_set_pos(corr, 0, 404);
    g_ui.p_corr = hmi_label(corr, &hmi_font_14, HMI_C_MUTED, "");
    lv_obj_set_width(g_ui.p_corr, LV_PCT(100));
    lv_label_set_long_mode(g_ui.p_corr, LV_LABEL_LONG_WRAP);
}

static void fmt_x10(char *buf, size_t n, int32_t v, const char *unit)
{
    hmi_fmt_value(buf, n, ECU_UNIT_PCT_X10, v, false); /* qualquer unidade com 1 casa */
    size_t len = 0;
    while (buf[len]) len++;
    snprintf(buf + len, n - len, " %s", unit);
}

static void build_scale(void)
{
    if (scale_built) {
        return;
    }
    lv_obj_update_layout(gauge);
    const int32_t w = lv_obj_get_width(gauge);
    if (w < 40) {
        return;
    }
    scale_built = true;
    const int32_t cx = w / 2;
    const int32_t cy = GAUGE_CY;
    const int32_t radius = GAUGE_R;

    lv_obj_t *arc = lv_arc_create(gauge);
    lv_obj_set_size(arc, radius * 2, radius * 2);
    lv_obj_set_pos(arc, cx - radius, cy - radius);
    lv_arc_set_bg_angles(arc, GAUGE_START_DEG, GAUGE_START_DEG + GAUGE_SWEEP_DEG);
    lv_arc_set_angles(arc, GAUGE_START_DEG, GAUGE_START_DEG);
    lv_obj_remove_flag(arc, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_arc_width(arc, 8, LV_PART_MAIN);
    lv_obj_set_style_arc_color(arc, HMI_C_PANEL2, LV_PART_MAIN);
    lv_obj_set_style_arc_width(arc, 0, LV_PART_INDICATOR);
    lv_obj_set_style_bg_opa(arc, LV_OPA_TRANSP, LV_PART_KNOB);
    lv_obj_set_style_pad_all(arc, 0, LV_PART_KNOB);

    const int32_t red0 = gauge_deg(ECU_FIT_REDLINE_RPM);
    const int32_t red1 = gauge_deg(ECU_FIT_GAUGE_MAX_RPM);
    lv_obj_t *red = lv_arc_create(gauge);
    lv_obj_set_size(red, radius * 2, radius * 2);
    lv_obj_set_pos(red, cx - radius, cy - radius);
    lv_arc_set_bg_angles(red, red0, red1);
    lv_arc_set_range(red, 0, 1);
    lv_arc_set_value(red, 1);
    lv_obj_remove_flag(red, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_arc_opa(red, LV_OPA_TRANSP, LV_PART_MAIN);
    lv_obj_set_style_arc_width(red, 8, LV_PART_INDICATOR);
    lv_obj_set_style_arc_color(red, HMI_C_DANGER, LV_PART_INDICATOR);
    lv_obj_set_style_bg_opa(red, LV_OPA_TRANSP, LV_PART_KNOB);

    static lv_point_precise_t ticks[16][2];
    for (int rpm = 0; rpm <= ECU_FIT_GAUGE_MAX_RPM; rpm += ECU_FIT_GAUGE_TICK_RPM) {
        const bool major = (rpm % 1000) == 0 && rpm <= 7000;
        const int32_t ang = gauge_deg(rpm);
        int32_t x0, y0, x1, y1;
        polar(cx, cy, ang, radius - (major ? 16 : 10), &x0, &y0);
        polar(cx, cy, ang, radius - 2, &x1, &y1);
        const int slot = rpm / ECU_FIT_GAUGE_TICK_RPM;
        ticks[slot][0].x = x0;
        ticks[slot][0].y = y0;
        ticks[slot][1].x = x1;
        ticks[slot][1].y = y1;
        lv_obj_t *ln = lv_line_create(gauge);
        lv_obj_set_size(ln, w, 200);
        lv_line_set_points(ln, ticks[slot], 2);
        lv_obj_set_style_line_width(ln, major ? 2 : 1, 0);
        lv_obj_set_style_line_color(ln, major ? HMI_C_TEXT : HMI_C_MUTED, 0);
        if (rpm <= 7000 && rpm % 1000 == 0) {
            char num[4];
            snprintf(num, sizeof(num), "%d", rpm / 1000);
            int32_t lx, ly;
            polar(cx, cy, ang, radius - 28, &lx, &ly);
            lv_obj_t *lb = hmi_label(gauge, &hmi_font_14, HMI_C_TEXT, num);
            lv_obj_set_pos(lb, lx - 6, ly - 8);
        }
    }

    needle = lv_line_create(gauge);
    lv_obj_set_size(needle, w, 200);
    lv_obj_set_style_line_width(needle, 3, 0);
    lv_obj_set_style_line_rounded(needle, true, 0);
    lv_obj_set_style_line_color(needle, HMI_C_TEXT, 0);
    needle_pts[0].x = cx;
    needle_pts[0].y = cy;
    needle_pts[1] = needle_pts[0];
    lv_line_set_points(needle, needle_pts, 2);
    g_ui.p_rpm_bar = needle;

    lv_obj_align(g_ui.p_rpm, LV_ALIGN_BOTTOM_MID, 0, -16);
    lv_obj_move_foreground(g_ui.p_rpm);
    lv_obj_move_foreground(g_ui.p_sync);
    lv_obj_move_foreground(pump_lbl);
    lv_obj_move_foreground(rate_lbl);
}

static void move_needle(int32_t rpm)
{
    if (!needle) {
        return;
    }
    const int32_t w = lv_obj_get_width(gauge);
    const int32_t cx = w / 2;
    const int32_t cy = GAUGE_CY;
    if (rpm > ECU_FIT_REV_CUT_RPM) {
        rpm = ECU_FIT_REV_CUT_RPM;
    }
    drawn_rpm = rpm;
    int32_t x, y;
    polar(cx, cy, gauge_deg(rpm), GAUGE_NEEDLE, &x, &y);
    if (needle_pts[0].x == cx && needle_pts[0].y == cy && needle_pts[1].x == x && needle_pts[1].y == y) {
        return;
    }
    needle_pts[0].x = cx;
    needle_pts[0].y = cy;
    needle_pts[1].x = x;
    needle_pts[1].y = y;
    lv_line_set_points(needle, needle_pts, 2);
    lv_obj_set_style_line_color(needle, rpm >= ECU_FIT_REDLINE_RPM ? HMI_C_DANGER : HMI_C_TEXT, 0);
}

int32_t hmi_painel_needle_rpm(void)
{
    return drawn_rpm;
}

void hmi_painel_fast(void)
{
    build_scale();
    const ecu_hmi_link_t *l = g_ui.link;
    const bool fresh = l->tel_ok && g_ui.now - l->tel_ms <= ECU_LINK_ALIVE_MS;
    char sync[48];
    char pump[24] = "";
    int32_t goal = 0;
    const char *number = "--";
    char num[8];
    if (!fresh) {
        snprintf(sync, sizeof(sync), "Sem dados do ESP do motor");
    } else if (!l->tel.sync) {
        snprintf(sync, sizeof(sync), "Sem sincronismo");
        snprintf(pump, sizeof(pump), "%s", l->tel.pump ? "Bomba ligada" : "Bomba desligada");
        number = "0";
    } else {
        snprintf(sync, sizeof(sync), LV_SYMBOL_OK " Sincronizado");
        snprintf(pump, sizeof(pump), "%s", l->tel.pump ? "Bomba ligada" : "Bomba desligada");
        snprintf(num, sizeof(num), "%u", l->tel.rpm);
        number = num;
        goal = l->tel.rpm > ECU_FIT_REV_CUT_RPM ? ECU_FIT_REV_CUT_RPM : l->tel.rpm;
    }
    if (goal != target_rpm) {
        from_rpm = shown_rpm;
        target_rpm = goal;
        slide_t0 = g_ui.now;
    }
    const uint32_t elapsed = g_ui.now - slide_t0;
    if (elapsed >= GAUGE_SLIDE_MS) {
        shown_rpm = target_rpm;
    } else {
        shown_rpm = from_rpm + (int32_t)(((int64_t)(target_rpm - from_rpm) * (int64_t)elapsed) / GAUGE_SLIDE_MS);
    }
    move_needle(shown_rpm);
    set_text_if(g_ui.p_rpm, number, rpm_cache, sizeof(rpm_cache));
    const bool red = fresh && l->tel.sync && l->tel.rpm >= ECU_FIT_REDLINE_RPM;
    if (red != number_red) {
        number_red = red;
        lv_obj_set_style_text_color(g_ui.p_rpm, red ? HMI_C_DANGER : HMI_C_TEXT, 0);
    }
    set_text_if(g_ui.p_sync, sync, sync_cache, sizeof(sync_cache));
    set_text_if(pump_lbl, pump, pump_cache, sizeof(pump_cache));

    if (rate_t0 == 0) {
        rate_t0 = g_ui.now;
        rate_msgs = l->tel_count;
        frames = 0;
    }
    const uint32_t dt = g_ui.now - rate_t0;
    if (dt >= 1000) {
        char rate[48];
        const uint32_t msgs = (l->tel_count - rate_msgs) * 1000u / dt;
        const uint32_t fps = frames * 1000u / dt;
        snprintf(rate, sizeof(rate), "%lu msg/s · %lu q/s", (unsigned long)msgs, (unsigned long)fps);
        set_text_if(rate_lbl, rate, rate_cache, sizeof(rate_cache));
        rate_t0 = g_ui.now;
        rate_msgs = l->tel_count;
        frames = 0;
    }
}

void hmi_painel_refresh(void)
{
    hmi_painel_fast();
    const ecu_hmi_link_t *l = g_ui.link;
    const bool alive = ecu_hmi_link_alive(l, g_ui.now);
    const ecu_telemetry_t *t = &l->tlm;
    char buf[320], a[24], b[24], c[24], d[24], e[24];

    /* Vermelho do giro: 6000 fixo. Temperatura: limite da ficha. Nao mexe no mapa. */
    const bool have_clt = l->params[ECU_PAR_ALERT_CLT_X10].ok;
    const int32_t lim_clt = l->params[ECU_PAR_ALERT_CLT_X10].p.value;
    const bool tel_fresh = l->tel_ok && g_ui.now - l->tel_ms <= ECU_LINK_ALIVE_MS;
    const int32_t rpm_now = (tel_fresh && l->tel.sync) ? l->tel.rpm : 0;
    /* Vermelho fixo da foto do painel. O alarme ajustavel fica para o remap. */
    g_ui.alert_rpm = tel_fresh && l->tel.sync && rpm_now >= ECU_FIT_REDLINE_RPM;
    g_ui.alert_clt = alive && have_clt && t->clt_x10 > lim_clt;

    if (g_ui.alert_rpm || g_ui.alert_clt) {
        char r[80] = "", k[80] = "";
        if (g_ui.alert_rpm) {
            snprintf(r, sizeof(r), "Rotação acima de %d (%ld rpm)", ECU_FIT_REDLINE_RPM, (long)rpm_now);
        }
        if (g_ui.alert_clt) {
            hmi_fmt_with_unit(a, sizeof(a), ECU_UNIT_DEGC_X10, t->clt_x10, false);
            hmi_fmt_with_unit(b, sizeof(b), ECU_UNIT_DEGC_X10, lim_clt, false);
            snprintf(k, sizeof(k), "Motor quente (%s > %s)", a, b);
        }
        snprintf(buf, sizeof(buf), LV_SYMBOL_WARNING " %s%s%s", r, (r[0] && k[0]) ? "  ·  " : "", k);
        lv_label_set_text(g_ui.p_alert_lbl, buf);
        lv_obj_set_style_bg_color(g_ui.p_alert, HMI_C_DANGER, 0);
        lv_obj_set_style_text_color(g_ui.p_alert_lbl, lv_color_white(), 0);
    } else {
        if (have_clt) {
            hmi_fmt_with_unit(a, sizeof(a), ECU_UNIT_DEGC_X10, lim_clt, false);
            snprintf(buf, sizeof(buf), "Sem alertas · faixa vermelha a partir de %d rpm ou %s", ECU_FIT_REDLINE_RPM, a);
        } else {
            snprintf(buf, sizeof(buf), "Sem alertas · faixa vermelha a partir de %d rpm", ECU_FIT_REDLINE_RPM);
        }
        lv_label_set_text(g_ui.p_alert_lbl, buf);
        lv_obj_set_style_bg_color(g_ui.p_alert, HMI_C_PANEL, 0);
        lv_obj_set_style_text_color(g_ui.p_alert_lbl, HMI_C_MUTED, 0);
    }

    if (!alive) {
        for (int i = 0; i < 8; i++) lv_label_set_text(g_ui.p_val[i], "--");
        lv_label_set_text(g_ui.p_corr, "Correções: aguardando telemetria");
        return;
    }

    hmi_fmt_with_unit(buf, sizeof(buf), ECU_UNIT_MS_X100, (t->pw_us + 5) / 10, false);
    lv_label_set_text(g_ui.p_val[0], buf);
    hmi_fmt_with_unit(buf, sizeof(buf), ECU_UNIT_DEG_X10, t->advance_x10, false);
    lv_label_set_text(g_ui.p_val[1], buf);
    fmt_x10(buf, sizeof(buf), t->map_kpa_x10, "kPa");
    lv_label_set_text(g_ui.p_val[2], buf);
    lv_label_set_text_fmt(g_ui.p_val[3], "%u %%", t->tps_pct);
    hmi_fmt_with_unit(buf, sizeof(buf), ECU_UNIT_DEGC_X10, t->clt_x10, false);
    lv_label_set_text(g_ui.p_val[4], buf);
    lv_obj_set_style_text_color(g_ui.p_val[4], g_ui.alert_clt ? HMI_C_DANGER : HMI_C_TEXT, 0);
    hmi_fmt_with_unit(buf, sizeof(buf), ECU_UNIT_DEGC_X10, t->iat_x10, false);
    lv_label_set_text(g_ui.p_val[5], buf);
    hmi_fmt_with_unit(buf, sizeof(buf), ECU_UNIT_VOLT_X10, (t->vbat_mv + 50) / 100, false);
    lv_label_set_text(g_ui.p_val[6], buf);
    hmi_fmt_value(a, sizeof(a), ECU_UNIT_MS_X100, t->fuel_cell, false);
    snprintf(buf, sizeof(buf), "[%u,%u] %s", t->fuel_row, t->fuel_col, a);
    lv_label_set_text(g_ui.p_val[7], buf);

    hmi_fmt_with_unit(a, sizeof(a), ECU_UNIT_PCT_X10, t->corr_warm_x10, true);
    hmi_fmt_with_unit(b, sizeof(b), ECU_UNIT_PCT_X10, t->corr_iat_x10, true);
    hmi_fmt_with_unit(c, sizeof(c), ECU_UNIT_PCT_X10, t->corr_crank_x10, true);
    hmi_fmt_with_unit(d, sizeof(d), ECU_UNIT_PCT_X10, t->corr_accel_x10, true);
    hmi_fmt_value(e, sizeof(e), ECU_UNIT_MS_X100, t->fuel_interp_x100, false);
    snprintf(buf, sizeof(buf),
             "Correções valendo: aquecimento %s · ar %s · partida %s · aceleração %s · tempo morto %u µs · "
             "mapa interpolado %s ms",
             a, b, c, d, t->dead_time_us, e);
    lv_label_set_text(g_ui.p_corr, buf);
}
