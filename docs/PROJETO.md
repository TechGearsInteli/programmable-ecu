# Projeto ECU TechGears

Base do projeto. Vale o que está aqui, desde que bata com a linha mais recente de `docs/docs/fatos.md`.

Fontes, nesta ordem: `docs/docs/fatos.md` (a linha com data mais nova vence), `docs/docs/decisoes.md`, `docs/docs/lista-compras-final.md`, `docs/docs/pinout-s3-n8r2.md`, `docs/docs/todo-carro.md`. Issue, quadro do GitHub e página antiga podem estar atrasados. Quando duas fontes divergem, fica a mais recente e o trecho leva **[PODE MUDAR]**. Número que ainda não foi medido no Fit fica como **a confirmar no carro**. Nada neste texto foi medido no carro. Nada foi comprado até 02/12/2026.

Corte desta versão: fatos de **02/12/2026, 21:30** (horário de Brasília).

---

## 1. Resumo de 2 minutos

A ECU TechGears é uma central de código aberto, no estilo FuelTech, para o Honda Fit 1.5 EX manual 2006 da liga (motor L15A6). A central Honda sai. A nossa calcula o tempo de bico e o avanço a partir dos sensores e de um mapa que fica no microcontrolador.

O cérebro é um ESP32-S3 DevKitC-1 N8R2, só do motor. A tela é uma Waveshare de 4,3 polegadas com toque, ligada por UART nos GPIO 41 e 42. O mesmo cálculo roda no ESP32 clássico que a equipe já tem, até a S3 chegar.

Estamos na mesa. Nada foi comprado e nada foi medido no carro. O núcleo em C já calcula mapa, tempo de bico e avanço, e a mensagem ao vivo: MAP em kPa, 20 vezes por segundo, em quadro binário com CRC. Falta o hardware e a lâmpada no lugar do bico. A roda do firmware, por enquanto, é 12+1 **[PODE MUDAR]**.

O próximo passo é a ida de reconhecimento, em cerca de duas semanas, na oficina do tio do Lucena, sem cortar fio, e comprar o que falta para a mesa (cerca de R$ 715, sem a sonda). O corte dos cerca de 30 fios fica para uma segunda ida, depois da bancada. A rua só vem depois do pátio.

---

## 2. Introdução

### Objetivo

Construir uma central que substitui a da Honda no Fit da liga e deixa a equipe calibrar o motor na própria tela, como uma FuelTech. O mapa mora no ESP do motor. A tela mostra e, quando estiver pronta para isso, pede uma mudança. Quem aceita ou recusa o número é o motor. A tela não calcula o bico e não grava o mapa sozinha.

A arquitetura e o firmware são universais: número de cilindros, roda fônica, curvas de sensor e mapas são configuração. O chicote e a calibração são deste carro. A primeira versão anda num motor só.

### Por que estilo FuelTech (e não Hondata nem piggyback)

Em 28–29/10/2026 o Eduardo fechou o caminho **standalone**, o da FuelTech.

A Hondata reprograma a central original. O imobilizador e o painel continuam, mas o trabalho só vale para aquela família de central, com a memória trancada. O Gol, que fica como referência, ficaria de fora. É o caminho menos geral e o mais difícil de concluir.

O piggyback deixa a original no comando e só estica ou encurta o pulso do bico. A sonda original desfaz o ajuste. Não é remap. Também é o caminho mais enrolado no chicote.

A standalone tira a original e calcula injeção e ignição com mapa nosso. Serve para outro carro e para uma tela própria. O custo aceito é perder o imobilizador de fábrica e parte do painel, e fazer a primeira partida sem uma fase só de escuta.

Speeduino e FuelTech entram como referência de ligação e de produto. O firmware é da TechGears. Não se copia o firmware do Speeduino e não se compra a placa dele para ser o cérebro: ela é escudo de Arduino em 5 V, e há versão de saída de bobina que queima a bobina Honda com módulo.

### Escopo

Entra agora:

