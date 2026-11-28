---
title: "A forma dos canais"
weight: 2
bookFlatSection: true
---

# A forma dos canais

Os primeiros padrões tratam da forma dos canais entre as gorrotinas. Mostram quem escreve e quem lê, e como os valores se dividem, se copiam e se juntam no caminho.

Os três primeiros capítulos apresentam as peças: um canal entre duas gorrotinas, uma gorrotina que só escreve e uma que só lê. Os outros cinco combinam essas peças, e o que muda de um para o outro é o caminho de cada valor:

| Padrão | Canais | Cada valor vai para |
|---|---|---|
| Pipeline | um de entrada e um de saída por estágio | o estágio seguinte |
| Fan-out | um, lido por vários trabalhadores | um só trabalhador |
| Tee | um de entrada e vários de saída | todas as saídas |
| Fan-in | vários de entrada e um de saída | a saída única |
| Grupo de trabalhadores | um de entrada e um de saída, com os trabalhadores no meio | um só trabalhador, e o resultado para a saída única |

{{% sumario %}}
