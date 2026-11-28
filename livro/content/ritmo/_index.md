---
title: "Controle de ritmo"
weight: 3
bookFlatSection: true
---

# Controle de ritmo

Estes padrões controlam o ritmo do trabalho: quanto espera na fila, quanto executa ao mesmo tempo, quanto começa por intervalo de tempo e o que acontece quando o consumidor não acompanha o produtor.

| Padrão | O que controla | O que acontece no limite |
|---|---|---|
| Contrapressão | quantos valores esperam na fila | o produtor espera, e nada é descartado |
| Semáforo | quantas tarefas executam ao mesmo tempo | a tarefa espera uma vaga |
| Sistema de ticket | quantos trabalhos executam por intervalo de tempo | o trabalhador espera o próximo ticket |
| Processamento em lote | quantos itens seguem juntos para o consumidor | o lote sai quando enche, quando o intervalo passa ou sob demanda |
| Janela deslizante | quantos valores ficam guardados | o valor mais antigo é descartado |

{{% sumario %}}
