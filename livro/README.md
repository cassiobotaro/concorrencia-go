# O livro

Esta pasta é a fonte do livro [Concorrência em Go](https://cassiobotaro.dev/concorrencia-go/). O [Hugo](https://gohugo.io/), com o tema [hugo-book](https://github.com/alex-shpak/hugo-book), gera o site. O script `ebook.sh` gera o PDF e o EPUB.

## Pré-requisitos

- Hugo 0.158 ou mais novo, o mínimo que o tema exige. O workflow usa a 0.170.1.
- Go, que o Hugo usa para baixar o tema declarado em `go.mod`.
- Chrome ou Chromium, para o PDF.
- [pandoc](https://pandoc.org/) 3 ou mais novo, para o EPUB.

Rode todos os comandos de dentro de `livro/`.

## Ver o livro enquanto escreve

```sh
hugo server
```

O Hugo publica o livro em `http://localhost:1313/concorrencia-go/` e recarrega a página quando você salva um capítulo ou um `.go` do repositório.

## Gerar o site, o PDF e o EPUB

```sh
hugo
./ebook.sh
```

O `hugo` escreve o site em `public/`, e nele a página `public/livro.html`, que tem o livro inteiro. O `ebook.sh` lê essa página e escreve `public/concorrencia-go.pdf` e `public/concorrencia-go.epub`. Sem o pandoc, o `ebook.sh` gera o PDF e termina com erro.

O workflow [`livro.yml`](../.github/workflows/livro.yml) roda os mesmos dois comandos em todo pull request e publica `public/` no GitHub Pages a cada push na `main`.

## Como a pasta se organiza

| Caminho | O que tem |
|---|---|
| `content/` | A capa (`_index.md`), o prefácio e uma pasta por parte do livro, com um arquivo por capítulo. |
| `layouts/_shortcodes/` | Os shortcodes `codigo`, `saida`, `execucao`, `diagrama`, `sumario` e `apelidos`. |
| `layouts/_markup/` | Os render hooks que resolvem os links e, na página única, renumeram os títulos. |
| `layouts/home.livro.html` | O modelo da página única, de onde saem o PDF e o EPUB. |
| `diagramas.py` | O script que gera os desenhos dos capítulos. |
| `assets/diagramas/` | Os desenhos, em SVG. |
| `assets/styles/` | O estilo do PDF (`livro.css`), os ajustes do site (`custom.css`) e as cores do código (`chroma-*.css`). |
| `ebook/` | A capa, o estilo e o filtro do pandoc para o EPUB. |

## Escrever um capítulo

1. Crie `content/<parte>/<pasta>.md`, com o mesmo nome da pasta do programa na raiz do repositório.
2. Comece o arquivo com o front matter:

   ```yaml
   ---
   title: "🏭 Pipeline"
   weight: 4
   description: "Estágios encadeados por canais, cada um transformando o que recebe."
   apelidos:
     - "cadeia de estágios"
   ---
   ```

   O `weight` é a posição do capítulo dentro da parte. A `description` aparece na capa e na abertura da parte. Os `apelidos` entram no apêndice "Também conhecido como".

3. Abra o texto com um título de nível 1 igual ao `title`. O tema não escreve o título.
4. Defina o padrão no primeiro parágrafo e ponha a linha `**Também conhecido como:**` logo depois dele.
5. Mostre o código com os shortcodes da seção seguinte, em vez de copiá-lo para o texto.
6. Rode `hugo` e confira que o build passa.

### Mostrar código e saída

O shortcode `codigo` mostra um arquivo `.go` do repositório, ou só as declarações que você nomear:

```text
{{< codigo "pipeline/pipeline.go" >}}
{{< codigo "pipeline/pipeline.go" "dobro" "main" >}}
```

Cada nome é uma função, um método ou um tipo de nível superior do arquivo. O trecho vem com o comentário de documentação da declaração.

O shortcode `saida` mostra o que o programa imprime, lido do `exemplo_test.go` da pasta:

```text
{{< saida "pipeline" >}}
```

Use `saida` só quando o teste confere a saída em ordem, com `// Output:` ou com `saida.Conferir`. Um teste que confere sem ordem guarda as linhas ordenadas, e não como o programa as imprime.

Quando a saída muda de uma execução para outra, execute o programa e cole o resultado no shortcode `execucao`:

```text
{{< execucao >}}
id: 3 processando valor: 1
id: 1 processando valor: 2
{{< /execucao >}}
```

Nenhum teste confere o conteúdo de `execucao`. Ao mudar o programa, execute-o de novo e troque o conteúdo.

### Mostrar um desenho

O shortcode `diagrama` mostra um SVG de `assets/diagramas/`, com uma legenda opcional:

```text
{{< diagrama nome="pipeline" legenda="Cada caixa é uma gorrotina e cada seta é um canal." >}}
```

O script `diagramas.py` gera os SVGs, e é ele a fonte dos desenhos. Para mudar ou criar um desenho:

1. Em `diagramas.py`, edite a função do desenho, ou escreva uma nova e acrescente-a à lista do fim do arquivo.
2. Gere os SVGs de novo:

   ```sh
   python3 diagramas.py
   ```

3. Envie o script e os SVGs no mesmo commit. O workflow falha quando os SVGs do repositório diferem dos que o script gera.

Cada desenho repete valores e tempos do programa do capítulo, e nenhum teste confere isso. Ao mudar um exemplo, confira o desenho dele.

### Escrever links

Escreva o link para outro capítulo como o caminho relativo do arquivo, e o link para um arquivo do repositório como o caminho relativo até ele:

```markdown
[gerador](geradores.md)
[variante do semáforo](../ritmo/semaforo.md#e-com-errgroup)
[`pipeline.go`](../../../pipeline/pipeline.go)
```

O render hook troca o primeiro tipo pela URL do capítulo e o segundo pelo link para o arquivo no GitHub. Os ids dos títulos são os mesmos do GitHub, então a âncora de uma seção é a que o GitHub mostra.

### O que derruba o build

O `hugo` termina com erro, e diz o arquivo e a linha, quando:

- um `codigo` nomeia um arquivo ou uma declaração que não existe;
- um `saida` aponta para um teste que não confere a saída em ordem;
- um link aponta para um capítulo ou um `.go` que não existe.

Por isso, renomear uma função sem ajustar o capítulo quebra o pull request.

## Atualizar as cores do código

O próprio Hugo gera `assets/styles/chroma-claro.css` e `chroma-escuro.css`. Para trocar o estilo, gere os dois de novo:

```sh
hugo gen chromastyles --style=github > assets/styles/chroma-claro.css
{ echo '@media (prefers-color-scheme: dark) {'; hugo gen chromastyles --style=github-dark; echo '}'; } > assets/styles/chroma-escuro.css
```
