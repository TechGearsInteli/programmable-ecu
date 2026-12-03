import { writeFileSync } from "fs";
import { dirname, join } from "path";
import { fileURLToPath } from "url";

const dir = dirname(fileURLToPath(import.meta.url));

const C = {
  sinal: "#1b7a3a",
  v12: "#c0392b",
  v5: "#d35400",
  v33: "#6c3483",
  gnd: "#1c2833",
  pulso: "#1a5276",
  uart: "#0e6655",
};

const ORIGEM = {
  carro: { fill: "#e7f6ec", stroke: "#1b7a3a", nome: "já existe no carro" },
  nossa: { fill: "#eaf3fb", stroke: "#1a5276", nome: "a TechGears faz" },
  confirmar: { fill: "#fff8d6", stroke: "#8a6d00", nome: "a confirmar no carro" },
};

function esc(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function header(title, subtitle) {
  return `
  <text x="36" y="40" font-size="28" font-weight="700">${esc(title)}</text>
  <text x="36" y="68" font-size="15" fill="#333">${esc(subtitle)}</text>
  <g font-size="14">
    <rect x="36" y="84" width="18" height="12" fill="${C.sinal}"/><text x="60" y="95">sinal de sensor</text>
    <rect x="210" y="84" width="18" height="12" fill="${C.v12}"/><text x="234" y="95">12 V</text>
    <rect x="300" y="84" width="18" height="12" fill="${C.v5}"/><text x="324" y="95">5 V</text>
    <rect x="380" y="84" width="18" height="12" fill="${C.v33}"/><text x="404" y="95">3,3 V</text>
    <rect x="470" y="84" width="18" height="12" fill="${C.gnd}"/><text x="494" y="95">terra</text>
    <rect x="560" y="84" width="18" height="12" fill="${C.pulso}"/><text x="584" y="95">pulso de saída</text>
    <rect x="740" y="84" width="18" height="12" fill="${C.uart}"/><text x="764" y="95">UART</text>
    <rect x="860" y="82" width="16" height="16" fill="${ORIGEM.carro.fill}" stroke="${ORIGEM.carro.stroke}"/>
    <text x="882" y="95">${ORIGEM.carro.nome}</text>
    <rect x="1080" y="82" width="16" height="16" fill="${ORIGEM.nossa.fill}" stroke="${ORIGEM.nossa.stroke}"/>
    <text x="1102" y="95">${ORIGEM.nossa.nome}</text>
    <rect x="1280" y="82" width="16" height="16" fill="${ORIGEM.confirmar.fill}" stroke="${ORIGEM.confirmar.stroke}" stroke-dasharray="4 3"/>
    <text x="1302" y="95">${ORIGEM.confirmar.nome}</text>
  </g>
  <text x="36" y="122" font-size="13" fill="#6b4e00">Avisos: emenda com a bateria desconectada. Lâmpada antes de bico ou bobina. 12 V nunca no GPIO. Pull-down de 10 kΩ em todo gate e em toda entrada do 74HCT244.</text>
  <text x="36" y="140" font-size="13" fill="#6b4e00">Analógicos com teto ~2,8 V. Não usar strapping 0, 3, 45, 46, USB 19 e 20, UART0 43 e 44, nem o LED 48. O 38 é o /OE do 74HCT244 (conferir se é o LED na v1.1). Lata: conferir WROOM-1 N8R2. Se vier N16R8 ou N8R8, avisar.</text>
  <text x="36" y="158" font-size="13" fill="#6b4e00">O desenho mostra os pinos novos da S3 N8R2. O firmware ainda está nos pinos antigos da ESP32 clássica. O Lucas atualiza isso num PR só de código, depois.</text>`;
}

function sheet(opts) {
  const rowH = 86;
  const top = 196;
  const h = top + opts.lanes.length * rowH + 70;
  const w = 2800;
  const parts = [];
  parts.push(`<?xml version="1.0" encoding="UTF-8"?>`);
  parts.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" font-family="Segoe UI, Arial, sans-serif">`);
  parts.push(`<rect width="${w}" height="${h}" fill="#f7f5f2"/>`);
  parts.push(header(opts.title, opts.subtitle));

  const x0 = 36;
  const xPlug = 700;
  const xMid = 1180;
  const xRight = 1860;
  parts.push(`<text x="${x0}" y="168" font-size="13" font-weight="700" fill="#555">${esc(opts.leftTitle)}</text>`);
  parts.push(`<text x="${xPlug}" y="168" font-size="13" font-weight="700" fill="#555">${esc(opts.plugTitle)}</text>`);
  parts.push(`<text x="${xMid}" y="168" font-size="13" font-weight="700" fill="#555">${esc(opts.midTitle)}</text>`);
  parts.push(`<text x="${xRight}" y="168" font-size="13" font-weight="700" fill="#555">${esc(opts.rightTitle)}</text>`);

  if (opts.mostrarPlaca) {
    parts.push(`<rect x="2100" y="78" width="640" height="28" rx="4" fill="#d5d8dc" stroke="#2c3e50"/>`);
    parts.push(`<text x="2112" y="98" font-size="16" font-weight="700">Placa calculadora: ESP32-S3 DevKitC-1 N8R2. Lata a conferir: WROOM-1 N8R2.</text>`);
  }

  opts.lanes.forEach((lane, i) => {
    const y = top + i * rowH;
    const yc = y + 36;
    const o = ORIGEM[lane.origem];
    const col = C[lane.cor];
    parts.push(`<rect x="${x0}" y="${y}" width="620" height="68" rx="8" fill="${o.fill}" stroke="${o.stroke}" ${lane.origem === "confirmar" ? 'stroke-dasharray="6 4"' : ""}/>`);
    parts.push(`<text x="${x0 + 14}" y="${y + 26}" font-size="16" font-weight="700">${esc(lane.esquerda)}</text>`);
    parts.push(`<text x="${x0 + 14}" y="${y + 48}" font-size="13">${esc(lane.esquerda2)}</text>`);
    parts.push(`<text x="${x0 + 430}" y="${y + 28}" font-size="12" fill="#555">${esc(o.nome)}</text>`);

    parts.push(`<rect x="${xPlug}" y="${y}" width="440" height="68" rx="8" fill="#f4f6f7" stroke="#2c3e50"/>`);
    parts.push(`<text x="${xPlug + 14}" y="${y + 28}" font-size="16" font-weight="700">${esc(lane.plugue)}</text>`);
    parts.push(`<text x="${xPlug + 14}" y="${y + 50}" font-size="13">${esc(lane.plugue2)}</text>`);

    parts.push(`<rect x="${xMid}" y="${y}" width="620" height="68" rx="8" fill="#eaf3fb" stroke="#1a5276"/>`);
    parts.push(`<text x="${xMid + 14}" y="${y + 28}" font-size="15" font-weight="700">${esc(lane.meio)}</text>`);
    parts.push(`<text x="${xMid + 14}" y="${y + 50}" font-size="13">${esc(lane.meio2)}</text>`);

    parts.push(`<rect x="${xRight + 8}" y="${y}" width="820" height="68" rx="8" fill="#ffffff" stroke="#145a32"/>`);
    parts.push(`<text x="${xRight + 22}" y="${y + 28}" font-size="16" font-weight="700">${esc(lane.direita)}</text>`);
    parts.push(`<text x="${xRight + 22}" y="${y + 50}" font-size="13">${esc(lane.direita2)}</text>`);

    const xA = x0 + 16;
    const xB = xRight + 800;
    const yWire = y + 64;
    parts.push(`<path d="M ${xA} ${yWire} H ${xB}" fill="none" stroke="${col}" stroke-width="6" stroke-linecap="square"/>`);
    parts.push(`<circle cx="${xA}" cy="${yWire}" r="6" fill="${col}"/>`);
    parts.push(`<circle cx="${xB}" cy="${yWire}" r="6" fill="${col}"/>`);
    parts.push(`<text x="${xPlug + 300}" y="${y + 24}" font-size="14" font-weight="700" fill="${col}">${esc(lane.pontaE)}</text>`);
    parts.push(`<text x="${xRight + 560}" y="${y + 24}" font-size="14" font-weight="700" fill="${col}">${esc(lane.pontaD)}</text>`);
  });

  parts.push(`</svg>`);
  writeFileSync(join(dir, opts.file), parts.join("\n"));
  console.log(opts.file, opts.lanes.length, h);
}

const entradas = [
  ["sinal", "carro", "CKP Hall, 3 fios", "sinal, fio BLU no manual", "Plugue A, pino A7", "conector 3P do sensor, pino 2", "Pull-up 3,3 V, série e clamp", "não reusa o pull-up de 5 V da Honda", "GPIO 7, entrada digital", "ESP32-S3 DevKitC-1 N8R2", "A7", "GPIO 7"],
  ["sinal", "carro", "CMP / TDC Hall, 3 fios", "sinal, fio GRN no manual", "Plugue A, pino A26", "conector 3P do sensor, pino 1", "Pull-up 3,3 V, série e clamp", "mesmo tratamento do CKP", "GPIO 8, entrada digital", "ESP32-S3 DevKitC-1 N8R2", "A26", "GPIO 8"],
  ["sinal", "carro", "MAP 0–5 V", "sinal RED/GRN no manual", "Plugue A, pino A19", "tabela L15A6, conector A", "Divisor + proteção, teto ~2,8 V", "ADC1, preciso só até ~2,9 V", "GPIO 1, ADC1", "máx. ~2,8 V no pino", "A19", "GPIO 1"],
  ["sinal", "carro", "TPS 0–5 V", "sinal RED/BLK no manual", "Plugue A, pino A15", "tabela L15A6, conector A", "Divisor + proteção, teto ~2,8 V", "acelerador a cabo, sem ETCS", "GPIO 2, ADC1", "máx. ~2,8 V no pino", "A15", "GPIO 2"],
  ["sinal", "carro", "CLT, termistor 2 fios", "manual chama de ECT", "Plugue B, pino B8", "fio RED/WHT no manual", "Pull-up 3,3 V + proteção", "sem segundo divisor, teto ~2,8 V", "GPIO 4, ADC1", "nome no desenho: CLT", "B8", "GPIO 4"],
  ["sinal", "carro", "IAT, termistor 2 fios", "sinal RED/YEL no manual", "Plugue B, pino B17", "tabela L15A6, conector B", "Pull-up 3,3 V + proteção", "sem segundo divisor, teto ~2,8 V", "GPIO 5, ADC1", "mesmo tratamento do CLT", "B17", "GPIO 5"],
  ["sinal", "nossa", "Wideband RT LSU 4.9", "kit nosso, fora do plugue", "Não passa no plugue Honda", "controlador entrega 0–5 V", "Divisor + proteção, teto ~2,8 V", "leitura, não aprende o mapa", "GPIO 6, ADC1", "máx. ~2,8 V no pino", "sem pino Honda", "GPIO 6"],
];

const saidas = [
  ["pulso", "confirmar", "GPIO 9, saída crítica", "pull-down 10 kΩ no gate", "MOSFET low-side IRLZ44N", "12 V do bico vem do relé 1", "Plugue B, pino B5", "INJ1, fio BRN no manual", "Bico 1", "alta impedância, ohms a medir", "GPIO 9", "B5"],
  ["pulso", "confirmar", "GPIO 10, saída crítica", "pull-down 10 kΩ no gate", "MOSFET low-side", "não é relé pulsando bico", "Plugue B, pino B4", "INJ2, fio RED no manual", "Bico 2", "ordem de ignição não muda o bico", "GPIO 10", "B4"],
  ["pulso", "confirmar", "GPIO 11, saída crítica", "pull-down 10 kΩ no gate", "MOSFET low-side", "lista: IRLZ44N", "Plugue B, pino B3", "INJ3, fio BLU no manual", "Bico 3", "do manual, a confirmar no carro", "GPIO 11", "B3"],
  ["pulso", "confirmar", "GPIO 12, saída crítica", "pull-down 10 kΩ no gate", "MOSFET low-side", "sem pull-down o boot pode disparar", "Plugue B, pino B2", "INJ4, fio YEL no manual", "Bico 4", "do manual, a confirmar no carro", "GPIO 12", "B2"],
  ["pulso", "confirmar", "GPIO 13, saída crítica", "pull-down 10 kΩ na entrada", "74HCT244 sobe para 5 V", "sem IGBT", "Plugue A, pino A30", "IGPLS1, fio WHT", "Bobina 1, pino 1 do ignitor", "12 V: fusível 24. Massa: G101", "GPIO 13", "A30"],
  ["pulso", "confirmar", "GPIO 14, saída crítica", "pull-down 10 kΩ na entrada", "74HCT244 sobe para 5 V", "ignitor na bobina, a contar fios", "Plugue A, pino A29", "IGPLS2, fio WHT/GRN", "Bobina 2", "ordem 1-3-4-2", "GPIO 14", "A29"],
  ["pulso", "confirmar", "GPIO 21, saída crítica", "pull-down 10 kΩ na entrada", "74HCT244 sobe para 5 V", "não é o GPIO 35/36/37", "Plugue A, pino A28", "IGPLS3, fio WHT/BLK", "Bobina 3", "do manual, a confirmar no carro", "GPIO 21", "A28"],
  ["pulso", "confirmar", "GPIO 47, saída crítica", "pull-down 10 kΩ na entrada", "74HCT244 sobe para 5 V", "não usar o LED 48", "Plugue A, pino A27", "IGPLS4, fio WHT/BLU", "Bobina 4", "do manual, a confirmar no carro", "GPIO 47", "A27"],
  ["pulso", "confirmar", "GPIO 38, /OE do 74HCT244", "pull-up 10 kΩ para 5 V", "Chave geral das 4 bobinas", "bobinas desligadas no boot", "Não passa no plugue Honda", "fica dentro da caixa", "Pino /OE do 74HCT244", "conferir se o 38 é o LED na v1.1", "GPIO 38", "/OE"],
  ["pulso", "confirmar", "GPIO 15, PWM", "pull-down 10 kΩ no gate", "MOSFET low-side", "12 V da IACV vem do relé 1", "Plugue A, pino A12", "IACV, frequência a medir", "IACV de 3 fios", "do manual, a confirmar no carro", "GPIO 15", "A12"],
  ["pulso", "carro", "GPIO 40, saída lenta", "pull-down 10 kΩ no gate", "MOSFET aterra o comando", "relé da ventoinha já existe", "Plugue B, pino B6", "FANC, fio GRN", "Relé da ventoinha do carro", "obrigatória no primeiro teste", "GPIO 40", "B6"],
  ["pulso", "carro", "GPIO 17, saída lenta", "pull-down 10 kΩ no gate", "Transistor/MOSFET", "não desenhar relé extra nosso", "Plugue E, pino E10", "FPR, fio GRN/YEL", "Relé da bomba do carro", "escorva 2 s, depois só girando", "GPIO 17", "E10"],
  ["pulso", "nossa", "GPIO 18, só o VTEC", "glitch alto de 60 µs no boot", "Relé high-side DNI 0110", "pull-down 10 kΩ no comando", "Plugue B, pino B15", "VTS, fio GRN/YEL", "Solenoide VTEC, outro lado G101", "pode começar desligado", "GPIO 18", "B15"],
  ["pulso", "confirmar", "GPIO 16, pulso", "pull-down 10 kΩ no gate", "Transistor low-side", "não é o pino E25", "Plugue E, pino E26", "NEP, fio BLU", "Conta-giros C9 e EPS", "mesmo fio para os dois", "GPIO 16", "E26"],
];

const alimentacao = [
  ["v12", "carro", "Bateria 12 V", "emenda só desconectada", "Fusível 5 A + TVS + diodo", "nossa caixa, peça nossa", "Buck 12 V → 5 V", "não alimenta bico nem bobina", "DevKit S3 N8R2", "3,3 V nasce na própria placa", "bateria", "5 V / 3,3 V"],
  ["v12", "carro", "IG1 pós-chave", "fio BLK/YEL no manual", "Plugue E, pino E9", "alimenta a caixa e a base do E7", "Base do transistor do E7", "hardware, sem GPIO", "Transistor liga direto no IG1", "não passa pelo ESP", "E9", "sem GPIO"],
  ["gnd", "nossa", "Transistor do E7", "coletor/dreno aterra o relé", "Plugue E, pino E7 MRLY", "fio RED/YEL no manual", "Relé principal 1 do carro", "PGM-FI main relay 1", "Sem E7 não há IGP", "bicos, IACV, giro e bomba", "E7", "sem GPIO"],
  ["v12", "carro", "IGP 12 V, depois do relé 1", "fio YEL/BLK", "Sensor CKP, pino 1", "a caixa não gera esse 12 V", "Já está no chicote", "quando o E7 liga o relé 1", "Alimentação do Hall", "12 V nunca no GPIO 7", "sensor pino 1", "não é GPIO"],
  ["v12", "carro", "IGP 12 V, depois do relé 1", "fio YEL/BLK", "Sensor CMP, pino 3", "a caixa não gera esse 12 V", "Já está no chicote", "quando o E7 liga o relé 1", "Alimentação do Hall", "12 V nunca no GPIO 8", "sensor pino 3", "não é GPIO"],
  ["gnd", "confirmar", "G101", "fio BRN/BLK no diagrama L15A6", "Sensor CKP, pino 3", "massa do Hall", "Já está no chicote", "não passa pela S3", "Massa do CKP", "do manual, a confirmar no carro", "CKP pino 3", "G101"],
  ["gnd", "confirmar", "G101", "BRN/BLK no L15A6; BRN/YEL no DTC genérico", "Sensor CMP, pino 2", "cor da massa a confirmar", "Já está no chicote", "não passa pela S3", "Massa do CMP", "selo de cor a confirmar", "CMP pino 2", "G101"],
  ["v5", "nossa", "Regulador 5 V nosso", "o ESP não gera esses 5 V", "Plugue A, pino A21", "VCC1, fio YEL/RED", "MAP, alimentação", "diagrama agrupa A21 com o MAP", "5 V do sensor MAP", "do manual, a confirmar no carro", "A21", "VCC1"],
  ["v5", "nossa", "Regulador 5 V nosso", "o ESP não gera esses 5 V", "Plugue A, pino A20", "VCC2, fio YEL/BLU", "TPS, alimentação", "diagrama agrupa A20 com o TP", "5 V do sensor TPS", "do manual, a confirmar no carro", "A20", "VCC2"],
  ["gnd", "confirmar", "Massa SG1 da caixa", "separada de PG e LG", "Plugue A, pino A11", "SG1, fio GRN/WHT", "MAP, massa", "diagrama: A19 + A11 + A21 no MAP", "Massa do MAP", "do manual, a confirmar no carro", "A11", "SG1"],
  ["gnd", "confirmar", "Massa SG2 da caixa", "separada de PG e LG", "Plugue A, pino A10", "SG2, fio GRN/BLK", "TPS, massa", "TP é sensor de 3 fios", "Massa do TPS", "do manual, a confirmar no carro", "A10", "SG2"],
  ["gnd", "confirmar", "Segundo fio do CLT", "termistor, não é o B8", "Pino Honda não numerado", "a tabela não nomeia o retorno", "Diagrama caat23 só marca B8 no ECT", "não inventar terminal", "Massa de sensor, a confirmar", "conferir no chicote deste Fit", "sem número", "retorno CLT"],
  ["gnd", "confirmar", "Segundo fio do IAT", "GRN/BLK no agrupamento do diagrama", "Plugue A, pino A10 SG2", "mesma cor do SG2, a confirmar", "Pode ser a massa do IAT", "não está escrito 'IAT ground' na tabela", "Massa do IAT", "do manual, a confirmar no carro", "A10?", "retorno IAT"],
  ["v12", "nossa", "Régua 12 V protegida da caixa", "não usar em bico, bobina ou IACV", "Fora do plugue Honda", "peça nossa", "Controlador wideband RT", "alimentação do kit", "Kit LSU 4.9", "não comprado ainda", "régua nossa", "wideband"],
  ["gnd", "nossa", "Terra da caixa", "referência do controlador", "Fora do plugue Honda", "peça nossa", "Massa do controlador wideband", "junto da régua protegida", "Kit RT", "não vai à tela", "terra caixa", "wideband"],
  ["gnd", "confirmar", "Terra PG da caixa", "potência, separada de SG", "Plugue A, A5 PG1 e A4 PG2", "fio BLK nos dois", "Massa de potência Honda", "tabela do conector A", "PG1 e PG2", "do manual, a confirmar no carro", "A5 / A4", "PG"],
  ["gnd", "confirmar", "Terra LG da caixa", "lógica, separada de SG e PG", "Plugue A, A24 LG1 e A23 LG2", "fio BRN/YEL nos dois", "Massa de lógica Honda", "tabela do conector A", "LG1 e LG2", "do manual, a confirmar no carro", "A24 / A23", "LG"],
  ["uart", "nossa", "GPIO 41 TX, UART1", "3,3 V, calculadora", "Três fios só: TX RX GND", "nenhum 12 V nesta linha", "RX da tela Waveshare", "board.h Sunton diz GPIO 18", "A confirmar na Waveshare", "não é o pino do carro", "GPIO 41", "tela RX"],
  ["uart", "nossa", "GPIO 42 RX, UART1", "3,3 V, calculadora", "Três fios só", "20 mensagens/s", "TX da tela Waveshare", "board.h Sunton diz GPIO 17", "A confirmar na Waveshare", "LCD e touch não saem no chicote", "GPIO 42", "tela TX"],
  ["gnd", "nossa", "GND da calculadora", "terceiro fio da UART", "Sem sensor, bico ou bobina", "sem 12 V na tela", "GND da tela Waveshare", "ESP32-S3-Touch-LCD-4.3", "IHM, escolhida, não comprada", "Celso confirma o LVGL", "GND", "GND tela"],
  ["v5", "nossa", "USB do notebook", "só grava e vê dados", "Não é calibrador", "sem Wi-Fi e sem página web", "USB do DevKit S3 N8R2", "calculadora do motor", "Não simula o carro", "12 V vêm da bateria, não do USB", "USB", "DevKit"],
  ["v5", "nossa", "USB do notebook", "só grava e vê dados", "Não é calibrador", "porta OBD não comanda", "USB da tela Waveshare", "IHM", "Nenhum fio de sensor aqui", "nenhum fio de bico ou bobina", "USB", "tela"],
];

function rows(list) {
  return list.map((r) => ({
    cor: r[0],
    origem: r[1],
    esquerda: r[2],
    esquerda2: r[3],
    plugue: r[4],
    plugue2: r[5],
    meio: r[6],
    meio2: r[7],
    direita: r[8],
    direita2: r[9],
    pontaE: r[10],
    pontaD: r[11],
  }));
}

sheet({
  file: "carro.svg",
  mostrarPlaca: true,
  placaNaDireita: true,
  title: "Carro, prancha 1 — entradas, fio a fio",
  subtitle: "Siga a linha colorida da esquerda para a direita. Cada faixa é uma ligação. Pino Honda no meio, GPIO da S3 N8R2 na ponta direita.",
  leftTitle: "Motor e sensores",
  plugTitle: "Chicote e plugues A 31, B 24, E 31",
  midTitle: "Nossa caixa — condicionamento",
  rightTitle: "Nossa caixa — ESP32-S3 DevKitC-1 N8R2",
  lanes: rows(entradas),
});

sheet({
  file: "carro-saidas.svg",
  mostrarPlaca: true,
  placaNaDireita: false,
  title: "Carro, prancha 2 — saídas, fio a fio",
  subtitle: "A linha sai do GPIO, atravessa o driver com pull-down de 10 kΩ, o pino Honda e chega na peça.",
  leftTitle: "ESP32-S3 DevKitC-1 N8R2",
  plugTitle: "Driver na nossa caixa",
  midTitle: "Plugue Honda no caminho",
  rightTitle: "Peça no motor ou relé do carro",
  lanes: rows(saidas),
});

sheet({
  file: "carro-alimentacao.svg",
  mostrarPlaca: false,
  placaNaDireita: false,
  title: "Carro, prancha 3 — alimentação, terras e UART",
  subtitle: "E7 não tem GPIO: o transistor liga no IG1. A wideband não passa no plugue. A tela só recebe UART e USB.",
  leftTitle: "Origem",
  plugTitle: "Pino ou peça no meio",
  midTitle: "Para onde segue",
  rightTitle: "Destino",
  lanes: rows(alimentacao),
});

const mesa = [
  ["sinal", "nossa", "Segundo S3 N8R2, reserva", "simula a roda 12+1", "Pulso 3,3 V, nunca 12 V", "não é 60-2 nem medição do Fit", "Condicionamento do CKP, ou direto", "padrão de firmware, fácil de trocar", "GPIO 7 da calculadora", "mesmo pino do CKP do carro", "pulso 3,3 V", "GPIO 7"],
  ["sinal", "nossa", "Segundo pulso, opcional", "proposto, não é exigência da mesa", "Comando simulado", "pode ficar desligado", "Mesmo cuidado do CMP", "nunca 12 V", "GPIO 8 da calculadora", "marcado como proposto", "opcional", "GPIO 8"],
  ["sinal", "nossa", "Pot 10 kΩ MAP", "pontas em 3,3 V e GND", "Não é o sensor do Fit", "faixa antiga 150–3150 mV não é alvo", "Limitar a ~2,8 V", "ADC preciso só até ~2,9 V", "GPIO 1", "ADC1", "pot MAP", "GPIO 1"],
  ["sinal", "nossa", "Pot 10 kΩ TPS", "pontas em 3,3 V e GND", "Não é o sensor do Fit", "sem plugue Honda na mesa", "Limitar a ~2,8 V", "não usar a faixa do pot antigo", "GPIO 2", "ADC1", "pot TPS", "GPIO 2"],
  ["sinal", "nossa", "Pot 10 kΩ temperatura", "no lugar do CLT", "Não é o sensor do Fit", "sem plugue Honda na mesa", "Limitar a ~2,8 V", "nome do canal: CLT", "GPIO 4", "ADC1", "pot CLT", "GPIO 4"],
  ["pulso", "nossa", "GPIO 9", "pull-down 10 kΩ no gate", "MOSFET ou TIP122 de teste", "1 TIP122 que já existe não é o driver final", "Resistor + lâmpada ou LED", "lâmpada antes do bico de verdade", "Lâmpada bico 1", "não é o bico do Fit", "GPIO 9", "lâmpada 1"],
  ["pulso", "nossa", "GPIO 10", "pull-down 10 kΩ no gate", "Driver de teste", "IRLZ44N é o alvo, não o TIP122", "Resistor + lâmpada ou LED", "lâmpada antes do bico", "Lâmpada bico 2", "", "GPIO 10", "lâmpada 2"],
  ["pulso", "nossa", "GPIO 11", "pull-down 10 kΩ no gate", "Driver de teste", "", "Resistor + lâmpada ou LED", "", "Lâmpada bico 3", "", "GPIO 11", "lâmpada 3"],
  ["pulso", "nossa", "GPIO 12", "pull-down 10 kΩ no gate", "Driver de teste", "", "Resistor + lâmpada ou LED", "", "Lâmpada bico 4", "", "GPIO 12", "lâmpada 4"],
  ["pulso", "nossa", "GPIO 13", "pull-down 10 kΩ na entrada", "74HCT244, ou lâmpada direta em teste", "o buffer é o alvo do carro", "Resistor + lâmpada ou LED", "lâmpada antes da bobina", "Lâmpada bobina 1", "", "GPIO 13", "lâmpada 5"],
  ["pulso", "nossa", "GPIO 14", "pull-down 10 kΩ", "Driver de teste", "", "Resistor + lâmpada ou LED", "", "Lâmpada bobina 2", "", "GPIO 14", "lâmpada 6"],
  ["pulso", "nossa", "GPIO 21", "pull-down 10 kΩ", "Driver de teste", "", "Resistor + lâmpada ou LED", "", "Lâmpada bobina 3", "", "GPIO 21", "lâmpada 7"],
  ["pulso", "nossa", "GPIO 47", "pull-down 10 kΩ", "Driver de teste", "não usar o LED 48; o 38 é o /OE", "Resistor + lâmpada ou LED", "", "Lâmpada bobina 4", "", "GPIO 47", "lâmpada 8"],
  ["uart", "nossa", "GPIO 41 TX", "3,3 V", "Três fios", "igual ao carro", "RX da Waveshare", "GPIO 18 no board.h, a confirmar", "Tela ou simulador LVGL", "se a tela ainda não estiver na mesa", "GPIO 41", "tela RX"],
  ["uart", "nossa", "GPIO 42 RX", "3,3 V", "20 mensagens/s", "", "TX da Waveshare", "GPIO 17 no board.h, a confirmar", "Tela ou simulador LVGL", "", "GPIO 42", "tela TX"],
  ["gnd", "nossa", "GND calculadora", "terceiro fio", "Sem 12 V", "sem fio de lâmpada na tela", "GND da tela", "", "Waveshare ou simulador", "", "GND", "GND"],
  ["v5", "nossa", "USB notebook", "não simula o carro", "Grava e vê dados", "não é calibrador", "USB da calculadora S3 N8R2", "", "DevKit do motor", "", "USB", "calculadora"],
  ["v5", "nossa", "USB notebook", "não simula o carro", "Grava e vê dados", "", "USB da tela", "", "Waveshare", "", "USB", "tela"],
  ["v12", "carro", "Fonte 12 V de bancada ou bateria", "USB não substitui", "Régua da mesa", "fusível antes", "Alimenta a régua, não o GPIO", "12 V nunca no pino", "Mesa", "o firmware ainda não acende estas lâmpadas", "12 V", "régua"],
];

sheet({
  file: "mesa.svg",
  mostrarPlaca: true,
  placaNaDireita: true,
  title: "Mesa — fio a fio, mesmos GPIOs da S3 N8R2",
  subtitle: "Sem plugue Honda. O segundo DevKit é a reserva e só gera a roda 12+1. O firmware motor-bench ainda lê pots nos GPIO 35, 33, 32 e 34 e não acende lâmpada.",
  leftTitle: "Origem na mesa",
  plugTitle: "Meio do fio",
  midTitle: "Condicionamento ou driver",
  rightTitle: "ESP32-S3 DevKitC-1 N8R2 calculadora, ou a peça",
  lanes: rows(mesa),
});
