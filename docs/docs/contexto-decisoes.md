---
title: Contexto das decisões
slug: /contexto-decisoes
sidebar_position: 0
---

# Contexto das decisões

<div style={{textAlign: 'justify'}}>

Este texto é da equipe. Existe para ser lido e compartilhado no repositório, não para ficar na conversa de uma pessoa só. As decisões daqui foram tomadas pelo Eduardo em **29 de outubro de 2026**, depois do mapeamento, para o time partir do mesmo lugar. Em **11 de novembro de 2026** entrou o que mudou na prática: quem faz o quê, e que a caixa dos bicos não é uma placa Speeduino. Em **16 de novembro de 2026** o plano dos cards foi refeito no GitHub Project; os cards não foram relidos um a um depois dessa data. Em **30 de novembro de 2026** ficou a estratégia de emprestar o que a Inteli tiver e, com o avanço, comprar o nosso. Em **1º de dezembro de 2026** entrou o carro confirmado, a tela e o kit wideband escolhidos (nada comprado) e o caminho elétrico pesquisado no manual do L15A6. Não é especificação fechada e não é contrato.

O que está aqui é o que o Eduardo fechou **agora**, com o que já sabemos. Peça, firmware, carro, ordem das tasks e até uma feature inteira podem mudar quando o projeto andar: mesa, pinagem do Fit, laboratório, dinheiro ou uma conversa da equipe. Decisão nova entra neste arquivo **com a equipe ciente**: alguém combina com o time, atualiza este texto e ajusta as issues que dependem dele. Não se trata uma frase daqui como lei só porque está escrita, e não se muda o recorte no código ou no carro sem essa atualização.

As issues no GitHub (`TechGearsInteli/programmable-ecu`, features 1.4 a 1.10) foram reescritas para bater com este recorte. O quadro DevGears se atualiza à mão. As issues #179 a #191 existem no repositório e podem ainda não estar no quadro. Card marcado como concluído na 1.4 ou na 1.5 não significa que o hardware ou o firmware deste recorte já foi entregue.

## Em uma frase

Tiramos a central Honda do Fit da liga, encaixamos a nossa no mesmo plugue, e só fazemos isso depois que o programa já funcionar na mesa.

## Quem faz o quê agora

Divisão de 11 de novembro de 2026. Muda se a equipe combinar de novo.

- Eduardo: o carro (foto dos plugues, pinos, cabo até a nossa caixa) e as compras.
- Lucas: o protótipo na mesa e o programa do motor.
- Celso: a tela no computador e, depois, as telas de remap.

## O que a equipe já pode tratar como combinado

Estas são decisões de trabalho, não verdades eternas.

**Duas placas.** Desde 1º de dezembro de 2026 a calculadora é a ESP32-S3 DevKitC-1 N8R2 (clone Smartkits): uma no motor e uma reserva, que na mesa simula a roda. Ela substitui a ESP32 DevKitC V4. A interface continua sendo outra placa, a Waveshare ESP32-S3-Touch-LCD-4.3, não essa DevKit. Os dois lados se falam por UART. Fio de sensor, bico ou bobina não vai para a tela. Nextion não entra. STM32 no motor só entra se o teste de capacidade do ESP reprovar.

**Firmware nosso.** O programa é da TechGears. Speeduino e FuelTech são referência de elétrica e de produto (tela na ECU, mapa em tabela, relé de bomba). Não copiamos o firmware deles. O cérebro é o nosso ESP. Não compramos placa Speeduino para fazer o papel de cérebro nem de caixa de potência.

**Carro.** A integração no veículo é o Honda Fit EX 1.5 Manual 2006 BR da liga, motor L15A6, 16V, VTEC, uma bobina por cilindro. Não é o 1.4 i-DSI. Por ser manual, tirar a central não para o câmbio. O Gol G3 AP 1.6 (IAW 1AVP) fica como referência de motor que já conhecemos. O chicote do Gol não se corta. O Gol não é o carro em que vamos plugar.