- duas placas separadas: ESP32-S3 N8R2 do motor e tela Waveshare, ligadas por UART a 3,3 V (TX, RX e GND);
- mesa com gerador de roda, potenciômetros e lâmpada, antes de qualquer bico ou bobina de verdade;
- no Fit, a nossa caixa no lugar da Honda, com cerca de 30 fios cortados e emendados com engate;
- quatro bicos sequenciais, quatro bobinas com módulo, marcha lenta, bomba, ventoinha e, mais tarde, VTEC e pulso do conta-giros;
- sonda banda larga obrigatória antes de ir para o carro com carga;
- mapa na tela, no modelo da FuelTech: primeiro ver o motor, depois editar célula com limite.

Fica de fora, por enquanto: controle por OBD, K-Line ou CAN; fase obrigatória de só escutar; uma placa só fazendo motor, tela e Wi-Fi; lambda em malha fechada para “aprender o mapa”; PCB própria e EasyEDA como primeira entrega; turbo, nitro, controle de tração, datalog de centenas de canais e tunagem remota. Nextion, Raspberry Pi e placa Speeduino de potência também ficam de fora. STM32 no motor só entra se o teste de capacidade da S3 reprovar. O ESP32-S31 foi descartado: chip novo, sem DevKit simples.

O Gol G3 AP 1.6 2003 (central Marelli IAW 1AVP) é só referência. O chicote dele não se corta.

### Equipe

Divisão confirmada pelo Eduardo em 4–25/11/2026 (o resumo marca 11/11/2026). As decisões técnicas finais são do Eduardo.

| Pessoa | GitHub | O que faz |
|---|---|---|
| Eduardo | `tottithome` | Integração com o carro (foto, pinos, cabo até a caixa) e todas as compras, inclusive o estágio de potência |
| Lucas | `Ludelll` (não é o `LucasBO7`) | Protótipo na mesa e firmware do motor |
| Celso | `celsick` | Tela no computador (simulador LVGL) e o remap, a pedido do Eduardo |

O quadro do GitHub Project fica manual. Ele foi montado antes desta reestruturação: serve para comparar, não como lista do que vale hoje.

### Fases

1. **Mesa.** Um segundo ESP32-S3 N8R2 gera a roda 12+1. Potenciômetros fingem MAP, TPS e temperatura. O firmware só está “bom” quando acompanha o giro sem perder dente, o cálculo de tempo de bico e de avanço faz sentido, e uma lâmpada pisca no tempo certo. Sem isso o Fit não entra. O teste de capacidade (zero dente perdido, erro de tempo das saídas abaixo de cerca de 10 µs) é a porta. Se reprovar, o plano B é STM32.
2. **Carro, com o chicote cortado e os engates.** A primeira ida não corta. O corte de cerca de 30 fios é a segunda ida, depois da bancada. A volta é reencaixar os engates nos fios originais. No pátio, a ordem do primeiro teste é: caixa sem bobina e sem bico; bobina com bico desligado e ponto na pistola; lenta; lenta até a ventoinha ligar; carga leve só com a wideband.
3. **Rua, só depois do pátio.** Andar na rua com central experimental é desaconselhado. Se acontecer, é com a Honda e as ferramentas no carro, e só depois de o motor ter partido no pátio.

---

## 3. Documentação por tópicos

### Carro

Honda Fit 1.5 EX, câmbio manual, 2006, Brasil. Motor **L15A6**: 1,5 L, 16 válvulas, comando único, VTEC só na admissão, 105 cv, uma bobina por cilindro. Não é o Fit 1.4 i-DSI (8 bobinas) nem o “Fit 2009 1.6” que apareceu numa conversa antiga, sem o carro na frente. A área KM do manual Honda fecha 1.5 EX, L15A6 e câmbio 5 marchas.

Por ser manual, tirar a central não mexe no câmbio. C e D, na central, são do CVT. A central do manual tem três conectores: **A (31 pinos), B (24) e E (31)**. Uns 30 pinos são usados.

O manual do proprietário e a ficha técnica descrevem **só gasolina**, sem tanquinho de partida a frio, e acelerador a cabo com válvula de marcha lenta separada. O documento deste carro, o pedal e a etiqueta da central estão **a confirmar no carro**.

Ordem de ignição **1-3-4-2**, confirmada no manual. Lenta de referência **750 ± 50 rpm**. Corte de giro de fábrica anotado em **6.200 rpm** (notas Haltech, não o texto do manual Honda), num lugar só do firmware. Ponto de lenta: uma edição do manual diz 12 ± 2° e outra 8 ± 2°. Vale o que a pistola medir com a Honda ainda no lugar. Até lá, **12 ± 2° [PODE MUDAR]**.

