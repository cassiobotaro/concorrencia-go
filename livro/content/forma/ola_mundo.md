---
title: "🌍 Olá mundo"
weight: 1
description: "Uma gorrotina envia uma mensagem por um canal e a função principal a recebe."
apelidos:
  - "hello world dos canais"
---

# 🌍 Olá mundo

Um canal liga a função principal a uma gorrotina. É o menor programa concorrente que faz alguma coisa: uma gorrotina envia, a função principal recebe.

**Também conhecido como:** o _hello world_ dos canais, o primeiro exemplo do [Tour of Go](https://go.dev/tour/concurrency/2) e do [Go by Example](https://gobyexample.com/channels).

{{< diagrama nome="ola_mundo" legenda="A gorrotina envia e a função principal recebe. A seta é o canal, e o texto junto dela é o que passa por ele." >}}

{{< codigo "ola_mundo/ola_mundo.go" "main" >}}

{{< saida "ola_mundo" >}}

No exemplo, a função principal fica bloqueada em `<-canal` até a gorrotina enviar "Olá, mundo!". Como o canal não tem buffer, o envio e o recebimento acontecem juntos: nenhum dos dois lados segue em frente sem o outro. Repare que não há `WaitGroup` nem `time.Sleep` para esperar a gorrotina. O recebimento já é a espera.

Quando a função principal retorna, o programa acaba e a gorrotina morre junto. Aqui isso não faz diferença, porque ela já enviou o que tinha a enviar. Nos padrões seguintes faz, e é por isso que quase todos recebem um `context.Context`, como os [geradores](geradores.md), ou fecham um canal para avisar que acabaram, como o [trabalhador](trabalhador.md).

O exemplo inteiro está em [`ola_mundo.go`](../../../ola_mundo/ola_mundo.go) e o teste em [`exemplo_test.go`](../../../ola_mundo/exemplo_test.go).
