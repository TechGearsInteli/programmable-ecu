---
title: Fatos do projeto
slug: /fatos
sidebar_position: 9
---

<div style={{textAlign: 'justify'}}>

# Fatos do projeto ECU TechGears (decisões datadas, compras, medições)

Observação: o plano foi refeito em 16/11/2026 nos cards do GitHub Project da TechGears, que ainda não foram lidos; estes fatos podem estar defasados. Fonte: resumo-contexto.md (26/11/2026) e conversas até 25/11/2026 08:09 (horário de Brasília). Não inventar o que não estiver nessas fontes.

## Decisões

- 24/9 a 29/10/2026: duas placas (ESP32 do motor, sem tela; ESP32-S3 ~4,3" touch capacitivo só de interface, ligados por UART). Nenhum fio de sensor, bico ou bobina vai ao S3. Nextion fica de fora. STM32 no motor só se o teste de capacidade do ESP reprovar. Firmware é da TechGears; Speeduino e FuelTech entram como referência, não como firmware a copiar, e não se compra placa Speeduino para ser o cérebro.
- 24/9 a 29/10/2026: ligação no Fit pelo plugue da Honda — a original sai e a nossa caixa entra no mesmo conector (o lado colado na caixinha Honda; a foto decide, não o título “fêmea/macho” da loja). Não se corta o chicote até cada sensor. Fallback: chave desligada, nossa caixa sai, Honda volta no plugue.
- 27/10/2026: sem fase obrigatória de só escutar (piggyback) no carro. Mesa primeiro, até o firmware acompanhar o giro, calcular certo e piscar a lâmpada no tempo; no veículo a nossa ECU assume.
- 24/9 a 29/10/2026: o mapa (tabelas de combustível e ignição) mora no ESP do motor; a S3 mostra e, depois, edita. Sem site/API no chip do motor. Programa de PC tipo FTManager fica para depois.
- 24/9 a 29/10/2026: ESP manda 3,3 V; bico usa MOSFET que liga com 3,3 V no gate. Relé só para o que liga e fica ligado (bomba; ventoinha se for o caso). Relé não pulsa injetor nem vela. Na mesa, lâmpada antes de bico de verdade. PCB própria / EasyEDA não são esta etapa.
- 24/9 a 29/10/2026: não emulamos a rede Honda nem o imobilizador. Ponteiro do painel pode zerar. Se a chave cortar a partida, o mapa não resolve.
- 28–29/10/2026: standalone (estilo FuelTech) escolhido; nada de Hondata nem piggyback. Flash da Honda é a menos geral e a mais difícil. Piggyback não entrega o remap de verdade (a original continua no comando e a sonda desfaz o ajuste).
- 29/10/2026: issues 1.4 a 1.10 reescritas para bater com o recorte e publicadas. Em 11/11/2026, #179–#191 foram ligadas às histórias-pai. O quadro DevGears permanece manual (o token não edita Projects).
- 4/11/2026: o componente gravado TIP122 que o Eduardo já tem é Darlington NPN, não MOSFET. Serve para teste de bancada com lâmpada; não é o driver final do bico do Fit.
- 4–25/11/2026: compras ficam com o Eduardo, não com o Lucas. Placa Speeduino de potência saiu da compra às cegas (é 5 V / Arduino, e a saída de bobina pode ser a errada). Pode voltar só se a versão bater com a bobina do Fit e houver adaptador 3,3 V → 5 V. Quatro MOSFETs soltos, sozinhos, não fazem o carro pegar.
- 4–25/11/2026: carro de integração é o Honda Fit 1.5 EX Manual 2006 (1ª geração, 16V, VTEC, uma bobina por cilindro; não é o 1.4 i-DSI de 8 bobinas). Como é manual, tirar a central não para o câmbio. O Gol G3 AP 1.6 2003 fica só como referência; o chicote dele não se corta. (Uma fala anterior, “Fit 2009 1.6”, era sem o carro à frente e foi substituída por esta.)
- 4–25/11/2026: VTEC é saída liga-desliga (solenoide de 12 V). No começo fica desligada de propósito; o motor pega e anda, só perde força em alta.
- 25/11/2026: o pino do ESP aguenta no máximo 3,3 V (certeza). MAP e TPS neste Fit saem 0–5 V: pedem divisor e proteção contra pico. Temperaturas do ar e do líquido são resistivas: proteção sim, segundo divisor não. Giro e fase: o fio cru não entra no ESP; o circuito ainda não é certeza (2 fios → em geral indutivo/condicionador; 3 fios → em geral Hall/divisor e proteção).
- Demo visual (ESP32 + TFT 3,5" ILI9486, motor simulado) ficou fora do produto. Eduardo autorizou fechar o PR #178. O firmware do desenho antigo (PR #177: tela no ESP do motor, lambda em malha fechada) pode ser rejeitado; a branch fica só como referência.

## Quem faz o quê

Confirmado por Eduardo na conversa de 4–25/11/2026 (o resumo data a divisão em 11/11/2026):

- Eduardo (`tottithome`): o carro (foto dos plugues, pinos, cabo até a nossa caixa) e todas as compras, inclusive o estágio de potência.
- Lucas (`Ludelll`; não é o `LucasBO7`): o protótipo na mesa e o programa do motor. Entrou no repositório no meio da conversa de novembro.
- Celso (`celsick`): a tela no computador (simulador LVGL, 1.7) e, por pedido do Eduardo, também o remap (1.6).

## Pendências

**Decisões em aberto / lista de compras ainda em discussão (tópico 10)**

- Condicionador de virabrequim e de comando: só depois de contar os fios.
- Quatro drivers de bico: só depois dos ohms (perto de 12 Ω serve MOSFET 3,3 V; perto de 2–3 Ω pede outro driver).
- Quatro drivers de bobina: 3 ou 4 fios = bobina com módulo (pulso de 5 V); 2 fios = outro driver, fora desta leva. Saída e compra das bobinas ainda não tinham card próprio (o #129 pede registrar se a peça dos bicos também liga a bobina).
- (30/11/2026) Tela S3: 3 opções foram para `lista-compras-final.md` (escolher 1). Sugerida: Waveshare ESP32-S3-Touch-LCD-4.3 na Amazon BR, R$ 578,15, https://www.amazon.com.br/dp/B0CNCRZWVB. O Celso confirma a compatibilidade com o simulador LVGL.
- Relé da bomba, fusível, regulador 12 V e saída do VTEC: tipo já definido; anúncio/SKU em geral ainda não. Fonte de 12 V de carro (USB/bancada não serve no cofre).
- Sonda banda larga com controlador: em 30/11/2026 o Eduardo escolheu o [kit RT Performance LSU 4.9 com chicote 2 m](https://rtaltaperformance.com.br/produto/wideband-4-9-rt-performance-c-chicote-2m-lsu-4-9/), R$ 1.035. ByRocha + Bosch avulsa saíram. A pistola de ponto continua na lista; ainda falta conferir o que o Inteli empresta e instalar (rosca no escape).
- Ventoinha: chegou a entrar na lista e depois saiu porque não estava no card de ninguém. Em Honda dessa época a central muitas vezes liga a ventoinha; se o fio existir na pinagem e a gente não assumir, o motor pode ferver parado. Incerto até a pinagem.
- Válvula de marcha lenta: entra se o acelerador for a cabo (muito provável neste Fit; confirma olhando o pedal).

**Dados que faltam do carro / da liga**

- Foto do conector colado na ECU Honda, etiqueta (código) e pinagem.
- Ohms de um bico; número de bobinas e de fios de uma; fios dos sensores de giro e de fase; desenho da roda fônica (Honda em geral não é 60-2; o gerador da mesa hoje simula 60-2; se a roda não estiver visível, anota “não vi” e não desmonta — a medição com analisador/osciloscópio, dando partida com a original no lugar, é passo posterior).
- Se é flex (campo de combustível do documento) e se há tanquinho de partida a frio comandado pela central. Muito provável que seja só gasolina, mas não medido.
- Acelerador a cabo ou eletrônico (muito provável a cabo neste ano; confirma no pedal).
- Se imobilizador, painel ou direção elétrica atrapalham na primeira partida (só se confirma no dia de ligar; não emulamos a rede Honda).
- O que o laboratório do Inteli já tem (componentes e ferramentas). Estratégia de 30/11/2026: emprestar agora o que tiver e, com o avanço do projeto, comprar os nossos. O Eduardo confere no laboratório; a lista não marca item a item.
- Autorização da liga/presidente para tirar a central do Fit (pedida na conversa de set–out; não há registro de que tenha sido dada).

**Organização e código**

- PR #177 e #178: Eduardo autorizou rejeitar o #177 e fechar o #178. Na conversa, o assistente afirmou tê-los fechado (#177 sem merge; #178 fora da main). O resumo de 26/11 ainda lista os dois como pendentes. Estado atual no GitHub: incerto (não conferido nesta leitura).
- (30/11/2026) PRs mergeados na `main` hoje (horário de Brasília): #193 (Celso, HMI/núcleo, 18:58), #194 (núcleo unificado em `src/firmware/common`, 20:19) e #197 (sensores da mesa no common, 20:52). O cálculo oficial ficou só no common. PRs #195, #196 e #198 foram fechados sem merge, absorvidos pelo #194. Não havia PR aberto no repositório nesta checagem. As issues 1.4–1.10 e as tasks #127–#191 continuam abertas no GitHub (o merge do código não as fechou). O quadro DevGears (GitHub Project) não foi lido: o conector não tem ferramenta de Projects.
- PR #192 (texto das decisões) já estava mergeado em 18/11/2026.
- O protocolo UART ficou formalizado no #193 (frame binário + linha TEL da mesa). O rascunho antigo das #187/#140 ficou superado.
- Alinhar o quadro DevGears: tirar de “Concluído” o que não foi entregue (1.4, 1.4.1, 1.4.1.1–1.4.1.4, 1.5.1.1–1.5.1.10); colocar #179–#191 no quadro. Eduardo decidiu que o quadro fica manual.
- Documentação da `main` ainda fala em calibração por interface web via Wi-Fi, o que contradiz o recorte (calibração na HMI do S3). Cai na feature 1.10 / #169.

## Compras

- Nenhuma compra do projeto registrada nas conversas até 25/11/2026. Em 29/10 ainda era “nada comprado”. Em novembro, o tópico 10 e a placa de potência continuavam sem compra. O Eduardo já tem um TIP122 para teste de bancada; não há data nem registro de que tenha sido comprado para este projeto. Incerto se a equipe já tem a tela S3.
- (30/11/2026) Lista consolidada em `lista-compras-final.md`. Nada foi comprado. Banda larga escolhida: kit RT Performance LSU 4.9 com chicote 2 m, R$ 1.035 (https://rtaltaperformance.com.br/produto/wideband-4-9-rt-performance-c-chicote-2m-lsu-4-9/). ByRocha, sonda Bosch avulsa e Wire Tech saíram como opção principal. Estratégia: pegar emprestado na Inteli o que tiver (componentes e ferramentas) e, com o avanço do projeto, comprar os nossos. Kit de terminais confirmado (1051 pçs, R$ 57,23). Relé VTEC: DNI 0110.
- (30/11/2026) Tela S3 sugerida adicionada à lista: Waveshare ESP32-S3-Touch-LCD-4.3, Amazon BR, R$ 578,15 (https://www.amazon.com.br/dp/B0CNCRZWVB). Outras duas opções (Waveshare no AliExpress e Sunton/Guition ESP32-8048S043C no AliExpress) estão na subseção, sem escolha fechada. Itens de mesa (lâmpadas/LEDs, 3 potenciômetros 10 kΩ, fio/jumpers/termo-retrátil) entraram em seção separada, sem link e sem preço. Novo total da lista com a tela recomendada, sem frete: cerca de R$ 3.168 (ferro de solda, fonte 12 V e itens da mesa ficam de fora).

## Medições do carro (Fit 1.5 EX Manual 2006)

Nada medido no carro até 25/11/2026. A ida (roteiro `.cursor/como-descobrir-no-fit.md`) é com chave desligada, sem cortar fio, sem dar partida e sem ligar a nossa caixa.

Pendentes:

- Documento: confirmar ano, motor, câmbio e combustível (já informado por Eduardo: 1.5 EX Manual 2006).
- Foto da caixa da central, da etiqueta (código) e de cada plugue, encaixado e solto. O conector a comprar é o lado colado na caixa. Encaixar de volta antes de soltar o próximo.
- Ohms de um bico (dois pinos, multímetro). Perto de 12 Ω → MOSFET 3,3 V serve; perto de 2–3 Ω → não compra esse MOSFET ainda. Muito provável alta resistência, não medido.
- Contar bobinas e os fios de uma. Muito provável 4 bobinas com módulo (3 fios); 3 ou 4 fios = pulso de 5 V; 2 fios = outro driver, fora desta leva.
- Contar os fios dos sensores de giro (virabrequim) e de fase (comando): 2 ou 3.
- Roda fônica: se estiver visível, anotar o desenho; senão, “não vi”, sem desmontar.
- Pedal: cabo de aço até a borboleta ou só fio.
- Combustível no documento e, se for flex, se há tanquinho de partida a frio.
- Com o código da etiqueta, buscar a pinagem (ventoinha, alternador, ar-condicionado, conta-giros).

## Revisão independente 26/11/2026

Revisão de fora (Grok Bot executor), a partir do manual de serviço Honda Fit/Jazz GD e de pinagens transcritas pelo rusEFI. Não é medição no carro. Não muda as decisões acima; aponta o que falta ou muda.

**Confirmado com fonte (falta conferir a versão brasileira no carro)**
- Fit EX 1.5 2006 BR: motor L15A, SOHC VTEC só na admissão, 105 cv, **só gasolina** (manual do proprietário BR e fichas técnicas). Sem tanquinho de partida a frio esperado. Acelerador a cabo: corpo de borboleta mecânico com válvula de marcha lenta (IACV) separada.
- A central do Fit manual tem **3 conectores: A (31 pinos), B (24 pinos), E (31 pinos)**. C e D são do CVT. "O conector" na lista de compras é na verdade três.
- **A central liga o relé principal 1 (PGM-FI main relay 1), pelo pino MRLY (E7).** Esse relé alimenta a própria central (IGP1/IGP2), os bicos, a IACV e o relé da bomba. Se a nossa caixa não aterrar o E7, nada recebe energia. A caixa se alimenta pelo IG1 (E9) e aterra o E7 com um transistor ligado direto ao IG1, sem depender do ESP.
- A **bomba já tem relé no carro** (PGM-FI main relay 2), comandado pelo pino FPR (E10). Não precisa comprar relé, só uma saída que aterra esse pino (escorva de 2 s ao ligar, depois só com o motor girando).
- **A ventoinha é comandada pela central** (pino FANC, B6, aterra o relé da ventoinha). Item obrigatório: sem ele, o motor ferve parado.
- **IACV**: válvula de 3 fios (12 V do relé 1, massa e sinal no A12, aterrado em PWM pela central). Sem ela, a lenta fica instável e o motor apaga frio.
- **VTEC (VTS, B15): a central manda 12 V** e o outro lado do solenoide vai à massa (pinagem do Fit 2008 EUA). Precisa de saída **high-side** (relé ou chave high-side), não de um MOSFET low-side.
- **Bobinas**: uma por cilindro, **com ignitor embutido** (Haltech L-series; pinagem GD: 1 fio da central por bobina, A27–A30). Não precisa comprar IGBT. Precisa de um buffer de 5 V (rusEFI e Speeduino usam saída de 5 V; 3,3 V pode não disparar).
- **Bicos de alta impedância, 10–13 Ω** (manual Honda). Serve MOSFET low-side de nível lógico com proteção contra o pico de desligamento (flyback/clamp).
- **Sensores de giro (CKP, A7) e de fase (TDC/CMP, A26)**: Hall de 3 fios na família L (Haltech: roda 60-2, comando com 3 dentes). Alimentados com 12 V e, ao que tudo indica, saída em coletor aberto: basta pull-up a 3,3 V, filtro e proteção, sem condicionador VR (MAX9926/LM1815). Para o L15A1 do GD é provável, não medido.
- **MAP e TPS são alimentados pela central com 5 V** (VCC1 A21, VCC2 A20) e voltam pelas massas de sensor SG1/SG2 (A11/A10). **O ESP não gera 5 V**: precisa de um regulador de 5 V limpo e dedicado aos sensores.
- **Temperaturas**: ECT (B8) e IAT (B17) são termistores de 2 fios. A central faz o pull-up. Pull-up a 3,3 V mais proteção, sem divisor (confirma a correção de 25/11).
- Massas separadas na central: PG1/PG2 (potência), LG1/LG2 (lógica), SG1/SG2 (sensores). Manter a separação na caixa.
- **Imobilizador mora dentro da central** (a unidade da chave manda um código, a central libera a injeção). Com a central original fora, o carro não fica bloqueado. Esperado: luz do imobilizador piscando, sem impedir a partida.
- **Direção elétrica (EPS)** lê a rotação pelo pino NEP da central (E26, fio azul; o E25 vinha do manual do Fit 2008 dos EUA — corrigido em 27/11/2026). Sem esse pulso, a EPS grava o DTC 22-01 e pode cortar a assistência. O mesmo fio NEP vai ao conta-giros do painel (C9), confirmado no diagrama em 27/11/2026.
- **Alternador**: com o ALTC (B18) aberto, ele carrega no modo normal (~14,5 V). Não precisa comando no começo.
- Outros pinos que podem ficar desligados no começo: sonda lambda estreita (A6) e aquecimento dela (A1), sensor de detonação (A9), EGR (B14/A13), purga do cânister (B21), A/C (ACC E18, ACS E28), MIL (E31), temperatura no painel (MTRTW E24), consumo no painel (FUP E5), K-Line.
- Valores de base Honda: lenta 750±50 rpm, avanço na lenta 8±5° APMS, corte de giro de fábrica em 6.200 rpm, bicos de ~190 cc/min, linha de combustível sem retorno (pressão fixa).

**O que muda na lista de compras**
- Sai: o relé da bomba (o carro já tem; fica só uma saída low-side), os 4 drivers/IGBT de bobina (vira buffer de 5 V) e, se a ida ao carro confirmar Hall de 3 fios, o condicionador VR.
- Entra: aterramento do relé principal (E7) por hardware, regulador de 5 V para os sensores, saída da ventoinha, saída da IACV (PWM low-side), saída VTEC high-side, saída NEP (EPS e conta-giros), proteção de entrada (TVS contra load dump, proteção contra inversão de bateria, buck automotivo), sonda wideband com controlador (calibração), pistola de ponto, os 3 conectores (A/B/E). Para os conectores, o caminho prático é uma central Fit GD de sucata.

**Riscos principais**
1. Saída de ignição ou de bico ligada no boot ou travada: pinos de strapping do ESP32 (0, 2, 5, 12, 15), pinos sem pull-down. Bobina com dwell infinito esquenta e pode queimar. Bico aberto direto lava o cilindro de gasolina.
2. Mistura pobre sem wideband: risco de furar pistão.
3. Superaquecimento por falta de ventoinha.
4. Pico de 12 V/load dump ou inversão de bateria queimando o ESP.
5. Assistência da direção cortada sem NEP.

**Só a ida ao carro confirma**: código da etiqueta e foto dos 3 plugues (pinagem da versão BR), 3 fios no CKP/CMP, 3 fios por bobina, 10–13 Ω no bico, 3 fios na IACV, interruptor de pressão de óleo do VTEC (existe ou não), quantas sondas lambda, EGR presente ou não, combustível no documento.

Fontes: hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html ; github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout ; github.com/rusefi/rusefi/wiki/2008-Honda-Fit-1.5L-ECM-pinout ; tunedbyshawn.com/pages/haltech-kb/l-engine ; hondafitjazz.com/manual3/en/html_en/000000000001278.html ; hondafitjazz.com/manual/a00/html/ew/saa3eewk72100081143faat00.html ; lemon-manuals.la (EPS DTC 22-01, Fit 2007) ; jdmfsm.info (Immobilizer System Description KH) ; partinstall.com/file/general/Honda%20Dual%20Mode.pdf ; wiki.rusefi.com/FAQ-Ignition/ ; docs.espressif.com (esptool boot-mode-selection) ; fichacompleta.com.br/carros/honda/fit-ex-1-5-2006 ; honda.com.br (manual do proprietário Fit 2005).

## NEP / pulso de rotação (27/11/2026)

**Pino: E26, nome NEP (ENGINE SPEED PULSE), fio azul (BLU).** Fonte: manual Honda do Fit/Jazz GD (L15A1 e L15A6, que tem o mesmo conector A/B/E do nosso), tabela do conector E: "26 BLU NEP: Outputs engine speed pulse / With engine running: pulses". O E25 é outra coisa: VSSOUT (saída de velocidade, BLU/YEL, vai pro velocímetro). O suplemento L15A 5MT do Jazz 2003 traz a mesma coisa (E26 NEP BLU, E25 VSSOUT para o velocímetro). E o diagnóstico da EPS no próprio manual GD (DTC 22/23) manda jampear o **E26** à massa.
- **Por que aparece E25:** vem do Fit 2007/2008 dos EUA (L15A7, acelerador eletrônico, painel por CAN). Na central desse carro os dois pinos são trocados: E25 = NEP (GRN/ORN) e E26 = VSS OUT. É outra central. O "DTC 22-01 cita E25" saiu do lemon-manuals do Fit 2007 EUA. Para o Fit BR 2006 com acelerador a cabo e conectores A/B/E, vale o **E26**. A confirmação no carro é achar o fio azul no E26 (veja abaixo).

**Conta-giros: mesmo fio, confirmado no diagrama Honda (sem "provavelmente").**
- Diagrama dos instrumentos do GD: a central (ECM/PCM) manda um fio BLU que se divide em dois. Um ramo vai ao **pino C9 do painel (gauge assembly)**, no circuito do tacômetro. O outro vai ao **TEST TACHOMETER CONNECTOR** (um conector solto de teste no chicote, pra ligar um conta-giros de oficina).
- Diagrama da EPS do GD: o **terminal 26 da ECM/PCM** (fio BLU) vai ao TACHOMETER do painel e à EPS (NEP, pino 5 do conector B 14P), tudo no mesmo fio.
- O fluxograma do DTC 22 da EPS confirma do jeito prático. Primeiro passo: "o conta-giros funciona?". Mais adiante: se tem curto à massa no fio NEP, desliga o conector 30P do painel e mede de novo, porque o painel está no mesmo fio.
- O painel do GD **não usa CAN pra rotação**. O "painel por F-CAN" é do Fit 2ª geração (GE) e do Fit 2008 EUA. No GD, o painel recebe por fio da central: NEP (E26 → C9), consumo FUP (E5 → C13) e temperatura MTRTW (E24 → C11).
- O Fit 2006 BR tem conta-giros: a matéria da Tribuna PR (26/01/2006), sobre a linha LX/LXL/EX, cita "tacômetro, velocímetro e indicador de nível de combustível" no painel da LX, a versão de entrada. No EX (topo) é só olhar o painel.

**Como é o sinal**
- **Saída da central:** transistor NPN em coletor aberto, com resistor de pull-up desenhado dentro da central (diagrama da EPS). Ou seja, a central só aterra o fio, que é o mesmo tipo de saída dos relés.
- **Entrada da EPS:** diodo, resistor de pull-up para 12 V e resistor em série (diagrama). A tabela da EPS dá "NEP, start the engine: about 0 V – battery voltage", e o DTC 22 pede "0 V a tensão de bateria" no pino 5 do conector B.
- **Forma:** onda quadrada de 0 V a ~12 V (tensão de bateria).
- **Pulsos por volta: o manual do GD não imprime.** O padrão Honda de 4 cilindros é 2 pulsos por volta (hondabase), o que daria 25 Hz em 750 rpm. Falta medir.
- **Para a nossa caixa:** uma saída low-side (transistor que aterra) no E26, igual às dos relés. Não é divisor nem proteção de entrada. Deixar no projeto um lugar para um pull-up de 12 V opcional, porque não sabemos se a entrada do painel tem pull-up próprio (a da EPS tem).

**Como confirmar no carro (sem cortar fio)**
1. Com a central original ligada e o motor em lenta, meça no fio BLU do **test tachometer connector**, ou atrás do pino E26 com ponta fina sem furar o fio, contra a massa. Use o multímetro em **Hz**: com 2 pulsos por volta, 750 rpm dá ~25 Hz, e 3.000 rpm dá ~100 Hz. Em volts DC, deve aparecer algo entre 0 e 12 V, perto da metade. Isso fecha os pulsos por volta.
2. Com a bateria desconectada e o conector E fora da central: confira se a cavidade 26 tem fio **azul liso**. Meça continuidade entre o E26 do chicote e o pino C9 do painel, e entre o E26 e o pino 5 do conector B (14P) da EPS. Isso fecha o pino BR e o "mesmo fio".
3. Um teste simples sem ferramenta: o DTC 22 da Honda começa por "o conta-giros funciona?". Se o ponteiro anda com a central original, o NEP está vivo.
- Ainda não achei a posição física do test tachometer connector no GD. O diagrama mostra que ele existe, mas não onde fica.

Fontes:
- Manual GD, conector E: https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html
- Suplemento L15A 5MT: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2003/Jazz-Fit%20Service%20Manual%202003/site/d/saa3eewa20300024601caat10.html
- Diagrama dos instrumentos GD: https://www.hondafitjazz.com/manual/A00/HTML/K0/SAA2EK0J22100000000EAAT00.HTML (imagem + rótulos baixados em /workspace/ecu/raw/nep/D90_left.png)
- Diagrama da EPS GD: https://www.jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa4eqbf18100000000eaat00.html (rotulado em /workspace/ecu/raw/nep/eps_l.png e eps_r.png)
- Pinos da EPS GD: https://www.hondafitjazz.com/manual/A00/HTML/21/SAA2E21F18100000000CAAT00.HTML
- DTC 22/23 da EPS GD: https://www.hondafitjazz.com/manual/A00/HTML/K0/SAA2EK0K72200081220FAAT00.HTML
- Fit 2008 EUA (E25 = NEP): https://github.com/rusefi/rusefi/wiki/2008-Honda-Fit-1.5L-ECM-pinout
- Jazz GD no rusEFI (E25 = velocímetro): https://github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout
- Tacômetro no Fit 2006 BR: https://www.tribunapr.com.br/noticias/automoveis/honda-fit-2006-e-pratico-e-moderno/
- 2 pulsos por volta (genérico Honda): https://www.hondabase.com/cars/sensors/rpm

## Visualização do giro (27/11/2026)
- Decisão do Eduardo: por enquanto o giro (rpm) fica só na visualização (parte do Celso, que o Eduardo vai corrigir). O NEP pro painel/direção continua sendo necessário no carro, mas não é o foco agora.
- Tela ESP32-S3 touch: modelo exato ainda não confirmado e ainda não temos ela física; por enquanto a visualização roda na tela do notebook.

## Mensagem ao vivo ESP do motor -> tela (28/11/2026)
- Decisão do Eduardo: na fase de mesa, formato texto (linha TEL). Ao sair da mesa (indo pro carro), migrar para binário.
- Regra: qualquer formato precisa ter como comprovar e testar (ex.: no binário, ferramenta que decodifica e mostra os valores legíveis, e checagem de integridade no pacote).
- Ainda abertos: campos (bateria, temperatura do ar, bomba?) e taxa (10 ou 20 por segundo).
- 28/11/2026: Eduardo decidiu incluir 3 campos na mensagem ao vivo: tensão da bateria, temperatura do ar e estado da bomba (ligada/desligada). Falta decidir a taxa (10 ou 20 por segundo).
- 28/11/2026: Eduardo fechou a taxa em 20 mensagens por segundo. A tela redesenha só o que muda, usa o último valor e faz o ponteiro deslizar; mostra mensagens/s e quadros/s pra comprovar quando tiver a placa.
- Formato final (fase de mesa): `TEL,<rpm>,<pw_ms>,<adv_deg>,<load_pct>,<clt_c>,<sync>,<bat_v>,<iat_c>,<bomba>` a 20/s. Ex.: `TEL,850,2.40,10.0,18.5,85,1,13.9,32,1`

## Conta-giros do painel de fábrica (28/11/2026)
- Lido em foto de anúncio "Painel Instrumentos Honda Fit 2004 2005 2006 2007 2008" (Só Honda Auto Peças), enviada pelo Eduardo; painel de câmbio manual (relógio direito é só combustível, sem PRND). Imagem: raw/painel/sohonda_tach.png.
- Escala x1000 rpm, marcas a cada 500 rpm. Faixa vermelha começa em 6.000 rpm. A escala vai um pouco além do 7, terminando em ~7.500 rpm (última marca depois do 7; leitura em foto, não manual).
- Decisão (27/11): a barra da tela copia esse painel.

## Bomba de combustível (28/11/2026)
- Central comanda o relé original da bomba via TIP122 ou MOSFET logic-level, com diodo de roda-livre (1N4007) na bobina do relé se não for interno.
- Firmware: prime de 2 s ao virar a chave, ligada com motor girando, desliga quando o motor para.

## Bobinas (28/11/2026)
- Plano: bobina com ignitor interno (3 fios), comandada por pulso 5 V via conversor de nível 3,3 para 5 V. A confirmar: número de fios no plugue da bobina (to-do 5).
- (28/11/2026) Ainda não há hardware montado; regulador entra na lista de compra: buck automotivo com entrada >=40 V (ex.: LM2596HV, 60 V), junto com TVS SMBJ24A.

## Bobinas - pesquisa (28/11/2026)

Pesquisa em manuais Honda GD, pinagens, catálogos de peça e docs de ECU standalone. Não é medição no carro. Vale para o Fit EX 1.5 Manual 2006 BR (motor L15A 16V VTEC, 105 cv, só gasolina — ficha técnica). Não vale para o Fit 1.4 i-DSI (8 velas/8 bobinas).

**Motor e quantidade de bobinas**
- Ficha do Fit EX 1.5 2006 BR: código L15A, 4 cilindros, 4 válvulas por cilindro (16V), comando único, variação do comando na admissão (VTEC), 105 cv, gasolina. Fonte: https://www.fichacompleta.com.br/carros/honda/fit-ex-1-5-2006
- Esse motor é o da família L15A1/L15A6 VTEC dos manuais Fit/Jazz GD: 4 bobinas de ignição, uma por cilindro (coil-on-plug), cada uma com ICM desenhado dentro e um fio IGPLS da central. Não é o i-DSI (2 velas por cilindro, 8 bobinas dianteira+traseira). Fontes: diagrama da central L15A1 (IN) e L15A6, https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es0a20300000000caat23.html ; diagrama de ignição L15A1, https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa4eq0a26100000000eaat02.html
- O i-DSI (no Brasil, o Fit 1.4 8V 2003–2008) usa 8 bobinas (4 dianteiras + 4 traseiras). O L15A VTEC do GD tem 4 bobinas na traseira do cabeçote. Fontes: kits BR “8 bobinas Fit 1.4 8v dianteira e traseira”, ex. https://www.clubedofiltro.com.br/pecas/eletrica-e-ignicao/bobina-de-ignicao/kit-bobina-ignicao-honda-fit-1-4-8v-dianteira-e-traseira-2003-a-2008 ; DIY FitFreak do L15A VTEC (“4 coil packs”; “i-DSI L series… 8 plugs”), https://www.fitfreak.net/forums/fit-diy-repair-maintenance/45871-official-diy-changing-spark-plugs-l15a-vtec.html
- Loja BR para o Fit 1.5 16V 2005–2008: “Quantidade utilizada no veículo: 4”, código Honda 30520-PWC-003, Hitachi CM11-110, 3 pinos. Fonte: https://www.bravospecas.com.br/products/bobina-de-ignicao-honda-fit-1-5-16v-cm11110-30520pwc003-bi0029mm

**Conector: 3 fios, com ignitor (ICM) dentro da bobina**
- Manual Honda, diagnóstico L15A 5MT: “Disconnect the ignition coil 3P connector”. Pino 1 do conector 3P = IGPLS (sinal da central). Pino 2 = GND, fio BLK, massa no G101. Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa3eb1k72100081155faat20.html (o título dos DTCs P1351/P1353 fala em “Front Ignition Coil” e manda repetir o teste no lado de trás — texto que no i-DSI seria 8 bobinas; os pinos A27–A30 e o conector 3P são os mesmos da família L15A).
- Diagrama de ignição L15A1: 4 bobinas, cada uma marcada “ICM : Ignition Control Module”, alimentadas pelo fusível 24 (15 A) do quadro interno, massa G101, e um fio IGPLS1–4 vindo da central. Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa4eq0a26100000000eaat02.html
- Diagrama da central L15A1 (IN) e L15A6: “To SPARK PLUG / ICM No. 1 IGNITION COIL” (e 2, 3, 4), com 12 V BLK/WHT, massa BLK e o fio de pulso. Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es0a20300000000caat23.html
- Catálogo BR do Fit 2006 EX Mec. 1.5 16V gasolina (105 cv): bobina MTE 79551, “Quantidade De Pinos: 3”. Fonte: https://www.karhub.com.br/p/bobina-de-ignicao-para-honda-fit-mte-thomson-79551-3273921
- Haltech (motor L, inclui L15A1 VTEC): “This engine has an ignition coil on each spark plug (Direct Fire). The ignition coils feature an internal igniter. These can be wired directly to the ECU.” Pino 1 = ECU Ignition Output; pino 2 = Ground (to cylinder head); pino 3 = 12V+ Switched. Fonte: https://support.haltech.com/portal/en/kb/articles/l-engine
- FuelTech, bobinas “Honda Fit” (Hitachi CM11-109 e Denso 099700-101/115/061): “Módulo de ignição integrado”; pino 1 = saída de ignição (fio cinza); pino 2 = negativo da bateria; pino 3 = 12 V pós-chave. Observação: o código mais citado no Fit 1.5 16V 2005–2008 é o CM11-110 / 30520-PWC-003, não o 109; a pinagem publicada é a mesma (1 sinal, 2 massa, 3 = 12 V). Fonte: https://files.fueltech.com.br/manual/Portugues/Bobina_e_Sensores.pdf

**Pinos da central (IGPLS)**
- A30, fio WHT, IGPLS1: pulso da bobina do cilindro 1.
- A29, fio WHT/GRN, IGPLS2: cilindro 2.
- A28, fio WHT/BLK, IGPLS3: cilindro 3.
- A27, fio WHT/BLU, IGPLS4: cilindro 4.
- Texto Honda: “Drives No. x ignition coil”. Sinal: “With ignition switch ON (II): about 0 V / With engine running: pulses”. O manual não imprime a amplitude do pulso (não diz 5 V nem 12 V).
- Fontes: tabela do conector A, L15A1 (IN) e L15A6, https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html ; mesmo mapeamento no diagnóstico P1351/P1353, https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa3eb1k72100081155faat20.html ; transcrição rusEFI do diagrama Jazz GD L15A1 (A27–A30 = pin 1 das bobinas 4 a 1), https://github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout

**O que isso muda no hardware da nossa caixa**
- A central só manda um pulso de comando (IGPLS). A corrente da primária da bobina é ligada pelo ICM que já está dentro dela. Não se compra MOSFET/IGBT de potência para a bobina (não é o mesmo caso do relé da bomba).
- A alimentação de 12 V das bobinas vem do fusível 24 (15 A) do carro, não da nossa proteção de entrada. A nossa caixa só precisa das 4 saídas de pulso nos pinos A27–A30.

**Ainda em aberto (o manual Honda não fecha)**
- Tensão exata do pulso IGPLS: o manual só diz “about 0 V” com a chave ligada e “pulses” com o motor girando. Não achei datasheet Hitachi CM11-110 com limiar de disparo, nem teste publicado de que 3,3 V dispara com folga.
- Referência de aftermarket (não é especificação Honda): as saídas cinza da FuelTech, indicadas para bobina com módulo (inclusive a linha “Honda Fit” no manual de bobinas), são “coletor aberto com fonte de corrente em 5V” (até 30 mA em 5 V). Fonte: https://files.fueltech.com.br/manual/Portugues/FT450_FT550_FT600.pdf
- Por isso o plano de um buffer 3,3 V → 5 V (não um MOSFET de potência) continua sendo o caminho seguro; 3,3 V direto no pino do ESP não está comprovado.
- (29/11/2026) Decisão: pulso das bobinas em 5 V, igual à FuelTech (buffer 3,3->5 V ou coletor aberto com pull-up 5 V). Fato, com ressalva: o manual Honda não imprime a tensão do pulso; o padrão vem da FuelTech.

## VTEC - pesquisa (29/11/2026)

Pesquisa em manuais Honda do Fit/Jazz GD, pinagens transcritas e docs de ECU standalone. Não é medição no carro. Vale para o Fit EX 1.5 Manual 2006 BR.

**Motor e mercado (confirmado no manual Honda)**
- A lista de códigos de área do manual de serviço 2005 traz: Fit, área **KM**, grau **1.5EX**, motor **L15A6**, câmbio **5MT**, fabricante Honda Automóveis do Brasil. O VIN de fábrica brasileira começa com 93H; o código de fábrica Z é São Paulo; a carroceria GD3 cobre Fit/L15A1 e Fit/L15A6. L15A6 é descrito no mesmo manual como “1.5 L SOHC VTEC Sequential Multiport Fuel-injected engine”.
- Fonte: https://www.hondafitjazz.com/manual/a00/html/s0/saa5es00000000k0011baat00.html
- O diagrama elétrico que vale para esse motor é o grupo **“L15A1 (IN model) and L15A6”**, o mesmo já usado para bobinas e NEP. Não é o diagrama do Fit 2008 EUA (2ª geração, L15A7).

**1. Resistência do solenoide e corrente**

Confirmado (manual Honda em inglês, diagnóstico L15A 5MT):
- DTC P2645 (21-4), Jazz/Fit 2005: “Check for resistance between VTEC solenoid valve 2P connector terminals No. 1 and No. 2.” “Is there 14-30 Ω?” (no HTML do manual aparece “14-30 W”, o W no lugar do Ω). Se estiver fora dessa faixa, troca o solenoide.
- Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5euak72100081214faat00.html
- A mesma faixa 14–30 Ω aparece no DTC P1259 (22-4) do mesmo manual 2005 e no DTC P1253 (21-1) do manual 2004 (L15A 5MT). Fontes: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5euak72100081224faat00.html ; https://jdmfsm.info/Auto/Japan/Honda/Jazz/2004/Jazz-Fit%20Service%20Manual%202004/site/d/saa3eb1k72100081211faat00.html
- Corrente em 14 V (cálculo I = V/R, não é medição no carro): **14 Ω → 1,00 A**; **30 Ω → 0,47 A**. Para dimensionar a saída, usar o pior caso **~1 A**.

Secundário (tradução, não é a página inglesa do FSM 2005):
- Manual de oficina do Fit 1 (2001–2008) em hondabook.ru, seção “VTEC System Valve (L15A)”: resistência nominal a 20 °C = **14–20 Ω** entre os terminais 1 e 2. Fonte: https://www.hondabook.ru/en/Fit/1/power/manage/klapan-sistemy-vtec-l15a
- A página inglesa “VTEC Solenoid Valve Removal/Inspection (L15A)” do FSM 2005 não imprime resistência (só inspeção do filtro). Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5eu0a14680363421keat00.html
- Não achei especificação de corrente nem ohms em Haltech, FuelTech, Hondata ou Link para este solenoide.

Fusível de 5 A na entrada da caixa:
- ESP + regulador abaixo de 1 A, mais o solenoide VTEC no pior caso 1 A ≈ 2 A no total. **O fusível de 5 A cobre, com folga**, desde que essa régua de 12 V protegida não alimente outras cargas pesadas (bico, bobina e IACV já pegam 12 V pelos fusíveis e relés do carro).

**2. Pino e lado da saída (high-side) no GD L15A6 — confirmado no manual 2005, não só no Fit 2008 EUA**

Confirmado:
- Tabela do conector B (24P), L15A1 (IN model) e L15A6: pino **15**, fio **GRN/YEL**, nome **VTS (VTEC SOLENOID VALVE)**, “Drivers VTEC solenoid valve”, sinal **“At idle: about 0V”**. Fonte: https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html
- Diagrama de circuito do mesmo grupo: **B15 VTS GRN/YEL** vai a C151, entra no **VTEC SOLENOID VALVE**; o outro lado sai **BLK** para **G101** (massa do motor). Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es0a20300000000caat23.html
- rusEFI (transcrição de diagrama Jazz GD L15A1 2002–2008): B15, fio G/Y, “VTEC solenoid valve pin 1”. Fonte: https://github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout
- Conclusão: a central **manda 12 V no B15** (saída **high-side**); o outro lado do solenoide já vai à massa. Não serve MOSFET low-side. Isso confirma e atualiza a nota anterior, que citava só a pinagem do Fit 2008 EUA.
- O “At idle: about 0V” combina com high-side desligado (na lenta o VTEC está off). Nos bicos, que são low-side, o mesmo manual escreve “With ignition switch ON (II): battery voltage”.
- No diagnóstico, o terminal No. 1 do conector 2P do solenoide é o VTS (GRN/YEL, vai ao B15). O teste do manual liga o + da bateria no terminal No. 2 e o − no No. 1 só para acionar o solenoide no banco (a bobina funciona nos dois sentidos); isso não muda o lado da central.

**3. Interruptor de pressão de óleo do VTEC (VTPSW)**

Confirmado no diagrama do **L15A6** (motor do Fit EX BR): **a central não tem esse pino**.
- Na tabela e no diagrama “L15A1 (IN model) and L15A6”, o conector B **não lista o pino 9**; não há VTPSW. A descrição do sistema VTEC desse grupo cita só a válvula solenoide, não o interruptor. Fontes: a tabela e o circuito já citados acima.

Confirmado que o interruptor **existe e é lido pela central em outra variante** do GD, não na nossa:
- No grupo “Except L12A4, L13A6, L15A1 (IN model) and L15A6”, o conector B pino **9 *8**, fio **BLU/BLK**, nome **VTPSW (VTEC OIL PRESSURE SWITCH)**, “Detects VTEC oil pressure switch signal”: “With engine at low engine speed: about 0 V / With engine at high engine speed: battery voltage”. A nota **\*8 é “KQ model”**. Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es6a20300000000caat11.html
- KQ, na mesma lista de áreas, é Jazz 1.5 VTI / VTI-S com motor **L15A1**, não o Fit brasileiro. Área KM (Brasil) 1.5EX = L15A6.
- Diagrama desse outro grupo: B9 VTPSW BLU/BLK → C152 → VTEC OIL PRESSURE SWITCH; o outro lado é BRN/YEL (massa). Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es6a20300000000caat21.html
- O índice de localização “VTEC System Component Location Index (L15A)” está titulado **“L15A1 engine for KQ model”**. Existe também o procedimento “VTEC Oil Pressure Switch Replacement (L15A)” (título genérico L15A). Fontes: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5eu0a14680300000daat00.html ; https://www.hondafitjazz.com/manual/a00/html/u0/saa5eu0a14680363411kbat00.html
- O DTC P1259 (22-4) “VTEC System Malfunction” (L15A 5MT) testa o interruptor no B9 (BLU/BLK) e a continuidade entre os dois pinos do switch. Esse fluxograma pressupõe que o B9 existe; no pinout do L15A6 ele não existe. Fonte: o P1259 já citado.

**O que isso muda no hardware da nossa caixa**
- Saída VTEC: relé ou chave **high-side** no pino **B15** (fio verde/amarelo), alimentada pelos 12 V logo depois da proteção (fusível + TVS + diodo), antes do regulador. Corrente de projeto do solenoide: **~1 A em 14 V**.
- O fusível de 5 A da entrada da caixa cobre ESP + regulador + VTEC.
- **Não precisa de entrada para interruptor de pressão de óleo do VTEC**, segundo o diagrama oficial do L15A6.

**Ainda em aberto (o manual do L15A6 não fecha no carro)**
- Se o conjunto do solenoide no Fit BR trouxer um segundo conector 2P (além do do solenoide) ou se aparecer fio BLU/BLK no B9, anotar na ida ao carro. O diagrama do L15A6 não prevê essa entrada; a confirmação visual é só para não levar susto com uma variação de chicote.


## CKP/CMP - pesquisa (29/11/2026)

Pesquisa no manual de serviço Honda Jazz/Fit 2005 (grupo **L15A1 (IN model) and L15A6**), nas páginas de DTC “5MT without ETCS”, no catálogo de peças do Jazz 1.5 2006 e em docs de ECU standalone. Não é medição no carro. Vale para o Fit EX 1.5 Manual 2006 BR (L15A6, área KM).

**1. Número de fios e função (confirmado no manual Honda)**

Os dois sensores têm **conector 3P**. Não são sensores indutivos de 2 fios.

- Troca do CKP (Without ETCS): “Disconnect the CKP 3P connector.” “Remove the CKP sensor (A).” Fonte: https://www.jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa2e07a20326917523kbat20.html
- Troca do TDC (Without ETCS): “Disconnect the TDC sensor 3P connector.” “Remove the TDC sensor (A).” Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa2e07a20326960901kbat20.html
- O nosso carro é acelerador a cabo (sem ETCS), então valem essas páginas “Without ETCS”, não as “With ETCS”.
- Função, no texto do grupo L15A1 (IN) e L15A6: “The CKP sensor detects engine speed and determines ignition timing and timing for fuel injection of each cylinder.” “The CMP (TDC) sensor detects the position of the No. 1 cylinder as a reference for sequential fuel injection to each cylinder.” Fonte: https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html

**2. Alimentação, tensão do sinal e tipo de saída**

Confirmado nas páginas de DTC do manual 2005, “5MT without ETCS” (o L15A6 5MT do Fit BR entra nesse grupo):

CKP — DTC P0335 (4-1) “CKP Sensor No Signal” e P0339 (4-6). Com o conector 3P do sensor desconectado e a chave ON (II):
- Terminal **No. 1**, IGP (**YEL/BLK**), para a massa da carroceria: “Is there **battery voltage**?” Se não, “Repair open in the wire between the **PGM-FI main relay 1** and the CKP sensor.”
- Terminal **No. 2**, CKP (**BLU**), para a massa: “Is there **about 5 V**?”
- Entre os terminais **No. 1 e No. 3**, IGP (YEL/BLK) e LG1 (**BRN/BLK**): “Is there battery voltage?” Se não, “Repair open in the wire between the CKP sensor and **G101**.”
- Se o pino 2 não tiver ~5 V, mede o **A7** (CKP, BLU) da central para a massa: “Is there about 5 V?”
- Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es9k72100081041faat00.html (o espelho em hondafitjazz.com corta as legendas de cor; o jdmfsm traz o texto completo).

CMP/TDC — DTC P0340 (8-5) “CMP (TDC) Sensor No Signal” e P0344 (8-7). Mesma lógica, pinos em outra ordem:
- Terminal **No. 3**, IGP (**YEL/BLK**), para a massa: “Is there **battery voltage**?” (vem do PGM-FI main relay 1).
- Terminal **No. 1**, CMP (TDC) (**GRN**), para a massa: “Is there **about 5 V**?”
- Entre os terminais **No. 2 e No. 3**: “Is there battery voltage?” Se não, “Repair open in the wire between the CMP (TDC) sensor and **G101**.” A página de DTC rotula o No. 2 como LG1 (**BRN/YEL**).
- Se o pino 1 não tiver ~5 V, mede o **A26** da central: “Is there about 5 V?”
- Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es9k72100081085faat00.html

O que isso significa (inferido do teste, o manual não escreve “Hall” nem “coletor aberto”):
- Os sensores são alimentados com **12 V da bateria** (IGP, depois do relé principal 1), não com os 5 V do VCC1/VCC2 (esses 5 V são do MAP/TPS).
- O fio de sinal, com o sensor desconectado, fica em **cerca de 5 V** porque a **central** coloca um pull-up de 5 V no A7 e no A26. Isso é o comportamento clássico de um Hall em coletor aberto, não de um indutivo/VR (VR não leva 12 V de alimentação e não apresenta 5 V contínuos no sinal).
- Haltech, na família L, chama os dois de Hall Effect e publica a mesma ordem de pinos (CKP: 1 = 12 V, 2 = sinal, 3 = massa; CMP: 1 = sinal, 2 = massa, 3 = 12 V). Fonte: https://support.haltech.com/portal/en/kb/articles/l-engine
- FuelTech (manual de bobinas e sensores) não tem entrada específica do CKP/CMP do Fit; só das bobinas “Honda Fit”. Não dá para usar esse PDF como fonte do tipo do sensor.

Os códigos P1361/P1362 (TDC intermittent / no signal) aparecem no manual 2003 do L15A 5MT e, no manual 2005, no grupo L12A/L13A 5MT without ETCS. No grupo 2005 “5MT without ETCS” que cobre o nosso câmbio e o L15A6, os códigos do comando são **P0340/P0344**, não P1361/P1362.

**3. Pinos da central e cores no diagrama do L15A6**

Confirmado na tabela e no circuito “L15A1 engine for IN model and L15A6 engine”:

- Conector A, pino **7**, fio **BLU**, nome **CKP**, “Detects CKP sensor signal”, “With engine running: **pulses**.”
- Conector A, pino **26**, fio **GRN**, nome **CMP (CAMSHAFT POSITION (CMP) SENSOR) (TOP DEAD CENTER (TDC) SENSOR)**, “Detects CMP (TDC) sensor”, “With engine running: **pulses**.”
- Fonte da tabela: https://www.hondafitjazz.com/manual/a00/html/s0/saa5es0a20300000000caat13.html

No diagrama de circuito do mesmo grupo, as legendas sobrepostas no desenho (página 2) fecham as ligações:
- **CMP (TDC) SENSOR**: sinal **GRN** vai ao **A26**; alimentação **YEL/BLK**; massa **BRN/BLK**.
- **CKP SENSOR**: sinal **BLU** vai ao **A7**; alimentação **YEL/BLK**; massa **BRN/BLK**, esta indo a **G101**.
- Fonte: https://jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa5es0a20300000000caat23.html

Observação de cor da massa do CMP: a página genérica de DTC escreve LG1 **BRN/YEL** no pino 2 do CMP; o diagrama **específico do L15A6** desenha **BRN/BLK** para G101 nos dois sensores. Na ida ao carro, anotar a cor real no conector. O lado (pino 2 = massa no CMP, pino 3 = massa no CKP) está de acordo nas duas fontes.

rusEFI (transcrição de um diagrama Jazz GD L15A1 2002–2008): A7, fio L (azul) = “Crank position sensor pin 2”; A26, fio G (verde) = “TDC sensor pin 1”. Fecha com o manual. Fonte: https://github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout

**4. Roda fônica (virabrequim) e padrão do comando**

Confirmado que existe uma **placa pulser no virabrequim**, atrás da polia, lida pelo CKP:
- Instalação da corrente (L15A): “Install the pulse plate (A) and chain case (B).” Depois: “connect the crankshaft position (CKP) sensor connector (B).” Fonte: https://www.jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa3eb0a14674300000kcat10.html
- Remoção: “Remove the chain case (A), then remove the pulse plate (B).” Fonte: https://www.jdmfsm.info/Auto/Japan/Honda/Jazz/2005/Jazz-Fit%20Service%20Manual%202005/site/d/saa2e00a14674300000kaat10.html
- Catálogo Honda do Jazz **1.5 ES 5 portas 5 marchas 2006**: item 12, “LAMIERA, PULSATORE MANOVELLA”, peça **13623-PWA-003**. A mesma peça aparece no Fit EUA 2007–2008 (L15A1, geração GD). O desenho explodido mostra um anel dentado no nariz do virabrequim, entre a engrenagem da corrente (23 dentes, 13621-PWA-010) e a polia. Fonte: https://www.ricambi-honda.it/honda-macchina/JAZZ/2006/15-ES/MOTORE/PISTONE-ALBERO-A-GOMITI/17SAA601/E__1600/1/22119 ; desenho: https://static.amayama.com/schema/honda-13623pwa003-1568814393663-original.jpg

**Não confirmado** o número de dentes nem o padrão (60-2, 12+1, etc.):
- O manual Honda descreve a troca da placa e do sensor, mas **não imprime a contagem de dentes** nem um traçado do sinal. O desenho de catálogo é estilizado demais para contar dentes com segurança (os dentes desenhados parecem mais grossos que um 60-2 típico, mas catálogo costuma não desenhar todos os dentes).
- Haltech, artigo “L Engine”: “The crank trigger has 60x teeth with a 2x tooth missing gap (60-2 pattern). The cam trigger has 3x teeth 1x large, 1x medium and 1x small tooth.” As fotos no próprio artigo estão legendadas **“Crank trigger plate from L15A7”** e **“Cam trigger plate from L15A7”**. L15A7 é o motor da 2ª geração (GE), não o L15A1/L15A6 do GD. Não dá para tratar 60-2 e “3 dentes desiguais” como fato do nosso motor. Fonte: https://support.haltech.com/portal/en/kb/articles/l-engine
- Fórum Clubjazz (Jazz Mk1 com **8 velas**, i-DSI L12/L13, não o 1.5 VTEC): o anel original tinha **12 dentes** e um “double-tooth”; um motor substituto veio com 34 dentes e uma folga. Isso **não se aplica** ao L15A6. Fonte: https://clubjazz.org/forum/index.php?topic=12669.15
- O texto Honda do CMP/TDC (“position of the No. 1 cylinder as a reference”) descreve a **função**, não o número de dentes no comando. Não achei placa pulser de comando no catálogo do virabrequim (o sensor TDC entra pelo cabeçote; o alvo pode ser dentes no próprio comando).
- Não achei padrão publicado para o L15A1/L15A6 GD em FuelTech, Hondata, Link ou rusEFI (o wiki de triggers do rusEFI não lista um decoder específico desse motor).

**5. O que isso muda no hardware da nossa caixa**

- Não se compra condicionador VR (MAX9926/LM1815) para estes sensores, salvo se a medição no carro desmentir o Hall.
- Os 12 V dos sensores já vêm do **IGP** (relé principal 1, fio YEL/BLK) no chicote do carro. A nossa caixa não precisa gerar esses 12 V; precisa é aterrar o **E7** para esse relé ligar (já era fato).
- O que a central original faz, e a nossa tem que fazer no **A7** e no **A26**, é o **pull-up do sinal** e a leitura dos pulsos.
- Interface com o ESP32 (pino de 3,3 V): pull-up a **3,3 V**, resistor em série e proteção (clamp/TVS). Não mandar o pull-up de 5 V da central original para o pino do ESP. O condicionador VR não entra. Um divisor só entra se, com o sensor conectado, o pulso passar de 3,3 V (ver item em aberto).
- A ordem dos pinos no conector **não é a mesma** nos dois sensores: no CKP o sinal é o pino 2; no CMP/TDC o sinal é o pino 1. Não trocar 12 V com massa.

**6. Ainda em aberto (só a ida ao carro fecha, ou um osciloscópio com a Honda no lugar)**

- Conferir no carro os conectores 3P (devem ser 3 fios) e as cores, principalmente a massa do CMP (BRN/BLK no diagrama do L15A6 vs BRN/YEL na página genérica de DTC).
- Com o sensor conectado, chave ON e depois na partida (central Honda ainda no lugar, ou a nossa com pull-up conhecido): qual é a amplitude do pulso em A7 e A26. O teste do manual (cerca de 5 V) é com o **sensor desconectado** — é o pull-up da central. Se o sensor tiver pull-up interno para 12 V, o pulso pode passar de 5 V; aí o clamp (ou um divisor) deixa de ser só folga e vira obrigação.
- Padrão da roda fônica e do comando: o manual não fecha. Sem desmontar a tampa da corrente, o caminho é capturar o sinal com analisador/osciloscópio na partida, com a central original no lugar. Se a placa estiver visível ao olhar, anotar o desenho; se não estiver, anotar “não vi” e não desmontar. Não usar 60-2 nem “3 dentes desiguais” como certo até isso.

## Roda dentada - pesquisa (29/11/2026)

Pesquisa de fotos da peça 13623-PWA-003, comparação de número de peça com o L15A7, e documentação de ECU/fóruns. Não é medição no carro. Vale para o Fit EX 1.5 Manual 2006 BR (L15A6, GD). Atualiza o item 4 da seção "CKP/CMP - pesquisa (29/11/2026)", que tinha deixado o padrão em aberto.

**1. A peça do L15A7 não é a mesma (confirmado) — o 60-2 da Haltech não transfere**

- Nosso virabrequim usa a placa **13623-PWA-003** (já confirmado no catálogo do Jazz 1.5 ES 2006 e no Fit EUA 2007–2008 GD). Fontes: https://www.hondapartsnow.com/genuine/honda~plate~crank~pulser~13623-pwa-003.html (fitment: só Fit 2007–2008); https://www.amayama.com/en/part/honda/13623pwa003 (aplicação lista L12A, L13A e L15A / L15A1–L15A4, além de Jazz, Fit, City, etc.).
- O Fit 2009–2013 (2ª geração, motor **L15A7**) usa outra peça: **13623-RB0-000**. Fontes: https://www.hondapartsnow.com/genuine/honda~plate~crank~pulser~13623-rb0-000.html (Civic 2012–2015, Fit 2009–2013, Insight 2010–2014, CR-Z 2011–2016); https://www.bernardiparts.com/Honda-PLATE-CRANK-PULSER__13623-RB0-000.aspx (catálogo FIT '09-'12).
- Foto real da 13623-RB0-000 na HondaPartsNow (“actual-picture”): anel cheio, com dentes finos e uma folga visível de dentes faltando — compatível com o 60-2 que a Haltech fotografou no L15A7. Arquivo: `/workspace/ecu/raw/roda/hondapartsnow-13623-RB0-000.jpg`. Fonte da imagem: https://www.hondapartsnow.com/resources/encry/actual-picture/hpn/large/70078dd4ddb4dc9f9a34f19e3c294724/054e8608c674001b063a2c35e307fdea.jpg
- Conclusão: as fotos “Crank trigger plate from L15A7” / “Cam trigger plate from L15A7” da Haltech (60-2 no virabrequim, 3 dentes desiguais no comando) **não valem como fato do L15A6**. São outra geração e outros números de peça.

**2. No comando também muda a peça (confirmado o número; o desenho dos dentes não)**

- No GD (Fit 2007–2008 / Jazz equivalente), a referência do TDC/CMP é a placa **14221-PWA-003**, no lado da caixa de câmbio do comando (oposto à engrenagem da corrente), presa pelo parafuso 14222-PWA-004. Fonte de aplicação: https://www.upstatehondaparts.com/parts/honda-plate-tdc-pulser-14221pwa003 (“2007-2008 Honda Fit Plate, Tdc Pulser”); https://www.bernardiparts.com/Honda-PLATE-TDC-PULSER__14221-PWA-003.aspx
- O desenho explodido do comando (item 3) mostra uma plaquinha pequena, lobulada, com furo central. Dá para ver que não é um anel de dezenas de dentes, mas **não dá para contar com segurança** quantos lóbulos são nem se são iguais. Arquivo: `/workspace/ecu/raw/roda/cam-item3-tdc-zoom.png` (recorte do diagrama em https://cdn-illustrations.revolutionparts.io/strapr1/37bea53553bb941f10eeef4218f4572e/791704ce207c48c9684a9f6e77ee220c.gif ).
- A 2ª geração usa outra placa: **14221-RB0-003** (Fit 2009–2013 e afins). Fonte: https://www.hondapartsnow.com/genuine/honda~plate~tdc~pulser~14221-rb0-003.html
- **Não confirmado** o padrão do comando do L15A6. Não usar os “3 dentes desiguais (grande, médio, pequeno)” da Haltech até ter foto da 14221-PWA-003 ou o traçado do sinal no carro.

**3. Existem dois anéis diferentes na família Jazz/Fit GD (confirmado por foto e pelo dono das peças)**

Fórum Clubjazz, tópico “New engine. won't start.” (Si Crewe, 01/01/2021), Jazz Mk1 britânico i-DSI (8 velas) que recebeu um motor substituto e não pegava. Texto literal:

- “The reluctor ring out of my old engine has 12 teeth on it. The ring in the replacement engine has... 34 teeth on it. Also, it doesn't have a double-tooth on it to mark TDC. Instead, it has a gap where there are no teeth at all.” Fonte: https://clubjazz.org/forum/index.php?topic=12669.15
- Foto dos dois anéis lado a lado, no pneu: “My old engine had the left-hand ring in it. The new engine had the right-hand ring.” Imagem original: https://i.imgur.com/WF3fASy.jpg — salva em `/workspace/ecu/raw/roda/clubjazz-WF3fASy.jpg` (e recortes `clubjazz-left-ring-enh.jpg`, `clubjazz-right-ring-enh.jpg`).
- Na foto, os dois anéis são de 5 raios, mas o da **esquerda** tem dentes grossos e espaçados (o original de 12 dentes + dente duplo); o da **direita** tem dentes bem mais miúdos, coerente com a conta de 34 dentes + folga.
- No próprio anel da direita dá para ler o carimbo **WE** numa das raias (`/workspace/ecu/raw/roda/stamp-right-spoke-ll.jpg`). No da esquerda há um carimbo na mesma posição; no fio do fórum o autor e os outros membros tratam os dois carimbos como **WA** e **WE**. Comentário no tópico: “I wonder if the WE and WA stamped on the two rings relate to the PWE and PWA in the two part numbers?” Os dois números citados no tópico são **13623-PWA-003** e **13623-PWE-G01**. A correspondência carimbo ↔ número é **inferida** (ninguém leu o número completo gravado na peça).
- Identidade do motor substituto (o de 34 dentes) **não foi confirmada** no tópico. Um comentário chutou “a rare 1.5 perhaps?”. A lista oficial da 13623-PWE-G01 não veio completa: o partsinfo.in só diz “Honda Jazz — ENGINE” (https://www.partsinfo.in/part/13623PWEG01/), sem o código do motor.

**4. O que a 13623-PWA-003 parece ser (desenho oficial + foto de reposição vs. uma foto conflitante de loja)**

A favor de **12 dentes com um dente duplo** (o anel esquerdo do Clubjazz):

- O desenho explodido oficial da própria **13623-PWA-003** (item 12, “PLATE, CRANK PULSER”, 5 raios) mostra dentes **grossos e poucos**, da ordem de **12** ao redor do aro — não é um 60-2 e não parece um anel de 34 dentes miúdos. O catálogo pode estilizar, mas a diferença de escala dos dentes é nítida. Fonte: https://static.amayama.com/schema/honda-13623pwa003-1568814393663-original.jpg ; zoom em `/workspace/ecu/raw/roda/amayama-item12-zoom.png` e o desenho completo em `/workspace/ecu/raw/roda/amayama-pwa.jpg`.
- A Amayama lista a mesma 13623-PWA-003 também em motores **L12A / L13A** (i-DSI) e **L15A**. Se a aplicação oficial for essa, o anel do i-DSI e o do 1.5 VTEC GD são a mesma peça — e o i-DSI original do Clubjazz era o de 12 dentes + dente duplo.
- No mesmo tópico, um membro escreveu que “the ‘twelve tooth’ ring seems to fit every Mk1 Jazz engine I can think of according to the component suppliers websites”.
- Foto de reposição chinesa (Meileng) anunciada como 13623-PWA-003: anel de 5 raios com **12 dentes salientes**, espaçados, cara do anel esquerdo do Clubjazz. Eu contei 12 protrusões na foto frente-a-frente. Arquivo: `/workspace/ecu/raw/roda/meileng-13623-PWA-003.jpg` (overlay de tentativa automática em `meileng-count-overlay.jpg`, que gerou falsos positivos no aro liso; a conta que vale é a visual das pontas). Fonte: https://www.meileng.com/wp-content/uploads/2026/08/13623-PWA-003-1-scaled.jpg / https://www.meileng.com/shop/engine-parts/13623-pwa-003-plate-crank-pulser . Ressalva: a mesma linha no Alibaba chegou a rotular a peça como “placa de empuje del árbol de levas”; é aftermarket, não OEM.

Contra, e por isso ainda não é certeza absoluta:

- A HondaPartsNow publica uma “actual-picture” na página da **13623-PWA-003** que mostra um anel de 5 raios com **dentes miúdos e numerosos**, visualmente igual ao anel **direito** do Clubjazz (34 dentes + folga, carimbo WE), não ao de 12 dentes e não ao desenho oficial. A foto é de uma peça usada, com fita, em ângulo; tentei circularizar e contar, mas a perspectiva e a fita impedem uma conta fechada — o aspecto, porém, não é de 12 dentes grossos. Arquivo: `/workspace/ecu/raw/roda/hondapartsnow-13623-PWA-003.jpg`. Fonte: https://www.hondapartsnow.com/resources/encry/actual-picture/hpn/large/c1a35591634af10bd4928cde3c6eca72/b6fa0eac32508f2d5c7d1211e3fb56a6.jpg
- Essa foto de loja **conflita** com o desenho oficial da mesma peça e com a foto Meileng. O caminho mais coerente é tratar a foto da HondaPartsNow como **provavelmente a peça errada** (a PWE ou outra parecida), mas isso é inferência: a loja é que atribui a foto à PWA-003.

**5. O que não apareceu em ECU standalone**

- rusEFI: a lista de triggers tem `TOOTHED_WHEEL_60_2` e `HONDA_K_CRANK_12_1` (esse é do K-series, 12+1). Não achei decoder específico do Jazz GD / L15A6. Wiki de pinagem do Jazz GD L15A1 só confirma CKP no A7 e TDC no A26, já anotados. Fontes: https://wiki.rusefi.com/All-Supported-Triggers/ ; https://github.com/rusefi/rusefi/wiki/2002-2008-Honda-Jazz-GD-L15A1-ECM-pinout
- FuelTech (PDF de bobinas e sensores): continua sem linha do CKP/CMP do Fit; não dá para tirar o padrão da roda daí. https://files.fueltech.com.br/manual/Portugues/Bobina_e_Sensores.pdf
- MegaSquirt (thread “Honda l15a (2008 fit/jazz) cop”): o autor pergunta como ligar as bobinas e o CKP; **não afirma** o número de dentes. https://www.msextra.com/forums/viewtopic.php?t=62521
- Speeduino / Ardu-Stim, Link, AEM, Hondata (o fórum Hondata do Fit 2007–2008 é de reflash da central original, não descreve a roda): nada específico do L15A6 GD.
- Haltech “L Engine”: texto geral “60-2” e “3 dentes desiguais”, com fotos legendadas **L15A7**. Já tratado no item 1. https://support.haltech.com/portal/en/kb/articles/l-engine

**6. Síntese para o nosso carro (L15A6, peça 13623-PWA-003)**

- **Confirmado:** não é a roda da 2ª geração. A 60-2 fotografada no L15A7 é a peça **13623-RB0-000**, número diferente. O comando da 2ª geração também é outra peça (**14221-RB0-003**, não a 14221-PWA-003).
- **Mais provável, ainda com ressalva:** a 13623-PWA-003 é um anel de **12 dentes com um dente duplo** de referência (o padrão do anel esquerdo do Clubjazz / do desenho oficial / da foto Meileng). Isso **não** é o mesmo que um 12+1 de K-series até alguém comparar o degrau a degrau; no firmware, não copiar o decoder do K sem conferir o sinal.
- **Não usar como fato:** 60-2, “3 dentes desiguais” no comando, nem 36-2 / 34 dentes + folga (esse é o outro anel, carimbo WE / peça 13623-PWE-G01, motor de origem não identificado).
- **Ainda em aberto de verdade:** (a) fechar a 13623-PWA-003 com uma foto OEM inequívoca ou com o osciloscópio/analisador na partida, central Honda no lugar; (b) o desenho da 14221-PWA-003 (comando). Sem desmontar a tampa da corrente, o caminho no carro continua sendo ler o sinal.

Melhor foto para ver os dois anéis da família GD: `/workspace/ecu/raw/roda/clubjazz-WF3fASy.jpg`. Melhor foto anunciada como 13623-PWA-003 com cara de 12 dentes: `/workspace/ecu/raw/roda/meileng-13623-PWA-003.jpg`. Melhor desenho oficial da nossa peça: `/workspace/ecu/raw/roda/amayama-item12-zoom.png`.
- (29/11/2026) Decisão: roda dentada fica 12+1 como padrão fácil de trocar no firmware; confirmar no carro com tudo funcionando.
- (29/11/2026) Conectores: Eduardo está considerando cortar os ~30 fios usados com conector de engate em cada ponta (desvio reversível) em vez de central de sucata. Plano: bateria desconectada, conferir cor + continuidade, etiquetar pino, um fio por vez. Tabela fio a fio só quando for pro carro. Opção sucata fica como alternativa (Renova 37820-RXT-M51 R$199,90).

## Do mapa de riscos (29/11/2026) - detalhes e fontes em riscos.md
- Ordem de ignição 1-3-4-2 (manual, confirmado).
- Indicador de temperatura do painel é alimentado pela central (E24 -> C11 do painel): com a nossa central ele para. Risco alto até implementar.
- A/C: central liga o relé do compressor (E18) a partir do pedido do botão (E28).
- Imobilizador: central só libera combustível; com a nossa central o carro perde a proteção contra roubo.
- L15A6 tem sensor de detonação (A9); nossa central não lê -> mapa de ponto conservador.
- Ventoinha (B6) precisa funcionar desde o primeiro teste.
- Ponto de lenta: edições do manual discordam (12±2° vs 8±2°); medir com pistola com a central Honda.
- Alternador (ALTC B18) solto -> ~14,5 V (fontes Honda gerais, medir no carro).
- ESP32: pinos 0,1,2,3,5,12,14,15 mexem no boot; não usar para saídas, pull-down em todas as saídas.
- (29/11/2026) As 4 surpresas do mapa de riscos (gauge de temperatura E24, A/C E18, imobilizador, pinos de boot do ESP32) ficam pra quando o protótipo estiver avançado; exceção: não usar os pinos de boot pra saídas desde já.

## Decisões de 30/11/2026 (compras e PRs)

- **Banda larga:** kit completo RT Performance LSU 4.9 com chicote 2 m, R$ 1.035. Link: https://rtaltaperformance.com.br/produto/wideband-4-9-rt-performance-c-chicote-2m-lsu-4-9/. ByRocha + Bosch avulsa + Wire Tech saíram como escolha principal (ficam em rejeitadas na lista).
- **Estratégia Inteli:** pegar emprestado agora o que o laboratório tiver (não só ferramentas, também componentes) e, com o avanço do projeto, comprar os nossos, mesmo que a Inteli tenha. O Eduardo confere no laboratório o que dá para emprestar; a lista não marca item a item.
- Lista atualizada em `lista-compras-final.md`. Nada comprado. Total com preço, sem frete, ainda sem a tela: cerca de R$ 2.590.
- (30/11/2026) Tela S3 sugerida (Waveshare ESP32-S3-Touch-LCD-4.3, Amazon BR, R$ 578,15, https://www.amazon.com.br/dp/B0CNCRZWVB) adicionada à lista, junto com mais 2 opções (Waveshare no AliExpress e Sunton/Guition ESP32-8048S043C no AliExpress); escolher 1. Itens de mesa (lâmpadas/LEDs, 3 potenciômetros, fio/jumpers/termo-retrátil) em seção separada, sem link. Novo total com a tela recomendada, sem frete: cerca de R$ 3.168.

- 01/12/2026: Eduardo escolheu a tela Waveshare ESP32-S3-Touch-LCD-4.3 (versão com toque) no AliExpress, R$ 203,90 sem frete/imposto: https://www.aliexpress.com/item/1005009717667871.html. Total da lista ~R$ 2.795. Nada comprado ainda.
- 01/12/2026: Eduardo escolheu ESP32-S3 DevKitC-1 N8R2 (Smartkits SK5276, R$59,90, x2) para o motor, no lugar da ESP32 DevKitC V4. S31 descartado por ora (chip novo, sem DevKit simples).
- 01/12/2026: tirados da lista (lab Inteli tem): 1N4007, resistores 10k/100R, fonte 12V (bancada), analisador lógico (osciloscópio), LEDs+1k e pots 10k da mesa. Total ~R$2.665.
- 01/12/2026 15:16: Eduardo preferiu não tirar itens: lista volta completa com coluna Situação (Já temos lab / colega / Comprar). Wideband RT (R$1.035): colega vai comprar pro carro dele. Falta comprar ~R$1.628.
- 01/12/2026 15:25: multímetro e pistola de ponto = pegar emprestado; isolador USB = opcional (usar notebook na bateria).
- 01/12/2026 15:50: kit 1051 pçs trocado pelo kit 135 pçs conector emenda fio macho/fêmea 2,8/4,8/6,3 mm (anúncio conferido: GMIL, opção 135 pçs, R$ 28,35, https://gmil.com.br/produto/kit-terminais-de-conectores-isolados-2-8-4-8-6-3mm-macho-e-femea-para-fio-eletrico-opcoes-135-e-1000-pecas-conexao-segura-e-duravel/ ; a compra vai para o TikTok Shop; o anúncio do Mercado Livre com esse título não abriu na pesquisa). Jumpers: já temos (do Eduardo); fio e termo-retrátil a confirmar. Extintor: já temos (o do carro). Ferro de solda: já temos (lab Inteli). Diodo 1N4007 x20 volta para Comprar (poucos no lab). Falta comprar cerca de R$ 700 (R$ 700,06). Proposta de juntar lojas (ainda não aplicada): `proposta-lojas.md`. Nada comprado.
- 01/12/2026 17:45: Eduardo escolheu o kit de 135 pçs do vendedor JAVORINE no Mercado Livre (escolher a opção 135PCAS), R$ 29,00 no print de 01/12/2026; a página pediu login daqui, conferir no checkout. Link: https://www.mercadolivre.com.br/kit-1000-terminais-macho-femea-28-48-63mm-com-isolantes/up/MLBU5869199212?pdp_filters=item_id%3AMLB5537983393&applied_product_filters=MLBU5869198582&picker=true&quantity=1 . Lista atualizada com a divisão em 4 lojas (sem contar as 2 S3 e a tela): Fornell (peças + relé JD1914 + Faston 6,3 mm), Huinfinito (IRLZ44N + TVS P6KE24CA), Multi Robótica (2× LM2576HV 60 V), Mercado Livre (kit). Anúncios antigos (Soldafria, DR. Eletrônico, GMIL/TikTok, Karhub) ficaram em substituídos, sem sair da lista. Falta comprar cerca de R$ 701 (R$ 701,07). Nada comprado.
- 01/12/2026 19:00: Buck LM2576HV (2x) trocado da Multi Robótica (sem entrega no CEP 05508-070) para MakerHero R$34,90 cada (mesmo CI, 5–60 V, 3 A). Frete MakerHero 05508-070: J&T R$10 (5 d.u.), Sedex R$29,29 (1 d.u.). Kit de terminais do Mercado Livre: Eduardo compra na conta dele.
- 01/12/2026 19:54: DECISÃO do Eduardo: chicote = cortar ~30 fios e emendar com engate (kit de terminais), em vez de usar o mesmo plugue da Honda. Substitui a decisão de 28/10 (sem cortar). Riscos: emendas com bateria desconectada, isolar/identificar cada fio, termo-retrátil com cola se ficar no cofre. Issues #125/#165/#172/#179 ainda dizem 'sem cortar'.
- 01/12/2026 19:58: Eduardo confirmou que a liga autorizou mexer no Fit, tirar a central e cortar os ~30 fios; plano de volta = reencaixar os engates nos fios originais. Diagrama: Eduardo não viu o da PR #200; quer estilo mistura de esquemático + desenho físico, meio CAD (talvez fazer em CAD).
- 02/12/2026 11:37: Conferido com pinagem ESP32-S3 (atomic14, ESP-IDF): os 24 GPIOs do mapa (1,2,4-18,21,40,41,42,47) estão todos na lista de seguros p/ N8R2 e N16R8; evitados 0,3,45,46 (boot), 19/20 (USB), 43/44 (UART0), 35-37 (PSRAM octal), 48 (LED). Analógicos no ADC1. Eduardo OK (👍).
- 02/12/2026 18:45: Ida ao Fit em ~2 semanas, numa oficina de preparação do tio do Lucena (presidente da liga; o Fit é da avó dele). To-do do carro salvo em /workspace/ecu/todo-carro.md.
- 02/12/2026 19:00: Documento de decisões criado em /workspace/ecu/decisoes.md (123 decisões, 29 em aberto, 24 contradições). Correção: mapa S3 usa 22 GPIOs (não 24), todos seguros.
- 02/12/2026 19:45: CORREÇÕES (vale o mais recente; itens com [PODE MUDAR] dependem do carro/manual):
  - Mapa S3 = 22 GPIOs usados (não 24).
  - Proteção final: TVS P6KE24CA e LM2576HV (60 V). SMBJ24A/LM2596 citados antes estão substituídos.
  - Liga já autorizou mexer no carro (01/12); não precisa mais pedir.
  - Kit de conectores = JAVORINE 135PCAS (R$29, Eduardo compra), não o kit de 1051.
  - Telemetria: hoje o código manda map_kpa; o definido era load_pct. [PODE MUDAR]
  - Roda 12+1 (manual) [PODE MUDAR, confirmar no carro]; ponto de lenta 12±2° [PODE MUDAR, pistola]; wideband obrigatória antes de carga.
- 02/12/2026 21:30 (Eduardo confirmou):
  - Telemetria: manter MAP em kPa (map_kpa). load_pct substituído.
  - Wideband obrigatória quando for para o carro (antes de carga).
  - Engates do kit JAVORINE 135PCAS têm capa isolante, não vedam; servem por enquanto. Talvez precise de algo para vedar no cofre (ex.: termo-retrátil com cola). [PODE MUDAR]
  - Porta-fusível: manter 6×30 (Inteli Lab não tem 5×20 em estoque).
- 02/12/2026 22:20: /OE do 74HCT244 (chave geral das bobinas) no GPIO 38, com pull-up de 10 kΩ para 5 V. As bobinas ficam desligadas no boot até o firmware sincronizar. O mapa passa a ter 23 GPIOs.

</div>