A liga autorizou, em 01/12/2026, mexer no Fit, tirar a central e cortar os cerca de 30 fios. O carro é da avó do Lucena. A ida é na oficina de preparação do tio dele.

### Arquitetura

Duas placas. O motor é o **ESP32-S3 DevKitC-1 N8R2** (módulo WROOM-1 N8R2, 2 unidades na compra: uma é o cérebro, a outra é reserva e, na mesa, gera a roda). A tela é outra placa, a **Waveshare ESP32-S3-Touch-LCD-4.3**, versão com toque capacitivo, 800×480. Elas conversam por **UART1, GPIO 41 (TX) e GPIO 42 (RX)**, 115200 bps, 8N1, mais o GND. CAN fica como evolução, não como esta etapa.

A N8R2 é só do motor. Nenhum fio de sensor, bico ou bobina vai para a Waveshare. A tela desenha com LVGL e não depende da biblioteca oficial da Waveshare. O Celso ainda confirma se o simulador passa direto para essa placa. O firmware da tela que está no repositório hoje aponta para uma Sunton ESP32-8048S043C, de exemplo.

O núcleo é C99, sem `malloc` no caminho de controle, com escala fixa (ms×100, °×10, °C×10). A decisão de 01/12/2026 é mapear os pinos para a N8R2 e deixar o mesmo código rodar antes no **ESP32 clássico** que a equipe já tem. O arquivo único de pinos, com um perfil por placa, ainda está em aberto: quem implementar escolhe o perfil clássico.

Comprar N8R2, não N16R8 nem N8R8. A PSRAM octal prende os GPIO 35–37. O mapa abaixo não usa esses pinos, então continua fechando mesmo se a placa que chegar for octal por engano. Ao receber, ler “WROOM-1 N8R2” no módulo. A N8R2 de catálogo da Espressif está fora de linha; o que se vende é clone, especificado de −40 a 85 °C.

### Mapa de pinos

23 GPIOs desde 02/12/2026, 22:20. A contagem “24” da manhã desse dia era a lista de pinos seguros, não o mapa. O mapa de 22 foi aprovado de tarde; à noite entrou o /OE das bobinas no GPIO 38.

| Sinal | GPIO | Sinal | GPIO |
|---|---|---|---|
| MAP | 1 | Bobina 1 | 13 |
| TPS | 2 | Bobina 2 | 14 |
| CLT | 4 | Bobina 3 | 21 |
| IAT | 5 | Bobina 4 | 47 |
| Wideband (0–5 V pelo divisor) | 6 | IACV (PWM) | 15 |
| CKP | 7 | NEP (conta-giros e direção) | 16 |
| CMP | 8 | Bomba | 17 |
| Bico 1 a 4 | 9, 10, 11, 12 | VTEC | 18 |
| UART TX para a tela | 41 | Ventoinha | 40 |
| UART RX da tela | 42 | /OE das bobinas | 38 |

Os cinco analógicos ficam no ADC1. Bico e bobina ficam em pinos cujo glitch de boot, quando existe, vai para nível baixo (desligado). O GPIO 18 tem glitch alto de cerca de 60 µs: só serve para relé (VTEC), nunca para bico ou bobina.

Ficam livres, de propósito: 0, 3, 45 e 46 (boot), 19 e 20 (USB), 43 e 44 (UART de gravação), 26–32 (flash e PSRAM) e 35–37 (octal). Sobram para uso futuro o 39 (só saída lenta, com pull-down) e o 35–37 se a placa for N8R2 de verdade. O 48 fica livre só quando não é o LED. Na DevKitC v1.1 o LED é o 38: conferir a placa, porque esse pino agora é o /OE.

Todo gate de MOSFET e toda entrada de dado do 74HCT244 levam pull-down externo de cerca de 10 kΩ. Sem isso, o pino sobe solto no reset e pode ligar bico ou bobina enquanto o chip acorda. O /OE é o contrário: pull-up de 10 kΩ para 5 V no GPIO 38, para o buffer nascer desligado.

