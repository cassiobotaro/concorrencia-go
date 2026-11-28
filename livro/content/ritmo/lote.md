---
title: "📦 Processamento em lote (batch processing)"
weight: 4
description: "Itens que chegam um a um são agrupados por tamanho, por tempo ou sob demanda."
apelidos:
  - "batching"
  - "micro-batching"
---

# 📦 Processamento em lote (batch processing)

Um processamento em lote (_batch processing_) agrupa itens que chegam um por um, para que o consumidor os processe em blocos. Um canal de descarga força o envio do lote antes de ele encher, e um canal de conclusão avisa quando o último lote foi processado.

**Também conhecido como:** _batching_, _micro-batching_.

Na prática: em vez de gravar cada item no banco assim que ele chega, o programa junta 100 itens, ou 100ms de itens, e grava tudo em uma requisição só.

No exemplo, o lote tem capacidade para três itens. Quando o terceiro chega, o lote enche e segue para o canal de saída.

Um lote pode ser descarregado de três formas:

- Quando ele enche.
- Quando o `intervalo` passa sem que ele tenha enchido. Isso é feito com um `time.Timer` dentro do `select`, armado quando o primeiro item do lote chega e parado quando o lote sai, e evita que um item fique esperando companhia por tempo indeterminado. Um `time.Ticker` não serviria: ele marca o tempo por conta própria, e um lote começado logo antes do tick sairia quase vazio. Com o `Timer`, todo lote parcial espera o `intervalo` inteiro a partir do primeiro item. O `Stop` ao enviar o lote não drena o canal do `Timer`, e isso só é correto desde o Go 1.23, quando `Stop` e `Reset` passaram a descartar o tick pendente. Antes, se o lote enchesse no mesmo instante do disparo, o tick ficava guardado e o lote seguinte sairia cedo, com um item.
- Sob demanda, pelo canal `descarga`.

{{< codigo "lote/lote.go" "processamentoLotes" >}}

No exemplo, o item 6 é enviado sozinho e sai pelo intervalo de 100ms.

{{< diagrama nome="lote" legenda="Os oito itens do exemplo e o que faz cada lote sair: o lote enche, a descarga é pedida, o intervalo de 100ms passa, a entrada é fechada." >}}

{{< codigo "lote/lote.go" "req" "processar" "processadorLotes" "main" >}}

{{< saida "lote" >}}

Repare que, depois de enviar um lote, o código cria um novo _slice_ em vez de reaproveitar o anterior com `buf[:0]`. O consumidor pode ainda estar lendo o lote enviado, e reutilizar o mesmo _array_ de apoio sobrescreveria dados em uso. Parece uma otimização óbvia, mas quebraria o programa.

Se a entrada for fechada com itens no buffer, o lote parcial ainda é enviado.

O exemplo inteiro está em [`lote.go`](../../../lote/lote.go) e o teste em [`exemplo_test.go`](../../../lote/exemplo_test.go).
