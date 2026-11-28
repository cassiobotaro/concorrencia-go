---
title: "🛑 Cancelamento"
weight: 1
description: "Como saber que a gorrotina parou e como juntar vários motivos de parada em um só."
apelidos:
  - nome: "shutdown com ack"
    ancora: "-parada-com-confirmação"
  - nome: "graceful stop"
    ancora: "-parada-com-confirmação"
  - nome: "or-channel"
    ancora: "-combinar-sinais-de-parada-or-channel"
---

# 🛑 Cancelamento

Os geradores dos outros exemplos já recebem um `context.Context` e saem quando ele é cancelado. O motivo é o vazamento. Uma gorrotina bloqueada em um canal que ninguém mais vai ler nunca termina, o coletor de lixo não recolhe gorrotinas, e a memória e os recursos que ela segura ficam presos até o fim do programa. Em um servidor que roda por meses, isso é um vazamento de memória.

Desde o Go 1.27 dá para encontrar essas gorrotinas sem ligar nada. O perfil `goroutineleak`, do pacote `runtime/pprof`, lista as que estão bloqueadas em um canal ou em algo do pacote `sync`, como mutex e `WaitGroup`, que nenhuma gorrotina viva alcança. Com os _handlers_ do `net/http/pprof` instalados, ele aparece também em `/debug/pprof/goroutineleak`. No Go 1.26 o perfil já existia, mas era experimental e pedia `GOEXPERIMENT=goroutineleakprofile`. Ele não vê tudo: uma gorrotina parada em leitura de arquivo, em rede ou em chamada de sistema nunca conta como vazada. O [artigo](https://go.dev/blog/goroutine-leak-profiles) que apresenta o perfil explica como ele decide o que vazou.

Para ir mais fundo em `context`, veja [este repositório](https://github.com/cassiobotaro/contexto) e a segunda metade do artigo sobre [_pipelines_](https://go.dev/blog/pipelines).

As duas palestras que mais aparecem neste material, a de Rob Pike (2012) e a de Sameer Ajmani (2013), são anteriores ao pacote `context`, que só entrou na biblioteca padrão no Go 1.7, em 2016. Foi o próprio Ajmani quem o apresentou, no [post](https://go.dev/blog/context) de julho de 2014. O que o `context` padronizou foi uma única técnica das palestras: o canal `quit`, fechado para avisar todo mundo de uma vez. É o `ctx.Done()`. O resto continua sem substituto, porque o contexto leva o sinal em um sentido só, de quem chama para quem é chamado, e nunca traz resultado de volta. O laço `for` com `select` e estado local, o canal de resposta que confirma a parada com um erro e o canal `nil` que desliga um `case` são escritos à mão hoje do mesmo jeito que em 2013.

Os dois padrões deste capítulo tratam do que vem depois de mandar parar: como saber que a gorrotina parou e como juntar vários motivos de parada em um só. O [heartbeat](batimento.md) cuida do caso em que ninguém mandou. Os exemplos mostram a forma com `context`, que é a que você vai encontrar em código de hoje, e citam a das palestras onde ela ajuda a entender o que o `context` faz por dentro.

Os dois padrões dividem o mesmo `main`, em [`cancelamento.go`](../../../cancelamento/cancelamento.go).

{{< codigo "cancelamento/cancelamento.go" "main" >}}

{{< saida "cancelamento" >}}

## 🤝 Parada com confirmação

Mandar "pare" não garante que a gorrotina já parou. Se ela precisa liberar recursos antes de sair (fechar arquivos, encerrar conexões), quem pediu a parada deve esperar a confirmação.

**Também conhecido como:** _shutdown_ com _ack_, _graceful stop_.

Nas palestras isso era feito à mão. Rob Pike, em [Go Concurrency Patterns](https://go.dev/talks/2012/concurrency.slide), reaproveita o canal `quit`: quem quer parar envia "pare", a gorrotina faz a limpeza e responde no mesmo canal. Sameer Ajmani, em [Advanced Go Concurrency Patterns](https://go.dev/talks/2013/advconc.slide), usa [requisição e resposta](../conversa/requisicao_resposta.md): o método `Close` envia um canal de resposta por um `chan chan error` e espera nele, e a gorrotina faz a limpeza e responde com o erro, se houver. Nos dois, o pedido desce e a resposta sobe pelo mesmo mecanismo.

O `context` faz só a metade de baixo. Ele leva o sinal de quem chama para quem é chamado e nunca traz nada de volta. Para a metade de cima, o costume hoje é juntar o `context` com um `errgroup`, o mesmo pacote visto na [variante do semáforo](../ritmo/semaforo.md#e-com-errgroup). A gorrotina roda dentro de `g.Go`, faz a limpeza ao ver `ctx.Done()` e devolve o erro. Quem quer parar chama `cancel()` e depois `g.Wait()`, que bloqueia até a gorrotina retornar e entrega esse erro. É o `Close` de Ajmani em duas chamadas, sem canal de resposta escrito à mão.

O [exemplo](../../../cancelamento/context_errgroup.go) faz isso: o gerador libera os recursos, e só então o programa segue. O `time.Sleep` dentro de `limpeza` é andaime, está ali para a liberação levar tempo visível.

{{< diagrama nome="cancelamento" legenda="O pedido de parada vai pelo contexto, e a confirmação volta pelo errgroup." >}}

{{< codigo "cancelamento/context_errgroup.go" "tagarelaComContext" "limpeza" "paradaComErrgroup" >}}

Quando a confirmação precisa carregar mais do que um erro, o canal de resposta continua sendo a forma. `context.WithCancelCause`, que existe desde o Go 1.20, deixa quem cancela dizer o motivo, lido do outro lado com `context.Cause(ctx)`. Isso é informação descendo, de quem cancela para quem é cancelado, e não substitui a confirmação.

O exemplo está em [`context_errgroup.go`](../../../cancelamento/context_errgroup.go), e [`cancelamento.go`](../../../cancelamento/cancelamento.go) tem o `main` que roda os dois exemplos da pasta.

## 🧩 Combinar sinais de parada (or-channel)

Às vezes uma gorrotina deve parar quando _qualquer um_ de vários sinais chegar: o contexto da requisição, um sinal do sistema operacional, um prazo global. Em 2017, quando o livro citado abaixo saiu, cada um desses era um canal diferente, e a resposta era combinar os canais em um só.

**Também conhecido como:** _or-channel_. Não confunda com o _or-done-channel_, do mesmo livro citado abaixo, que é outra técnica. Ele embrulha a leitura de um canal para que ela também respeite um sinal de parada.

Hoje os três são contextos. O da requisição sempre foi, um _handler_ HTTP recebe `r.Context()`. O prazo é `context.WithTimeout`. E desde o Go 1.16, `signal.NotifyContext` devolve um contexto cancelado quando o sinal do sistema chega. Quando as origens são contextos, a resposta é derivar um do outro. O filho é cancelado quando o pai é, e a gorrotina fica com um único `case`, o `ctx.Done()`. A primeira metade do [exemplo](../../../cancelamento/qualquer.go) faz isso com as três origens. Quando pai e filho têm prazo, vale o mais curto: o filho só encurta o prazo do pai, nunca estende. E chamar `cancel()` mais de uma vez é seguro, só a primeira chamada faz efeito.

{{< codigo "cancelamento/qualquer.go" "trabalharAte" "combinarSinais" >}}

O que sobra para combinar à mão é o que não é contexto: o canal `pronto` de outra gorrotina, a saída de um gerador, qualquer `chan struct{}` fechado como sinal. A função `qualquer` combina esses canais em um só, que é fechado quando o primeiro deles fechar. Na segunda metade do exemplo, a gorrotina para quando o contexto acabar ou quando um colega terminar, o que vier primeiro.

{{< diagrama nome="qualquer" legenda="A saída de qualquer fecha quando o primeiro dos canais de entrada fecha. No exemplo é colegaTerminou, aos 150ms, bem antes do prazo de um segundo do contexto." >}}

{{< codigo "cancelamento/qualquer.go" "qualquer" >}}

A implementação usa uma gorrotina por canal de entrada, e a primeira a ser acordada fecha a saída. Ela toma dois cuidados. O primeiro é o `sync.Once`, que garante um único `close` mesmo que dois sinais cheguem juntos, já que fechar um canal duas vezes causa _panic_. O segundo é que cada gorrotina também observa a própria saída. Assim, quando um sinal vence, as demais terminam em vez de vazarem esperando canais que talvez nunca fechem.

Existem alternativas. Para duas ou três origens, um `select` explícito é o mais claro. Para o caso geral há a versão recursiva, que divide a lista ao meio, e o `reflect.Select`. As duas funcionam, mas são mais engenhosas do que claras, e os Go Proverbs lembram que "_Clear is better than clever_" e "_Reflection is never clear_". Para o sentido inverso, ligar um contexto a algo que não entende contextos, `context.AfterFunc(ctx, f)` roda `f` quando o contexto é cancelado, desde o Go 1.21.

De onde vem isso? Sinalizar a parada fechando um canal aparece no artigo sobre [_pipelines_](https://go.dev/blog/pipelines), com o canal `done`, e na palestra [Advanced Go Concurrency Patterns](https://go.dev/talks/2013/advconc.slide), de Sameer Ajmani (2013), cujo código fecha um canal `quit` para encerrar as gorrotinas do `Merge`. Nenhum dos dois combina vários sinais em um só. O _or-channel_, com esse nome, é do livro _Concurrency in Go_, de Katherine Cox-Buday (O'Reilly, 2017, capítulo 4), que usa a versão recursiva.

O exemplo está em [`qualquer.go`](../../../cancelamento/qualquer.go), e [`cancelamento.go`](../../../cancelamento/cancelamento.go) tem o `main` que roda os dois exemplos da pasta.
