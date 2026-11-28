---
title: "🚦 Contrapressão (backpressure)"
weight: 1
description: "A capacidade do canal faz o produtor esperar o consumidor lento, sem descartar nada."
apelidos:
  - "backpressure"
  - "bounded queue (fila limitada)"
---

# 🚦 Contrapressão (backpressure)

Contrapressão (_backpressure_) é o mecanismo pelo qual um consumidor lento faz o produtor diminuir o ritmo, em vez de deixar o trabalho se acumular sem limite. Aqui nada é descartado, e quem espera é o produtor. A resposta oposta é a da [janela deslizante](janelas_deslizantes.md), em que o produtor segue livre e os valores antigos são descartados.

**Também conhecido como:** _backpressure_, _bounded queue_ (fila limitada).

Em Go esse mecanismo já vem embutido nos canais. A capacidade do canal é a folga máxima entre produtor e consumidor. Quando ela acaba, o envio bloqueia. O bloqueio propaga a lentidão do consumidor para trás, etapa por etapa, até chegar em quem gera os dados.

O buffer tira a sincronização entre quem envia e quem recebe, e por isso pede mais cuidado. Os exemplos daqui usam canais sem buffer sempre que podem. O buffer só aparece quando ele é a própria ideia do padrão, como aqui, no [semáforo](semaforo.md) e no [primeiro a responder](../conversa/primeiro.md).

No exemplo, o produtor gera dez valores o mais rápido que consegue e o consumidor leva 200ms para processar cada um. A fila entre eles tem capacidade 3. Os primeiros valores entram de imediato, mas a partir do momento em que a fila enche, cada envio leva cerca de 200ms, que é justamente o ritmo do consumidor. O produtor não tem nenhum código para "esperar o consumidor", ele apenas escreve no canal.

{{< diagrama nome="backpressure" legenda="O momento em que a fila enche: o consumidor ainda processa o 1, os valores 2, 3 e 4 ocupam as três vagas e o envio do 5 espera." >}}

{{< codigo "backpressure/backpressure.go" "produtor" "consumidorLento" "main" >}}

{{< execucao >}}
Produtor: enviou 1
Produtor: enviou 2
Produtor: enviou 3
Produtor: fila cheia ao enviar 4
Consumidor: processando 1
Produtor: enviou 4
Produtor: fila cheia ao enviar 5
Produtor: enviou 5
Consumidor: processando 2
Produtor: fila cheia ao enviar 6
Consumidor: processando 3
Produtor: enviou 6
Produtor: fila cheia ao enviar 7
Consumidor: processando 4
Produtor: enviou 7
Produtor: fila cheia ao enviar 8
Consumidor: processando 5
Produtor: enviou 8
Produtor: fila cheia ao enviar 9
Consumidor: processando 6
Produtor: enviou 9
Produtor: fila cheia ao enviar 10
Produtor: enviou 10
Consumidor: processando 7
Consumidor: processando 8
Consumidor: processando 9
Consumidor: processando 10
Fim da execução em 2s: nada foi descartado, o produtor apenas esperou.
{{< /execucao >}}

Para tornar a espera visível, o produtor faz antes uma tentativa com `select` e `default`, que é a forma de perguntar "dá para enviar agora?" sem bloquear. Se não der, ele avisa que a fila está cheia e faz o envio bloqueante normal. É o mesmo mecanismo da nota abaixo sobre descarte de carga, mas aqui ele só observa e não descarta nada. Sem o `select` o comportamento seria o mesmo, só que em silêncio.

Repare em duas coisas que não acontecem. A memória não cresce, pois a fila tem um teto conhecido, e nenhum valor é perdido. O custo é que o produtor fica bloqueado, e isso precisa ser aceitável para quem está na ponta. Se quem produz é um _handler_ HTTP, por exemplo, bloquear pode significar segurar a conexão do cliente.

> **Quando bloquear não é opção.** Se o produtor não pode esperar, a alternativa é rejeitar o trabalho quando a fila está cheia, com um `select` e `default`. Se o envio não for possível de imediato, a chamada retorna um erro (um servidor devolveria algo como `503` ou `429`). Isso é descarte de carga (_load shedding_). A diferença para a janela deslizante é quem sai perdendo. Na janela é o valor mais antigo. No descarte de carga é o valor novo, que nem chega a entrar. Escolher entre bloquear, descartar o antigo ou rejeitar o novo depende do que o seu sistema pode tolerar. Para limitar a taxa ao longo do tempo, e não o tamanho da fila, veja o [sistema de ticket](ticket.md).

O exemplo inteiro está em [`backpressure.go`](../../../backpressure/backpressure.go) e o teste em [`exemplo_test.go`](../../../backpressure/exemplo_test.go).

## Para conferir

O que muda na saída se a fila tiver dez vagas em vez de três? E o tempo total?

**Resposta.** Nenhuma linha "fila cheia" aparece: os dez valores cabem na fila, e o produtor envia todos sem esperar. O tempo total continua em 2 segundos, porque quem o determina é o consumidor, com 200ms para cada um dos dez valores. A fila maior deixa o produtor livre antes, mas não faz o trabalho andar mais rápido.