### Alimentação e proteção

No carro, a caixa pega 12 V pós-chave no IG1 (E9). Na mesa, a fonte de 12 V do laboratório ou uma bateria. USB de notebook não simula o carro.

A ordem na entrada é:

1. **Fusível lâmina de 5 A**, no porta-fusível lâmina. Cobre o ESP, o regulador e o solenoide do VTEC (pior caso cerca de 1 A). Essa régua não alimenta bico, bobina nem marcha lenta: esses 12 V já vêm dos fusíveis e relés do carro.
2. **Diodo 1N5822**, contra bateria invertida. Na protoboard, 1N4007 serve de ensaio.
3. **TVS P6KE24CA**, 24 V, 600 W, bidirecional. Segura pico curto. Não segura um load dump inteiro. Um TVS de 5 kW ficou opcional. Regra de uso: não soltar a bateria com o motor ligado. SMBJ24A e P6KE24A, citados antes, foram substituídos.
4. **LM2576HV, entrada até 60 V, 3 A**, duas unidades. Abaixa para 5 V. O DevKit faz o 3,3 V. LM2596 comum (teto perto de 40 V) não entra no carro, nem o módulo que o laboratório tiver se não chegar a 60 V.

Um capacitor de **2200 µF, 35 V**, depois do diodo, segura a queda da partida. A meta é o ESP continuar vivo a 6 V. Esse teste ainda não foi feito. Se reprovar, o 1N5822 vira um “diodo ideal”.

Os sensores MAP e TPS pedem **5 V limpos, separados**, com **fusível de vidro de 0,5 A em porta-fusível 6×30**. Em 02/12/2026, 21:30, ficou o 6×30: o laboratório não tem 5×20 em estoque. O relé principal (MRLY, E7) é aterrado por um transistor ligado direto no IG1, sem depender do ESP. Sem o E7, bico, marcha lenta, bomba e sensores de giro não recebem 12 V.

Opcional: isolador USB ADuM3160. Sem ele, o notebook no carro fica só na bateria.

### Entradas

O pino do ESP aguenta no máximo 3,3 V. Nada do carro entra cru. Toda entrada leva resistor em série (10 kΩ ou mais) e grampo com zener **1N4728** (3,3 V para o terra).

| Sinal | O que o manual descreve | O que a nossa caixa faz |
|---|---|---|
| MAP e TPS | 0–5 V, alimentados pelo 5 V da central (VCC1 A21, VCC2 A20) | Divisor até no máximo cerca de **2,8 V** no ADC, mais proteção. Exemplo: 0,5–4,5 V com divisor perto de 0,6 vira 0,3–2,7 V |
| CLT (B8) e IAT (B17) | Termistor de 2 fios | Pull-up a 3,3 V e proteção. Sem segundo divisor |
| CKP (A7, fio azul) e CMP (A26, fio verde) | Conector de 3 pinos, alimentação 12 V (IGP), sinal em cerca de 5 V com o sensor solto | Hall em coletor aberto. Pull-up a 3,3 V, resistor em série e clamp. Sem condicionador VR, salvo se a medição desmentir |

No CKP o sinal é o pino 2 do sensor. No CMP o sinal é o pino 1. A massa do CMP está desenhada BRN/BLK no diagrama do L15A6 e BRN/YEL numa página genérica de DTC. A cor real está **a confirmar no carro**. A amplitude do pulso com o sensor ligado também: o “cerca de 5 V” do manual é o pull-up da central, com o sensor desconectado. Se o pulso passar de 3,3 V, o clamp deixa de ser folga.

A roda do virabrequim deste motor é a peça **13623-PWA-003**. Não é a 60-2 do L15A7 (peça 13623-RB0-000). O firmware usa **12+1 como padrão fácil de trocar [PODE MUDAR]**. O desenho oficial, uma foto de reposição e um relato de fórum apontam 12 dentes com um dente duplo; uma foto de loja mostra outro anel. Não é o 12+1 do motor K da Honda. O comando (placa 14221-PWA-003) não tem contagem fechada: **a confirmar no carro**. Se o padrão estiver errado, o motor não pode pegar com ponto errado: só há faísca se o padrão bater várias voltas seguidas.