**Como liga no Fit.** A Honda sai dos plugues. No manual deste câmbio são três conectores: A de 31 pinos, B de 24 e E de 31. C e D são do CVT e não entram. A nossa caixa entra nesses mesmos plugues, com um chicote nosso: puxadinho reversível com conectores de engate, ou uma central de sucata. Não cortamos o chicote do carro até cada sensor. A foto, a etiqueta e a pinagem real destes três plugues neste carro ainda não foram medidas. A emenda é feita com a bateria desconectada.

**Sem fase de só escutar.** Não vamos passar uma etapa obrigatória só lendo os fios com a original no comando. Mesa primeiro. No carro, a nossa ECU assume.

**Mesa antes do carro.** "Firmware bom" significa: na bancada o ESP acompanha um gerador de roda fônica sem perder dente, o cálculo de tempo de bico e de avanço faz sentido, e uma lâmpada no lugar do bico pisca no tempo certo. Sem isso o Fit não entra.

**Potência.** O ESP manda 3,3 V. Cada bico, no manual de alta impedância (10–13 Ω; ohms ainda não medidos neste carro), usa MOSFET low-side. Na lista, o código é IRLZ44N. A pesquisa aponta bobina com ignitor e pulso de 5 V, então o caminho é o buffer 74HCT244, sem IGBT. O número de fios da bobina confirma isso no carro. A bomba já tem relé (PGM-FI main relay 2): a caixa só aterra o FPR (E10). O relé principal 1 precisa do terra em E7 (MRLY), senão bicos, IACV e o relé da bomba não recebem energia. A caixa se alimenta pelo IG1 (E9). A ventoinha (FANC, B6) é obrigatória. O VTEC é solenoide de 12 V em high-side (B15); o carro não tem esse relé, nós colocamos (exemplo DNI 0110) e no começo ele pode ficar desligado. A saída NEP (E26) é o pulso do conta-giros e da EPS. A IACV de 3 fios recebe PWM low-side (A12). MAP e TPS são 0–5 V, com 5 V de um regulador nosso, não de um pino do ESP. CLT e IAT são termistores com pull-up de 3,3 V e proteção, sem segundo divisor. CKP (A7) e CMP/TDC (A26) são Hall de 3 fios segundo o manual, com pull-up de 3,3 V, série e clamp no ESP. Não se compra condicionador de sensor indutivo salvo se a medição desmentir. Os números de pino são do manual e ainda serão conferidos neste carro. Relé não pulsa injetor nem vela. Na mesa, uma lâmpada prova o pulso antes de bico de verdade. PCB própria e esquemático completo da ECU no EasyEDA não são esta etapa. Nada disso foi comprado ainda.

**Cuidado com peça cara.** O S3 e o MOSFET queimam com 12 V no pino errado, polaridade invertida, hot-plug e gate sem proteção. A primeira energização tem fusível, ordem escrita e lâmpada antes de bico de verdade. A tela escolhida em 1º de dezembro de 2026 é a Waveshare ESP32-S3-Touch-LCD-4.3, versão com toque, anúncio do AliExpress. Nada foi comprado. O Celso ainda confirma o LVGL nessa placa. O desenho da tela passa pelo simulador no computador antes de gravar no S3. Simulador não substitui o teste de giro no ESP. Os pinos de boot do ESP32 (0, 1, 2, 3, 5, 12, 14 e 15) não vão para saídas.

**Mapa e tela, no modelo FuelTech.** O mapa é tabela no ESP do motor: rotação por carga, mais correções (aquecimento, ar, partida, bateria, aceleração). A S3 mostra e, quando a edição existir, manda o número de volta. A tela não calcula o bico. Não há site nem API no chip do motor. Programa de PC no estilo FTManager pode existir depois, se o time quiser.

**O que a original fazia além do motor.** A bomba já tem relé no carro; a nossa caixa aterra o comando (E10) e o relé principal (E7). A ventoinha (B6) é saída nossa e é obrigatória no primeiro teste no carro. O conta-giros e a EPS usam o pulso NEP (E26); sem esse pulso a direção elétrica pode cortar a assistência. Não emulamos a rede Honda nem o imobilizador. Se a chave cortar a partida, o mapa não resolve: é o mesmo limite da FuelTech e do Speeduino. Luz, vidro e o resto dos módulos do carro continuam nos módulos deles. O câmbio deste Fit é manual: tirar a central não comanda marcha.

