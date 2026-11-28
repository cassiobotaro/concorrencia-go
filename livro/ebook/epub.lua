-- Filtro do pandoc para o EPUB. Ajusta o que a página única traz pensando no
-- PDF e o leitor de e-book precisa diferente.

-- O Hugo marca todo bloco de código com a classe "chroma", que o pandoc não
-- conhece como linguagem. Sem ela, o bloco sai limpo; os de Go ganham a classe
-- certa em Div, abaixo.
function CodeBlock(bloco)
  if bloco.classes:includes("chroma") then
    bloco.classes = {}
    bloco.attributes = {}
  end
  -- O ebook.sh chama o pandoc com --preserve-tabs, e a troca é feita aqui:
  -- a conversão do próprio pandoc deixava o primeiro nível com 3 espaços.
  bloco.text = bloco.text:gsub("\t", "    ")
  return bloco
end

function Div(div)
  -- A capa e o sumário da página única são do PDF. No EPUB, o pandoc gera a
  -- folha de rosto e o sumário.
  if div.classes:includes("so-pdf") then
    return {}
  end
  -- O shortcode `codigo` só mostra Go; com a classe, o pandoc realça o bloco.
  if div.classes:includes("codigo") then
    return div:walk({
      CodeBlock = function(bloco)
        bloco.classes = { "go" }
        return bloco
      end,
    })
  end
end