Massas separadas, como na central: potência (PG1/PG2), lógica (LG1/LG2) e sensores (SG1/SG2).

Podem ficar desligados no começo: sonda estreita original (A6) e o aquecimento dela (A1), detonação (A9), EGR, cânister, ar-condicionado, luz de injeção, temperatura e consumo do painel, e K-Line. O alternador (ALTC, B18) aberto deve carregar perto de 14,5 V. Esse valor está **a confirmar no carro**. Indicador de temperatura do painel (E24), ar-condicionado (E18), imobilizador e detonação ficam para quando o protótipo estiver avançado. A exceção que já vale: não usar pino de boot em saída.

### Saídas

O ESP manda 3,3 V. Relé não pulsa bico nem vela. Relé é para o que liga e fica ligado.

**Bicos.** Quatro **IRLZ44N** em low-side, um por bico, com diodo 1N4007 no pico de desligamento. O manual Honda fala em bicos de alta impedância, 10–13 Ω. Perto de 2–3 Ω esse MOSFET não serve. Os ohms estão **a confirmar no carro**. O TIP122 que o Eduardo já tem é Darlington, não MOSFET: serve para lâmpada na mesa, não é o driver final. O IRLZ44N tem Rds(on) especificado em 4–5 V. Com cerca de 1 A em 3,3 V deve servir, mas o aquecimento se mede na mesa. IRLB8721 (30 V) não entra. A compra leva 12 IRLZ44N porque o mesmo transistor também aterra bomba, ventoinha, marcha lenta e bobinas de relé.

**Bobinas.** Uma por cilindro, com ignitor dentro, conector de 3 fios (IGPLS nos pinos A30, A29, A28 e A27, cilindros 1 a 4). Não se compra IGBT. O pulso sai em **5 V por um 74HCT244** (não o 74HC244, que pode não ver 3,3 V como nível alto). O /OE, chave geral das quatro bobinas, está no **GPIO 38**, com pull-up de 10 kΩ para 5 V: as saídas nascem desligadas e o firmware só habilita depois de sincronizar (02/12/2026, 22:20). O manual só diz “pulses”. Os 5 V são o padrão da FuelTech para bobina com módulo. **[PODE MUDAR]** até medir no carro. A contagem de fios no plugue deste Fit está **a confirmar no carro**. Os 12 V das bobinas vêm do fusível do carro, não da nossa régua de 5 A.

**Auxiliares.**

| Função | Lado | Pino Honda | Peça |
|---|---|---|---|
| Bomba | low-side, aterra o relé que o carro já tem | FPR, E10 | IRLZ44N ou TIP122 na mesa, mais 1N4007 se o relé não tiver diodo. Escorva de 2 s, ligada com o motor girando, desliga quando o giro some |
| Ventoinha | low-side, aterra o relé do carro | FANC, B6 | Obrigatória no primeiro teste. Liga por temperatura e também se o sensor falhar |
| Marcha lenta | PWM low-side | A12 | Frequência e duty **a confirmar no carro**, com a Honda funcionando |
| VTEC | high-side, 12 V. O outro lado do solenoide já é massa | VTS, B15, fio verde/amarelo | Relé JD1914. Solenoide 14–30 Ω, projeto em cerca de 1 A. Desligado de propósito no começo. O L15A6 não tem interruptor de pressão de óleo do VTEC |
| Conta-giros e direção elétrica | low-side | NEP, E26, fio azul | O mesmo fio vai ao painel (C9) e à direção. Pulsos por volta **a confirmar no carro**. Por enquanto o giro só aparece na nossa tela |
| Relé principal | hardware, sem o ESP | MRLY, E7 | Transistor direto no IG1 |

### Wideband

Obrigatória quando for para o carro, antes de qualquer carga. Sem medir a mistura, uma carga pobre pode furar pistão. A sonda original do Fit é estreita e não serve para calibrar. Na mesa, a wideband não é pré-requisito.

Kit escolhido em 30/11/2026: **RT Performance LSU 4.9 com chicote de 2 m, R$ 1.035**. Saída 0–5 V, lida no GPIO 6 depois do divisor. O fio de aquecimento do kit liga na saída da bomba, para a sonda só aquecer com o motor girando. A rosca no escape é serviço, não peça da lista. ByRocha, Bosch avulsa, Wire Tech, clone chinês e FuelTech WB-O2 Nano saíram.

