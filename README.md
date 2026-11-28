# 🐹 Concorrência em Go

Este repositório reúne padrões de concorrência em Go. Cada pasta é um programa que você executa e um teste que confere a saída. O texto que explica os padrões é o livro [Concorrência em Go](https://cassiobotaro.github.io/concorrencia-go/), que também existe em [PDF](https://cassiobotaro.github.io/concorrencia-go/concorrencia-go.pdf) e em [EPUB](https://cassiobotaro.github.io/concorrencia-go/concorrencia-go.epub).

## Executar um exemplo

Você precisa do Go 1.27.1 ou mais novo, a versão que o `go.mod` declara.

Na raiz do repositório, execute a pasta do padrão:

```sh
go run ./pipeline/
```

O programa imprime os números de 1 a 10 multiplicados por quatro:

```text
valor: 4
valor: 8
valor: 12
valor: 16
valor: 20
valor: 24
valor: 28
valor: 32
valor: 36
valor: 40
```

Para rodar os testes de todas as pastas com o detector de corrida:

```sh
go test -race ./...
```

## Padrões

Cada item leva ao capítulo do livro e à pasta do programa.

**A forma dos canais**

- [🌍 Olá mundo](https://cassiobotaro.github.io/concorrencia-go/forma/ola_mundo/), em [`ola_mundo/`](./ola_mundo/)
- [🆕 Geradores (generators)](https://cassiobotaro.github.io/concorrencia-go/forma/geradores/), em [`geradores/`](./geradores/)
- [🚧 Trabalhador (worker)](https://cassiobotaro.github.io/concorrencia-go/forma/trabalhador/), em [`trabalhador/`](./trabalhador/)
- [🏭 Pipeline](https://cassiobotaro.github.io/concorrencia-go/forma/pipeline/), em [`pipeline/`](./pipeline/)
- [📣 Fan-out](https://cassiobotaro.github.io/concorrencia-go/forma/fan_out/), em [`fan_out/`](./fan_out/)
- [🔀 Tee (broadcast)](https://cassiobotaro.github.io/concorrencia-go/forma/tee/), em [`tee/`](./tee/)
- [⚗️ Fan-in](https://cassiobotaro.github.io/concorrencia-go/forma/fan_in/), em [`fan_in/`](./fan_in/)
- [👷 Grupo de Trabalhadores (pool of workers)](https://cassiobotaro.github.io/concorrencia-go/forma/grupo/), em [`grupo/`](./grupo/)

**Controle de ritmo**

- [🚦 Contrapressão (backpressure)](https://cassiobotaro.github.io/concorrencia-go/ritmo/backpressure/), em [`backpressure/`](./backpressure/)
- [🚥 Semáforo (paralelismo limitado)](https://cassiobotaro.github.io/concorrencia-go/ritmo/semaforo/), em [`semaforo/`](./semaforo/)
- [🎫 Sistema de ticket](https://cassiobotaro.github.io/concorrencia-go/ritmo/ticket/), em [`ticket/`](./ticket/)
- [📦 Processamento em lote (batch processing)](https://cassiobotaro.github.io/concorrencia-go/ritmo/lote/), em [`lote/`](./lote/)
- [🪟 Janela deslizante](https://cassiobotaro.github.io/concorrencia-go/ritmo/janelas_deslizantes/), em [`janelas_deslizantes/`](./janelas_deslizantes/)

**Conversa entre gorrotinas**

- [📨 Requisição e resposta](https://cassiobotaro.github.io/concorrencia-go/conversa/requisicao_resposta/), em [`requisicao_resposta/`](./requisicao_resposta/)
- [🔐 Gorrotina dona do estado](https://cassiobotaro.github.io/concorrencia-go/conversa/dono_do_estado/), em [`dono_do_estado/`](./dono_do_estado/)
- [🛂 Barreira](https://cassiobotaro.github.io/concorrencia-go/conversa/barreira/), em [`barreira/`](./barreira/)
- [🏁 Primeiro a responder](https://cassiobotaro.github.io/concorrencia-go/conversa/primeiro/), em [`primeiro/`](./primeiro/)

**Encerrar e supervisionar**

- [🛑 Cancelamento](https://cassiobotaro.github.io/concorrencia-go/encerramento/cancelamento/), em [`cancelamento/`](./cancelamento/)
- [💓 Heartbeat](https://cassiobotaro.github.io/concorrencia-go/encerramento/batimento/), em [`batimento/`](./batimento/)

**Apêndices**

- [⛓️ Daisy-chain](https://cassiobotaro.github.io/concorrencia-go/apendices/corrente/), em [`corrente/`](./corrente/)

## O livro

O texto do livro fica em [`livro/content/`](./livro/content/), e o Hugo gera o site, o PDF e o EPUB a partir dele. O Hugo lê das pastas deste repositório o código que aparece nos capítulos, então o livro mostra o mesmo código que os testes conferem. [`livro/README.md`](./livro/README.md) explica como gerar o livro e como escrever um capítulo.

## Licença

[CC0 1.0 Universal](./LICENSE).
