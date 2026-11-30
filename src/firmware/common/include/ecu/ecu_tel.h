/**
 * Linha de texto da telemetria ao vivo, fase de mesa.
 *
 *   TEL,<rpm>,<pw_ms>,<adv_deg>,<map_kpa>,<clt_c>,<sync>,<bat_v>,<iat_c>,<bomba>
 *   TEL,850,2.40,10.0,18.5,85,1,13.9,32,1
 *
 * map_kpa e a pressao do coletor em kPa, com uma casa (18.5 = 18,5 kPa).
 * Nao e porcento de carga. Bomba: 1 ligada, 0 desligada.
 * Quando sair da mesa, esta linha migra para um frame binario. Nao agora.
 * O pedido de mudar o mapa continua no protocolo binario.
 */
#ifndef ECU_TEL_H
#define ECU_TEL_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    uint16_t rpm;
    uint16_t pw_x100;   /* ms x100 (240 = 2,40 ms) */
    int16_t adv_x10;    /* graus x10 */
    int16_t map_kpa_x10; /* kPa x10 (185 = 18,5 kPa) */
    int16_t clt_c;
    uint8_t sync;       /* 0 ou 1 */
    uint16_t bat_x10;   /* volts x10 (139 = 13,9 V) */
    int16_t iat_c;
    uint8_t pump;       /* 0 ou 1 */
} ecu_tel_t;

/** Escreve a linha com \\n. Devolve o tamanho, ou 0 se nao coube. */
int ecu_tel_format(char *out, size_t n, uint16_t rpm, uint16_t pw_us, int16_t adv_x10, uint16_t map_kpa_x10,
                   int16_t clt_x10, bool sync, uint16_t bat_mv, int16_t iat_x10, bool pump);

/** Aceita a linha sem \\n. Linha cortada ou fora do formato devolve false. */
bool ecu_tel_parse(const char *line, ecu_tel_t *out);

#ifdef __cplusplus
}
#endif

#endif /* ECU_TEL_H */