Um colega do Eduardo compra esse kit para o carro dele. Falta confirmar se o mesmo kit calibra o nosso Fit.

### Telemetria

A mensagem ao vivo sai **20 vezes por segundo**. A carga é **MAP em kPa** (`map_kpa`). A decisão de 02/12/2026, 21:30, substituiu `load_pct`.

O enlace com a tela é um quadro **binário com CRC**. Começa em 0xA5, traz tamanho, sequência e tipo, e fecha com CRC-16/CCITT-FALSE. A telemetria é o tipo 0x10, sem resposta, a cada 50 ms. O campo de carga no quadro é `map_kpa_x10`. Se a tela ficar mais de 0,5 s sem quadro, mostra “sem dados”.

Na mesa ainda existe, no código, a linha de texto `TEL,<rpm>,<pw_ms>,<adv_deg>,<map_kpa>,<clt_c>,<sync>,<bat_v>,<iat_c>,<bomba>`. A decisão de 28/11/2026 era usar esse texto na mesa e migrar a linha ao vivo para binário ao sair da mesa. O quadro binário com CRC já está no protocolo. O pedido de mudar o mapa já é binário nos dois casos.

A tela redesenha só o que muda, segura o último valor e faz o ponteiro deslizar. Um canto mostra mensagens por segundo e quadros por segundo, para conferir quando a placa existir. O conta-giros da tela copia o painel do Fit: fundo 7.500 rpm, números de 0 a 7, vermelho a partir de 6.000, ponteiro parado no corte de 6.200, lenta de referência 750.

### Chicote

Decisão de 01/12/2026, 19:54, que substitui a de 28/10 (“não cortar”): **cortar cerca de 30 fios e emendar com engate**. A liga autorizou. A volta é reencaixar os engates nos fios originais. A central de sucata (Renova 37820-RXT-M51, R$ 199,90) ficou como alternativa, sem compra.

Kit: **135 peças, macho e fêmea, 2,8 / 4,8 / 6,3 mm, vendedor JAVORINE no Mercado Livre, opção 135PCAS, R$ 29**. O Eduardo compra na conta dele. Não é o kit de 1.051 peças.

Os engates têm capa isolante e **não vedam**. Servem por enquanto. Se a emenda ficar no cofre, pode precisar de termo-retrátil com cola. **[PODE MUDAR]**. Onde a central fica (cabine ou cofre) está **a confirmar no carro**.

Corte sempre com a bateria desconectada, um fio por vez, cor e continuidade conferidas, etiqueta dos dois lados e foto. Um fio trocado pode deixar bico ou bobina ligados direto. A tabela fio a fio se escreve na ida, não antes.

### Segurança e testes

- Na mesa, **lâmpada ou LED antes de bico e bobina** de verdade. Bico real só em teste curto.
- **Sem sincronismo não há faísca nem bico.** O firmware só solta faísca se o padrão da roda bater várias voltas. Pino de saída nasce desarmado. Watchdog, dwell com teto e corte da carga se o motor parar são requisito; a prova elétrica espera as peças.
- **Bateria desligada** ao cortar, emendar ou soltar conector. Na primeira energização: fusível, ordem escrita e lâmpada.
- Extintor ABC à mão quando houver combustível e faísca (o do carro já existe). Teste ao ar livre, ponto morto, freio de mão, ninguém na correia, alguém na chave.
- Imobilizador e rede Honda não são emulados. O imobilizador mora dentro da central e só libera combustível: com a original fora, o esperado é a luz piscar sem travar a partida. O carro perde a trava de roubo. Isso só se confirma no dia de ligar.
- Gravar mapa na flash só com o motor parado (rpm = 0), fora da interrupção, em duas cópias com CRC.
- Rua só depois do pátio.

### Compras

Nada comprado até 02/12/2026. Quem compra é o Eduardo. A ideia é emprestar agora o que o laboratório tiver e, com o projeto andando, comprar o nosso.

