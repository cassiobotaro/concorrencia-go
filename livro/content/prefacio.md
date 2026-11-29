---
title: "📖 Prefácio"
weight: 1
description: "De onde vem a concorrência de Go, o que o livro espera que você já saiba e como executar os exemplos."
---

# 📖 Prefácio

Go é fundamentada no CSP (Communicating sequential processes) de Tony Hoare: os dados são compartilhados enviando mensagens por canais. No CSP de Hoare, e em Erlang, a mensagem vai direto para um processo, pelo nome. Go vem do ramo de Newsqueak, Alef e Limbo, em que o canal é um valor de primeira classe: pode ser guardado em variável, passado como parâmetro e até enviado por outro canal. Rob Pike compara com arquivos: em Erlang é como escrever pelo nome do arquivo, em Go é por um descritor.

[Concorrência não é paralelismo](https://go.dev/blog/waza-talk). Concorrência é compor computações independentes, uma forma de estruturar o programa. Paralelismo é executá-las ao mesmo tempo. Um programa concorrente roda em um único processador, e um bem estruturado costuma paralelizar bem quando há mais de um.

O texto parte do princípio de que você conhece gorrotinas, canais, `select` e `sync.WaitGroup`. Se alguma dessas peças for nova, passe antes pelo [Tour of Go](https://go.dev/tour/concurrency/1), pelo [Go by Example](https://gobyexample.com/goroutines) e pelo [Effective Go](https://go.dev/doc/effective_go#concurrency). Para revisar todas, um capítulo por peça, há o livro [Go Concurrency Distilled](https://antonz.org/go-concurrency-distilled/). Para ir mais fundo em `context`, veja [este repositório](https://github.com/cassiobotaro/contexto).

Os `fmt.Print` dos exemplos existem só para você enxergar a execução e não fazem parte dos padrões.

Cada capítulo corresponde a uma pasta do [repositório](https://github.com/cassiobotaro/concorrencia-go), e cada pasta é um programa independente, que você executa com `go run ./pipeline/`. O código que aparece no texto vem direto dessas pastas. Cada pasta tem um `exemplo_test.go` que confere a saída. Os testes servem de base para escrever os seus: os que não dependem do relógio são funções `Example`, e os que dormem ou têm prazo rodam dentro de `synctest.Test`, com o relógio falso. Para rodar tudo com o detector de corrida, use `go test -race ./...`.

Os mesmos padrões aparecem com outros nomes em livros e artigos, por isso cada capítulo traz uma linha "Também conhecido como", e um [apêndice](apendices/apelidos.md) reúne todos esses nomes. "Produtor" e "consumidor" são papéis, não padrões, e quase todo exemplo tem os dois. Aparecem como nomes alternativos de [Geradores](forma/geradores.md) e [Trabalhador](forma/trabalhador.md) porque nesses dois cada papel aparece sozinho.
