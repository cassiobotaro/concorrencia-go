#!/usr/bin/env bash
# Gera o PDF e o EPUB do livro a partir da página única que o Hugo escreve em
# public/livro.html, e os deixa em public/, para saírem junto com o site.
#
# Uso, de dentro de livro/:
#   hugo && ./ebook.sh
#
# Precisa do Chrome (ou Chromium) para o PDF e para a capa, e do pandoc para o
# EPUB. Sem o pandoc, gera só o PDF e termina com erro.
#
# CHROME        caminho do navegador, quando ele não está no PATH.
# CHROME_FLAGS  opções a mais. O workflow passa --no-sandbox por aqui, para
#               não depender do sandbox do Chrome no runner.
set -euo pipefail
cd "$(dirname "$0")"

pagina=public/livro.html
destino=public/concorrencia-go

if [[ ! -f $pagina ]]; then
  echo "ebook.sh: falta $pagina; rode 'hugo' antes" >&2
  exit 1
fi

chrome=${CHROME:-}
for candidato in google-chrome chromium chromium-browser; do
  [[ -n $chrome ]] && break
  chrome=$(command -v "$candidato" || true)
done
if [[ -z $chrome ]]; then
  echo "ebook.sh: não achei o Chrome nem o Chromium; aponte CHROME para o navegador" >&2
  exit 1
fi

temporario=$(mktemp -d)
trap 'rm -rf "$temporario"' EXIT

# $CHROME_FLAGS sem aspas de propósito: são várias opções separadas por espaço.
# shellcheck disable=SC2086
navegador() {
  "$chrome" --headless=new --disable-gpu ${CHROME_FLAGS:-} "$@" > /dev/null 2>&1
}

echo "PDF:  $destino.pdf"
# --generate-pdf-document-outline cria os marcadores do PDF a partir dos títulos.
navegador --no-pdf-header-footer --generate-pdf-document-outline \
  --print-to-pdf="$PWD/$destino.pdf" "file://$PWD/$pagina"

if ! command -v pandoc > /dev/null; then
  echo "ebook.sh: o pandoc não está instalado, então o EPUB não foi gerado" >&2
  exit 1
fi

echo "EPUB: $destino.epub"
# O tamanho da capa é arbitrário: uma página em pé, na proporção 1:1,6.
navegador --hide-scrollbars --force-device-scale-factor=1 --window-size=1600,2560 \
  --screenshot="$temporario/capa.png" "file://$PWD/ebook/capa.html"

titulo=$(sed -n 's:.*<title>\(.*\)</title>.*:\1:p' "$pagina")
autor=$(sed -n 's:.*<meta name="author" content="\([^"]*\)".*:\1:p' "$pagina")

# O filtro tira a capa e o sumário do PDF, e o pandoc gera os do EPUB.
# --split-level=2 põe cada capítulo (título de nível 2) em um arquivo.
# --preserve-tabs entrega os tabs do código ao filtro, que os troca por espaços.
pandoc "$pagina" --from=html --to=epub3 --output="$destino.epub" \
  --metadata title="$titulo" --metadata author="$autor" --metadata lang=pt-BR \
  --metadata toc-title="Sumário" --toc \
  --epub-cover-image="$temporario/capa.png" --css=ebook/epub.css \
  --lua-filter=ebook/epub.lua --preserve-tabs --split-level=2