A lista fechada, com link e preço, está em `docs/docs/lista-compras-final.md`. Totais dessa lista, sem frete e sem imposto: cerca de **R$ 2.745** no conjunto, e cerca de **R$ 715** só na coluna “Comprar” (R$ 715,07). A wideband (R$ 1.035) não entra nesse “falta comprar”: o colega compra. Frete e imposto do AliExpress somam no checkout.

O que falta comprar, em quatro lojas, mais as duas placas e a tela à parte:

| Onde | O que |
|---|---|
| Smartkits | 2× ESP32-S3 DevKitC-1 N8R2, R$ 59,90 cada |
| AliExpress | Tela Waveshare com toque, R$ 203,90 no anúncio de 01/12 (no checkout daquele dia: R$ 188,48 + imposto R$ 47,18 + frete R$ 48,97) |
| Fornell | Fusível e porta-fusível de 5 A, 1N5822, capacitor, TIP122, 74HCT244, zener, 1N4007, fenolite, borne, caixa 200×120×75 mm, relé JD1914, Faston 6,3 mm, fusível e porta-fusível 6×30 de 0,5 A |
| Huinfinito | TVS P6KE24CA e IRLZ44N |
| MakerHero | 2× LM2576HV 60 V, R$ 34,90 cada (a Multi Robótica não entrega no CEP do Inteli) |
| Mercado Livre, conta do Eduardo | Kit JAVORINE 135PCAS, R$ 29 |

Já temos ou emprestamos: resistores 10 kΩ e 100 Ω, fonte de 12 V, ferro, osciloscópio no lugar do analisador lógico, lâmpadas e potenciômetros da mesa, jumpers, extintor do carro, multímetro e pistola de ponto. O Eduardo já tem um TIP122 e o alicate de crimpar. Fio e termo-retrátil da mesa estão **a confirmar**. Isolador USB é opcional.

Não comprar de novo: LM2596 comum, IRLB8721, 74HC244 sem o T, WB-O2 Nano, kit de 1.051 terminais, relé DNI 0110, TVS P6KE24A da Soldafria. Anilha, polyfuse, noid light e termômetro infravermelho foram cortados de propósito (fita crepe, fusível de 0,5 A e LED com resistor cobrem).

A caixa de 200×120×75 mm é do protótipo. A caixa definitiva do carro está em aberto.

### Roteiro do carro

Ida em cerca de duas semanas a partir de 02/12/2026. Oficina de preparação do tio do Lucena. O texto operacional é `docs/docs/todo-carro.md`.

1. Antes de sair: imprimir o to-do, levar multímetro, celular, fita crepe e caneta, e confirmar dia e hora com o Lucena.
2. Achar a central (cabine ou cofre). Foto da etiqueta e dos três plugues, encaixados e soltos. Encaixar de volta antes de soltar o próximo.
3. Bateria desconectada antes de mexer em fio.
4. Identificar os cerca de 30 fios: cor, pino, etiqueta dos dois lados, foto. **Não cortar nesse dia.**
5. Com a chave desligada: resistência de um bico, de uma bobina e dos sensores de temperatura.
6. Com a chave ligada, sem dar partida: 12 V nos pontos certos e 5 V de referência dos sensores.
7. Ponto de lenta com a pistola, central Honda ainda no lugar.
8. Religar tudo, ver se o carro pega como estava, e anotar no `fatos.md`.

O corte é a segunda ida, depois da bancada. Também ficam para o carro, sem desmontar o motor: padrão da roda e do comando (osciloscópio ou analisador na partida, com a Honda; se a roda não aparecer, anotar “não vi”), amplitude de CKP e CMP, pulso da bobina, frequência da marcha lenta, hertz do NEP no fio azul do E26, e se existe um segundo plugue no VTEC.

### Status do firmware

O que já existe no repositório, no núcleo `src/firmware/common` (C99, testado no PC) e na tela LVGL:

- tabelas de combustível e ignição, correções (aquecimento, ar, partida, aceleração, tempo morto pela bateria) e o cálculo do tempo de bico;
- agenda da faísca a partir do avanço, ainda sem programar o timer da bobina;
- ordem de ignição 1-3-4-2 para quatro cilindros;
- protocolo UART binário com CRC, telemetria a 20 Hz com MAP em kPa, e a linha TEL de texto da mesa;
- a tela pede leitura e escrita de célula, ficha, gravação e backup; o motor é quem confere o limite;
- painel com a escala do Fit (7.500, vermelho em 6.000, corte em 6.200, lenta 750);
- constantes do Fit num lugar só (`ECU_FIT_IDLE_RPM`, `ECU_FIT_REV_CUT_RPM`, `ECU_FIT_REDLINE_RPM`, `ECU_FIT_GAUGE_MAX_RPM`).

