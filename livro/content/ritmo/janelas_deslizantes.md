---
title: "🪟 Janela deslizante"
weight: 5
description: "Uma fila de tamanho fixo descarta o valor mais antigo quando o consumidor não acompanha."
apelidos:
  - "drop-oldest buffer"
---

# 🪟 Janela deslizante

Uma janela deslizante (_sliding window_) impede que um leitor lento trave um escritor rápido. É a resposta oposta à da [contrapressão](backpressure.md): em vez de o produtor esperar, os valores mais antigos são descartados. A ordem das entregas é mantida, mas um consumidor lento perde os valores que já saíram da janela.

**Também conhecido como:** _drop-oldest buffer_. Evite tratar _ring buffer_ como sinônimo. O _ring buffer_ é uma forma de armazenar os dados, enquanto a janela deslizante é a regra de descarte, em que sai sempre o mais antigo.

No exemplo, o produtor envia um valor por segundo e o consumidor leva quatro segundos para processar cada um. A janela guarda três valores, então, à medida que ela desliza, os mais antigos são descartados.

{{< diagrama nome="janelas_deslizantes" legenda="Um momento da execução mostrada abaixo: o 6 chega com a janela cheia, e o 3, o mais antigo, sai para ele entrar." >}}

{{< codigo "janelas_deslizantes/janelas_deslizantes.go" "sequenciaNumeros" "leitorLento" "main" >}}

{{< execucao >}}
Produtor: Enviou 1
Janela Deslizante: Enviou 1 para o consumidor.
Consumidor: Recebeu 1
Produtor: Enviou 2
Produtor: Enviou 3
Produtor: Enviou 4
Consumidor: Recebeu 2
Janela Deslizante: Enviou 2 para o consumidor.
Produtor: Enviou 5
Produtor: Enviou 6
Janela Deslizante: Buffer cheio, descartou 3 para adicionar 6.
Produtor: Enviou 7
Janela Deslizante: Buffer cheio, descartou 4 para adicionar 7.
Produtor: Enviou 8
Janela Deslizante: Buffer cheio, descartou 5 para adicionar 8.
Consumidor: Recebeu 6
Janela Deslizante: Enviou 6 para o consumidor.
Produtor: Enviou 9
Produtor: Enviou 10
Janela Deslizante: Buffer cheio, descartou 7 para adicionar 10.
Consumidor: Recebeu 8
Janela Deslizante: Enviou 8 para o consumidor.
Consumidor: Recebeu 9
Janela Deslizante: Enviou 9 para o consumidor.
Consumidor: Recebeu 10
Janela Deslizante: Enviou 10 para o consumidor.
Fim da execução.
{{< /execucao >}}

Para fazer a janela deslizante, uma única gorrotina é dona de todo o estado (uma fila com tamanho máximo fixo) e usa um `select` para reagir ao que acontecer primeiro. Se chega um valor da entrada, ele entra na fila, e o mais antigo é descartado caso ela esteja cheia. Se o consumidor está pronto para receber, o primeiro da fila é enviado.

{{< codigo "janelas_deslizantes/janelas_deslizantes.go" "janelaDeslizante" >}}

O truque aqui é o canal `nil`, visto no [fan-in com select](../forma/fan_in.md#fan-in-com-uma-gorrotina-e-select). Como um `case` cujo canal é `nil` nunca é escolhido, dá para ligar e desligar cada `case` conforme o estado da fila. Quando a fila está vazia, o canal de envio fica `nil` e o `case` de envio é desabilitado, pois não há o que enviar. Quando a entrada é fechada, a variável `entrada` passa a valer `nil` e o `case` de recebimento é desabilitado. Daí em diante só resta esvaziar a fila.

Como só uma gorrotina toca a fila, não há disputa entre produtor e consumidor pelo estado. É a técnica da [gorrotina dona do estado](../conversa/dono_do_estado.md). Uma versão anterior deste exemplo usava um canal com buffer compartilhado por duas gorrotinas e tinha uma corrida sutil que podia travar o programa.

O exemplo inteiro está em [`janelas_deslizantes.go`](../../../janelas_deslizantes/janelas_deslizantes.go) e o teste em [`exemplo_test.go`](../../../janelas_deslizantes/exemplo_test.go).