**Voltar atrás.** Não é automático. Chave desligada, nossa caixa sai, Honda volta no mesmo plugue. Isso só existe se a gente não destruir o conector do carro. Cortar o chicote do Fit quebra essa volta.

**Demo visual.** A demo com botões simulados não faz parte do produto.

## O que este recorte deixa de fora, por enquanto

Dá para trazer de volta numa conversa. Hoje não está no caminho:

- controlar o motor por OBD, K-Line ou CAN de diagnóstico;
- uma etapa só de escuta no carro;
- cortar o chicote do Fit ou do Gol;
- uma placa só fazendo motor, tela e Wi-Fi;
- lambda em malha fechada como forma de "aprender o mapa sozinho";
- PCB fabricada no laboratório como primeira entrega de hardware;
- turbo, nitro, controle de tração, datalog de centenas de canais, tunagem remota.

## O que ainda não está decidido porque falta dado

Não é indecisão de arquitetura. É medida que ainda não temos:

- foto, etiqueta e pinagem real dos três plugues da central deste carro;
- conectores de 3 pinos e cores do CKP e do CMP, e a amplitude do pulso com o sensor conectado;
- o desenho real da roda fônica e do alvo do comando (peça do virabrequim 13623-PWA-003). O firmware usa 12+1 como padrão fácil de trocar. 60-2 é do L15A7, não deste motor;
- ohms de um bico, e o número de fios de uma bobina e da IACV;
- se o imobilizador, o painel ou a EPS atrapalham na primeira partida;
- o que o laboratório do Inteli já tem (fonte, fusível, analisador, osciloscópio). A estratégia de 30 de novembro é emprestar o que houver e, com o avanço, comprar o nosso;
- autorização da liga para tirar a central;
- o interruptor de pressão de óleo do VTEC: o diagrama do L15A6 não pede essa entrada. Só se olha se o chicote brasileiro trouxer.

Enquanto isso, o firmware de mesa não espera o plugue.

## Como o trabalho está fatiado

A ordem prática é mesa, proteção, tela, Fit, texto. Os números são os das issues, para achar no GitHub. O detalhe de cada card pode ser reescrito sem mudar este recorte, e o recorte pode ser reescrito sem fingir que o card antigo continua valendo. O plano dos cards foi refeito em 16 de novembro de 2026. Eles não foram relidos um a um depois, então esta lista não inventa título nem ordem nova. O que já é fato de código na `main`: o núcleo em `src/firmware/common`, a HMI e o protocolo UART (PRs #193, #194 e #197). Hardware (1.4) e compras ainda não aconteceram.

1. **1.4 Hardware.** Conector do lado da caixinha, condicionamento 12 V para 3,3 V, estágio de potência comprado, relé e lâmpada, adaptador, procedimento de ligar, simulação do MOSFET, proteção do S3.
2. **1.5 Firmware do motor.** Timers, giro na mesa, pots, mapas, tempo de bico, quatro saídas de bancada, avanço, UART, teste de não perder dente, tabelas na RAM, testes de conta no computador.
3. **1.7 e 1.6 Interface.** Primeiro o painel no simulador e na S3, alertas e log. Depois edição de célula, grades de combustível e ignição, correções, ficha do motor, gravação na flash.
4. **1.8 Segurança.** Falha de sensor, mapa de emergência, watchdog, corte da bomba sem sincronismo, e o ensaio de devolver a Honda.
5. **1.9 No Fit.** Plano, lâmpada na mesa, pátio, rua. Rua só depois do pátio.
6. **1.10 Documentação.** Alinhar o site a este recorte, inclusive tirar OBD como caminho de controle.

A feature 1.3 (estudo de hardware) não foi reaberta.

## Como mudar

Se um ensaio, uma pinagem ou uma conversa mostrar que um item daqui está errado, a equipe combina o novo recorte, atualiza este arquivo e ajusta as issues que dependem dele. A atualização fica no repositório, visível para quem for ler depois. Mudança calada no código ou no carro, sem o time ciente e sem este texto atualizado, não vale.

</div>