O que falta, e o código deixa explícito:

- quem lê a roda, arma o timer e liga as saídas é o firmware de placa do motor, e isso ainda não está feito;
- a ficha padrão do código ainda é **roda 36-1 e bico de 240 cc/min**. A decisão do carro é 12+1 **[PODE MUDAR]**, e as notas do manual citam bicos de cerca de 190 cc/min. Os dois números do bico estão **a confirmar no carro**;
- não há `board_pins` da N8R2 no firmware. O mapa da seção acima é o alvo. O perfil do ESP32 clássico está em aberto;
- a faixa que a bancada ainda descreve (150–3150 mV) é do ESP32 clássico. Na S3 o teto do divisor é cerca de 2,8 V;
- a tela compila para a Sunton de exemplo, não para a Waveshare comprada;
- requisitos ainda sem a prova no hardware: saídas armadas só depois do boot, watchdog, dwell com teto, corte sem sincronismo, modo de um bico ou uma bobina por vez, ponto travado para a pistola, ventoinha ligada se a temperatura falhar, gravação na flash do ESP com o motor parado.

PRs que já entraram na história do núcleo, em 30/11/2026: #193 (tela e núcleo), #194 (cálculo só no `common`) e #197 (sensores da mesa). #177 (tela no mesmo ESP do motor e lambda em malha) e #178 (demo com botões) fecharam sem merge. A demo não volta, nem como reserva.

### Pendências

**A confirmar no carro**

- Documento: ano, motor, câmbio e combustível deste chassi (o informado é 1.5 EX manual 2006, gasolina).
- Foto da etiqueta e dos plugues A, B e E. Onde a caixa fica.
- Ohms de um bico. Fios de uma bobina. Fios e cores de CKP e CMP. Amplitude do pulso com o sensor ligado.
- Desenho da roda e do comando. Ponto de lenta na pistola. Hertz do NEP. Frequência e duty da marcha lenta.
- Segundo conector no VTEC, se aparecer. Tensão do alternador com o ALTC aberto.

**Ainda em aberto no projeto**

- Comprar o que falta. Nada foi comprado.
- Teste de capacidade da S3. Se falhar, STM32.
- Aquecimento do IRLZ44N com 3,3 V no gate. Teste de queda a 6 V na partida.
- Perfil de pinos do ESP32 clássico e a passagem da tela da Sunton para a Waveshare, inclusive qual UART sobra com o toque ligado.
- Se a wideband do colega serve neste Fit, e quem solda a rosca no escape.
- Condições de ligar VTEC e ventoinha (rotação, carga, temperatura). O VTEC começa desligado.
- Caixa definitiva. Termo-retrátil com cola, se a emenda ficar no cofre **[PODE MUDAR]**.
- Data exata da ida. Sucata da central como plano B dos conectores: não há registro novo depois de 01/12.
- TVS de load dump maior: continua opcional.
- Para quando o protótipo avançar: ponteiro de temperatura (E24), ar-condicionado (E18), detonação (A9) e uma senha na tela para liberar a bomba. O mapa de ponto fica conservador enquanto a detonação não for lida.
- Andar na rua: só depois do pátio, e talvez nunca com esta central.

---

## 4. Como manter

Toda decisão nova entra **primeiro** em `docs/docs/fatos.md`, com a data e a hora de Brasília. Depois este arquivo é atualizado para bater com essa linha.

Se este texto e o `fatos.md` divergirem, vale a linha datada mais recente do `fatos.md`. O trecho que mudou fica marcado **[PODE MUDAR]** até uma confirmação nova, também datada, tirar a marca. Medição que ainda não existe não vira número: fica **a confirmar no carro**.

Issue, quadro e página antiga não corrigem este arquivo. Eles é que são reescritos a partir daqui, quando a equipe for alinhar o GitHub.
