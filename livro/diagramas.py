#!/usr/bin/env python3
"""Gera os desenhos dos capítulos em assets/diagramas/, um SVG por desenho.

Uso, de dentro de livro/:

    python3 diagramas.py

Este arquivo é a fonte dos desenhos: os SVGs são gerados e vão para o
repositório junto, para o Hugo não depender do Python. Para mudar ou criar um
desenho, edite a função dele aqui e rode o script de novo.

Cada desenho repete valores e tempos do programa do capítulo. Nenhum teste
confere isso: ao mudar um exemplo, confira o desenho dele.
"""
from pathlib import Path

DESTINO = Path(__file__).parent / "assets" / "diagramas"
LARGURA = 680
ALTURA_NO = 36

# Largura de um caractere da fonte de largura fixa, em px, para os dois tamanhos
# usados. As caixas e os rótulos são dimensionados por ela, e é por isso que
# todo texto dos desenhos usa fonte de largura fixa.
CHAR_NOME = 8.43  # 14px
CHAR_NOTA = 7.22  # 12px

FONTE = '"DejaVu Sans Mono", Menlo, Consolas, monospace'

# As cores escuras são as do tema escuro do site, que segue a preferência do
# sistema; o SVG usa a mesma consulta de mídia para acompanhá-lo.
ESTILO = f"""  <style>
    .fundo {{ fill: #f7f7f7; }}
    .no {{ fill: #ffffff; stroke: #5b6472; stroke-width: 1.5; }}
    .nome {{ font: 14px {FONTE}; fill: #1f2328; text-anchor: middle; dominant-baseline: central; }}
    .canal {{ fill: none; stroke: #0550ae; stroke-width: 1.5; }}
    .ponta {{ fill: #0550ae; }}
    .valores {{ font: 12px {FONTE}; fill: #0550ae; }}
    .cheia {{ fill: #dbe9ff; stroke: #0550ae; stroke-width: 1.5; }}
    .nota {{ font: 12px {FONTE}; fill: #57606a; }}
    .eixo {{ fill: none; stroke: #5b6472; stroke-width: 1.5; }}
    .espera {{ fill: none; stroke: #5b6472; stroke-width: 1.5; stroke-dasharray: 4 4; }}
    .ponta-eixo {{ fill: #5b6472; }}
    .alerta {{ fill: none; stroke: #b3261e; stroke-width: 1.5; stroke-dasharray: 5 4; }}
    .ponta-alerta {{ fill: #b3261e; }}
    .texto-alerta {{ font: 12px {FONTE}; fill: #b3261e; }}
    @media (prefers-color-scheme: dark) {{
      .fundo {{ fill: #3b4252; }}
      .no {{ fill: #2e3440; stroke: #d8dee9; }}
      .nome {{ fill: #eceff4; }}
      .canal {{ stroke: #88c0d0; }}
      .ponta, .valores {{ fill: #88c0d0; }}
      .cheia {{ fill: #434c5e; stroke: #88c0d0; }}
      .nota {{ fill: #d8dee9; }}
      .eixo, .espera {{ stroke: #d8dee9; }}
      .ponta-eixo {{ fill: #d8dee9; }}
      .alerta {{ stroke: #d08770; }}
      .ponta-alerta, .texto-alerta {{ fill: #d08770; }}
    }}
  </style>
  <defs>
    <marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path class="ponta" d="M0,0 L10,5 L0,10 z"/>
    </marker>
    <marker id="seta-eixo" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path class="ponta-eixo" d="M0,0 L10,5 L0,10 z"/>
    </marker>
    <marker id="seta-alerta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path class="ponta-alerta" d="M0,0 L10,5 L0,10 z"/>
    </marker>
  </defs>"""

# Ponta de seta de cada classe de linha.
PONTAS = {"canal": "seta", "eixo": "seta-eixo", "espera": "seta-eixo", "alerta": "seta-alerta"}


def largura_no(nome):
    return round(len(nome) * CHAR_NOME + 28)


def num(valor):
    """Número sem casas decimais inúteis, para o SVG ficar legível."""
    return f"{valor:g}"


class Desenho:
    """Acumula os elementos de um SVG. O título vira o texto alternativo da imagem."""

    def __init__(self, titulo, altura):
        self.titulo = titulo
        self.altura = altura
        self.itens = []

    def no(self, nome, x, cy, classe="no"):
        """Caixa com um nome dentro. Devolve o x da borda direita."""
        w = largura_no(nome)
        self.itens.append(
            f'  <rect class="{classe}" x="{num(x)}" y="{num(cy - ALTURA_NO / 2)}" '
            f'width="{w}" height="{ALTURA_NO}" rx="6"/>'
        )
        self.itens.append(f'  <text class="nome" x="{num(x + w / 2)}" y="{num(cy)}">{nome}</text>')
        return x + w

    def celula(self, texto, x, y, w=44, h=36, classe="cheia"):
        """Retângulo de canto vivo com um texto: uma vaga de fila, um item, uma tarefa."""
        self.itens.append(f'  <rect class="{classe}" x="{num(x)}" y="{num(y)}" width="{w}" height="{h}"/>')
        if texto:
            self.itens.append(f'  <text class="nome" x="{num(x + w / 2)}" y="{num(y + h / 2)}">{texto}</text>')

    def linha(self, x1, y1, x2, y2, classe="canal", ponta=True):
        """Reta quando y1 == y2 ou x1 == x2; senão, uma curva que sai e chega na horizontal."""
        if y1 == y2 or x1 == x2:
            d = f"M{num(x1)},{num(y1)} L{num(x2)},{num(y2)}"
        else:
            meio = num((x1 + x2) / 2)
            d = f"M{num(x1)},{num(y1)} C{meio},{num(y1)} {meio},{num(y2)} {num(x2)},{num(y2)}"
        fim = f' marker-end="url(#{PONTAS[classe]})"' if ponta else ""
        self.itens.append(f'  <path class="{classe}" d="{d}"{fim}/>')

    def texto(self, conteudo, x, y, classe="nota", ancora="middle"):
        self.itens.append(
            f'  <text class="{classe}" x="{num(x)}" y="{num(y)}" text-anchor="{ancora}">{conteudo}</text>'
        )

    def ponto(self, x, y, classe="ponta", raio=3):
        self.itens.append(f'  <circle class="{classe}" cx="{num(x)}" cy="{num(y)}" r="{raio}"/>')

    def salvar(self, nome):
        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {self.altura}" '
            f'width="{LARGURA}" height="{self.altura}" role="img">',
            f"  <title>{self.titulo}</title>",
            ESTILO,
            f'  <rect class="fundo" width="{LARGURA}" height="{self.altura}" rx="6"/>',
            *self.itens,
            "</svg>",
            "",
        ]
        (DESTINO / f"{nome}.svg").write_text("\n".join(svg))


# --- Parte 1: a forma dos canais ---------------------------------------------


def ola_mundo():
    d = Desenho("Olá mundo: uma gorrotina envia Olá, mundo! por um canal e main recebe", 84)
    cy = 48
    x_main = 500
    direita = d.no("go func()", 118, cy)
    d.linha(direita + 2, cy, x_main - 2, cy)
    d.texto('canal: "Olá, mundo!"', (direita + x_main) / 2, cy - 8, "valores")
    d.no("main", x_main, cy)
    d.salvar("ola_mundo")


def geradores():
    d = Desenho(
        "Geradores: sequenciaNumeros envia os valores a main por um canal, "
        "e main cancela o gerador pelo contexto",
        116,
    )
    cy = 58
    x_main = 500
    direita = d.no("sequenciaNumeros", 118, cy)
    meio = (direita + x_main) / 2
    d.linha(direita + 2, cy - 9, x_main - 2, cy - 9)
    d.texto("1 2 3 ...", meio, cy - 18, "valores")
    d.linha(x_main - 2, cy + 9, direita + 2, cy + 9, "espera")
    d.texto("ctx: cancelar()", meio, cy + 28)
    d.no("main", x_main, cy)
    d.salvar("geradores")


def trabalhador():
    d = Desenho(
        "Trabalhador: main envia os valores pelo canal entrada, "
        "e o canal pronto é fechado quando o trabalhador termina",
        116,
    )
    cy = 58
    x_trabalhador = 470
    direita = d.no("main", 98, cy)
    meio = (direita + x_trabalhador) / 2
    d.linha(direita + 2, cy - 9, x_trabalhador - 2, cy - 9)
    d.texto("entrada: 0 1 2 ... 9", meio, cy - 18, "valores")
    d.linha(x_trabalhador - 2, cy + 9, direita + 2, cy + 9, "espera")
    d.texto("pronto: fechado no fim", meio, cy + 28)
    d.no("trabalhador", x_trabalhador, cy)
    d.salvar("trabalhador")


def pipeline():
    d = Desenho("Pipeline: sequenciaNumeros, dois estágios dobro e main, ligados por canais", 84)
    vao = 96
    total = largura_no("sequenciaNumeros") + 2 * largura_no("dobro") + largura_no("main") + 3 * vao
    cy = 48
    direita = d.no("sequenciaNumeros", (LARGURA - total) // 2, cy)
    for nome, valores in [("dobro", "1 2 3"), ("dobro", "2 4 6"), ("main", "4 8 12")]:
        d.linha(direita + 2, cy, direita + vao - 2, cy)
        d.texto(valores, direita + vao / 2, cy - 8, "valores")
        direita = d.no(nome, direita + vao, cy)
    d.salvar("pipeline")


def fan_out():
    d = Desenho("Fan-out: um canal de sequenciaNumeros lido por três trabalhadores", 190)
    cy = 95
    direita = d.no("sequenciaNumeros", 40, cy)
    garfo = direita + 130
    d.linha(direita + 2, cy, garfo, cy, ponta=False)
    d.texto("1 2 3 4 5 6", (direita + garfo) / 2, cy - 8, "valores")
    d.ponto(garfo, cy)
    x = garfo + 150
    for i, (y, valores) in enumerate([(40, "1 4"), (95, "2 5"), (150, "3 6")]):
        d.linha(garfo, cy, x - 2, y)
        d.texto(valores, x - 36, y + 18 if y > cy else y - 8, "valores")
        d.no(f"trabalhador {i + 1}", x, y)
    d.salvar("fan_out")


def tee():
    d = Desenho("Tee: tee copia cada valor de sequenciaNumeros para os canais saida1 e saida2", 150)
    cy = 75
    direita = d.no("sequenciaNumeros", 30, cy)
    d.linha(direita + 2, cy, direita + 88, cy)
    d.texto("1 2 3", direita + 45, cy - 8, "valores")
    direita = d.no("tee", direita + 90, cy)
    x = direita + 190
    for i, y in enumerate([40, 110]):
        d.linha(direita + 2, cy + (-8 if i == 0 else 8), x - 2, y)
        d.texto(f"saida{i + 1}: 1 2 3", x - 78, y - 8 if i == 0 else y + 18, "valores")
        d.no(f"trabalhador {i + 1}", x, y)
    d.salvar("tee")


def fan_in():
    d = Desenho("Fan-in: três canais de sequenciaNumeros entram em fanin, que tem uma saída lida por main", 190)
    cy = 95
    x_fanin = 40 + largura_no("sequenciaNumeros") + 190
    for y, valores in [(40, "1 2 3"), (95, "11 12 13"), (150, "21 22 23")]:
        direita = d.no("sequenciaNumeros", 40, y)
        # As três setas chegam ao fanin em alturas um pouco diferentes
        d.linha(direita + 2, y, x_fanin - 2, cy + (y - cy) // 7)
        d.texto(valores, direita + 48, y + 18 if y > cy else y - 8, "valores")
    direita = d.no("fanin", x_fanin, cy)
    d.linha(direita + 2, cy, direita + 138, cy)
    d.texto("11 1 21 2 12", direita + 70, cy - 8, "valores")
    d.no("main", direita + 140, cy)
    d.salvar("fan_in")


def grupo():
    d = Desenho(
        "Grupo de trabalhadores: dois trabalhadores leem do mesmo canal de entrada "
        "e escrevem no mesmo canal de saída",
        150,
    )
    cy = 75
    direita = d.no("sequenciaNumeros", 14, cy)
    garfo = direita + 66
    d.linha(direita + 2, cy, garfo, cy, ponta=False)
    d.texto("1 2 3 4", (direita + garfo) / 2, cy - 8, "valores")
    d.ponto(garfo, cy)
    x = garfo + 78
    juncao = x + largura_no("trabalhador 1") + 78
    for i, (y, entra, sai) in enumerate([(40, "1 3", "2 6"), (110, "2 4", "4 8")]):
        y_rotulo = y - 8 if i == 0 else y + 18
        d.linha(garfo, cy, x - 2, y)
        d.texto(entra, x - 26, y_rotulo, "valores")
        direita = d.no(f"trabalhador {i + 1}", x, y)
        d.linha(direita + 2, y, juncao, cy, ponta=False)
        d.texto(sai, direita + 26, y_rotulo, "valores")
    d.ponto(juncao, cy)
    x_main = LARGURA - 14 - largura_no("main")
    d.linha(juncao, cy, x_main - 2, cy)
    d.texto("2 4 6 8", (juncao + x_main) / 2, cy - 8, "valores")
    d.no("main", x_main, cy)
    d.salvar("grupo")


# --- Parte 2: controle de ritmo ----------------------------------------------


def fila(d, valores, x, y):
    """Três vagas lado a lado, a cabeça da fila à direita. Devolve o x da borda direita."""
    for i, valor in enumerate(valores):
        d.celula(valor, x + i * 44, y)
    return x + len(valores) * 44


def backpressure():
    d = Desenho(
        "Contrapressão: a fila de três vagas está cheia com 2, 3 e 4, o consumidor "
        "processa o 1 e o envio do 5 pelo produtor espera",
        126,
    )
    cy = 62
    direita = d.no("produtor", 36, cy)
    x_fila = 262
    d.linha(direita + 2, cy, x_fila - 2, cy, "alerta")
    d.texto("5", (direita + x_fila) / 2, cy - 8, "valores")
    d.texto("espera uma vaga", (direita + x_fila) / 2, cy + 20, "texto-alerta")
    fim_fila = fila(d, ["4", "3", "2"], x_fila, cy - 18)
    d.texto("fila: canal com 3 vagas", (x_fila + fim_fila) / 2, cy - 30)
    x_consumidor = 470
    d.linha(fim_fila + 2, cy, x_consumidor - 2, cy)
    direita = d.no("consumidorLento", x_consumidor, cy)
    d.texto("processando 1", (x_consumidor + direita) / 2, cy + 38)
    d.salvar("backpressure")


def janelas_deslizantes():
    d = Desenho(
        "Janela deslizante: o 6 chega com a janela cheia de 3, 4 e 5, e o 3, "
        "o mais antigo, é descartado para o 6 entrar",
        160,
    )
    cy = 62
    direita = d.no("sequenciaNumeros", 14, cy)
    x_fila = 290
    d.linha(direita + 2, cy, x_fila - 2, cy)
    d.texto("6", (direita + x_fila) / 2, cy - 8, "valores")
    fim_fila = fila(d, ["6", "5", "4"], x_fila, cy - 18)
    d.texto("janelaDeslizante: fila de 3", (x_fila + fim_fila) / 2, cy - 30)
    # O descartado sai por baixo da cabeça da fila
    x_cabeca = fim_fila - 44
    d.linha(x_cabeca + 22, cy + 18, x_cabeca + 22, cy + 42, "alerta")
    d.celula("3", x_cabeca, cy + 44, classe="alerta")
    d.texto("descartado: era o mais antigo", fim_fila + 10, cy + 66, "texto-alerta", "start")
    x_leitor = 520
    d.linha(fim_fila + 2, cy, x_leitor - 2, cy)
    direita = d.no("leitorLento", x_leitor, cy)
    d.texto("processando 2", (x_leitor + direita) / 2, cy + 38)
    d.salvar("janelas_deslizantes")


def semaforo():
    d = Desenho(
        "Semáforo: de dez tarefas, três ocupam as três vagas do canal sem "
        "e as outras sete esperam uma vaga",
        150,
    )
    lado, vao = 40, 12
    x0 = (LARGURA - (10 * lado + 9 * vao)) // 2
    y_tarefas, y_vagas = 34, 100
    d.texto("dez tarefas, uma gorrotina para cada", LARGURA / 2, 22)
    for i in range(10):
        x = x0 + i * (lado + vao)
        executando = i < 3
        d.celula(str(i + 1), x, y_tarefas, lado, 32, "cheia" if executando else "no")
        if executando:
            d.linha(x + lado / 2, y_tarefas + 32, x + lado / 2, y_vagas - 2)
            d.celula("", x, y_vagas, lado, 30)
    x_espera = x0 + 3 * (lado + vao)
    x_fim = x0 + 10 * lado + 9 * vao
    d.linha(x_espera, y_tarefas + 44, x_fim, y_tarefas + 44, "espera", ponta=False)
    d.texto("esperam uma vaga", (x_espera + x_fim) / 2, y_tarefas + 62)
    d.texto("sem: as 3 vagas ocupadas", x_espera, y_vagas + 20, ancora="start")
    d.salvar("semaforo")


def lote():
    d = Desenho(
        "Processamento em lote: os itens 1, 2 e 3 saem quando o lote enche, 4 e 5 "
        "com a descarga, 6 pelo intervalo e 7 e 8 quando a entrada é fechada",
        124,
    )
    lado, vao, entre_lotes = 36, 6, 70
    lotes = [(["1", "2", "3"], "encheu"), (["4", "5"], "descarga"), (["6"], "intervalo"), (["7", "8"], "entrada fechada")]
    total = sum(len(itens) * lado + (len(itens) - 1) * vao for itens, _ in lotes) + 3 * entre_lotes
    x = (LARGURA - total) // 2
    y = 36
    d.texto("os itens, na ordem em que chegam", LARGURA / 2, 22)
    for itens, motivo in lotes:
        inicio = x
        for item in itens:
            d.celula(item, x, y, lado, 32)
            x += lado + vao
        fim = x - vao
        # Colchete embaixo do lote, com o que o fez sair
        d.linha(inicio, y + 44, fim, y + 44, "eixo", ponta=False)
        d.linha(inicio, y + 38, inicio, y + 44, "eixo", ponta=False)
        d.linha(fim, y + 38, fim, y + 44, "eixo", ponta=False)
        d.texto(motivo, (inicio + fim) / 2, y + 64)
        x = fim + entre_lotes
    d.salvar("lote")


def ticket():
    d = Desenho(
        "Sistema de ticket: um ticket a cada 100 milissegundos, e cada ticket libera um trabalho",
        112,
    )
    y_eixo = 70
    d.linha(50, y_eixo, 650, y_eixo, "eixo")
    for i in range(6):
        x = 90 + i * 100
        d.linha(x, y_eixo - 6, x, y_eixo + 6, "eixo", ponta=False)
        d.texto("0" if i == 0 else f"{i * 100}ms", x, y_eixo + 24)
        d.ponto(x, y_eixo - 20, "cheia", 6)
        d.texto(f"trabalho {i}", x, y_eixo - 38, "valores")
    d.salvar("ticket")


# --- Parte 3: conversa entre gorrotinas --------------------------------------


def requisicao_resposta():
    d = Desenho(
        "Requisição e resposta: main envia ao servico uma requisição com o valor 3 "
        "e o canal de resposta, e o servico responde 6 por esse canal",
        130,
    )
    cy = 66
    direita = d.no("main", 70, cy)
    x_servico = 520
    d.no("servico", x_servico, cy)
    meio = (direita + x_servico) / 2
    d.linha(direita + 2, cy - 9, x_servico - 2, cy - 9)
    d.texto("entrada: {valor: 3, resposta}", meio, cy - 18, "valores")
    d.linha(x_servico - 2, cy + 9, direita + 2, cy + 9)
    d.texto("resposta: 6", meio, cy + 28, "valores")
    d.salvar("requisicao_resposta")


def dono_do_estado():
    d = Desenho(
        "Gorrotina dona do estado: três gorrotinas enviam chaves pelo canal incrementar "
        "ao contador, que é o único a tocar o mapa contagem, e main consulta por outro canal",
        200,
    )
    cy = 100
    juncao = 236
    for y, chave in [(40, '"gopher"'), (100, '"gopher"'), (160, '"marmota"')]:
        direita = d.no("gorrotina", 20, y)
        d.linha(direita + 2, y, juncao, cy, ponta=False)
        d.texto(chave, direita + 44, y + 18 if y > cy else y - 8, "valores")
    d.ponto(juncao, cy)
    x_contador = 348
    d.linha(juncao, cy, x_contador - 2, cy)
    d.texto("incrementar", (juncao + x_contador) / 2, cy - 8, "valores")
    direita = d.no("contador", x_contador, cy)
    d.celula("contagem", x_contador, cy + ALTURA_NO / 2 + 6, direita - x_contador, 30)
    x_main = 590
    d.no("main", x_main, cy)
    meio = (direita + x_main) / 2
    d.linha(x_main - 2, cy - 9, direita + 2, cy - 9)
    d.texto("consultar", meio, cy - 18, "valores")
    d.linha(direita + 2, cy + 9, x_main - 2, cy + 9)
    d.texto("resposta", meio, cy + 28, "valores")
    d.salvar("dono_do_estado")


def barreira():
    d = Desenho(
        "Barreira: quatro gorrotinas chegam aos 0, 50, 100 e 150 milissegundos, "
        "e as quatro passam juntas quando a última chega",
        204,
    )
    x_de = {0: 150, 50: 260, 100: 370, 150: 480}
    x_fim = 620
    for i, chegada in enumerate(x_de):
        y = 44 + i * 34
        x = x_de[chegada]
        d.texto(f"gorrotina {i + 1}", 24, y + 4, ancora="start")
        if chegada > 0:
            d.linha(x_de[0], y, x, y, "eixo", ponta=False)
        if chegada < 150:
            d.linha(x, y, x_de[150], y, "espera", ponta=False)
        d.linha(x_de[150], y, x_fim, y)
        d.ponto(x, y, raio=4)
    d.linha(x_de[150], 26, x_de[150], 160, "espera", ponta=False)
    d.texto("a última chega", x_de[150] - 8, 18, ancora="end")
    d.texto("passam", (x_de[150] + x_fim) / 2, 18, "valores")
    y_eixo = 172
    d.linha(x_de[0] - 20, y_eixo, x_fim, y_eixo, "eixo")
    for tempo, x in x_de.items():
        d.linha(x, y_eixo - 5, x, y_eixo + 5, "eixo", ponta=False)
        d.texto("0" if tempo == 0 else f"{tempo}ms", x, y_eixo + 22)
    d.salvar("barreira")


def primeiro():
    d = Desenho(
        "Primeiro a responder: primeiro envia a mesma consulta a três réplicas, "
        "usa a primeira resposta e cancela as outras duas",
        190,
    )
    cy = 95
    direita = d.no("primeiro", 40, cy)
    x = 420
    for i, y in enumerate([40, 95, 150]):
        vence = i == 1
        # A ida sai um pouco acima do centro, para a volta da vencedora caber abaixo
        d.linha(direita + 2, cy - 7, x - 2, y - 7 if vence else y, "eixo")
        fim = d.no(f"réplica {i + 1}", x, y, "no" if vence else "alerta")
        if vence:
            d.linha(x - 2, y + 7, direita + 2, cy + 7)
            d.texto("responde primeiro", fim + 12, y + 4, "valores", "start")
        else:
            d.texto("cancelada", fim + 12, y + 4, "texto-alerta", "start")
    d.texto("consulta", x - 50, 26)
    d.texto("resposta", x - 50, cy + 26, "valores")
    d.salvar("primeiro")


# --- Parte 4: encerrar e supervisionar ---------------------------------------


def cancelamento():
    d = Desenho(
        "Parada com confirmação: paradaComErrgroup cancela o contexto, "
        "tagarelaComContext faz a limpeza, e g.Wait devolve o erro dela",
        132,
    )
    cy = 62
    direita = d.no("paradaComErrgroup", 24, cy)
    x_gorrotina = LARGURA - 24 - largura_no("tagarelaComContext")
    fim = d.no("tagarelaComContext", x_gorrotina, cy)
    meio = (direita + x_gorrotina) / 2
    d.linha(direita + 2, cy - 9, x_gorrotina - 2, cy - 9)
    d.texto("1. cancelar(): ctx.Done()", meio, cy - 18, "valores")
    d.texto("2. limpeza()", (x_gorrotina + fim) / 2, cy + 40)
    d.linha(x_gorrotina - 2, cy + 9, direita + 2, cy + 9)
    d.texto("3. g.Wait(): o erro", meio, cy + 28, "valores")
    d.salvar("cancelamento")


def qualquer():
    d = Desenho(
        "Combinar sinais de parada: qualquer recebe ctx.Done e colegaTerminou "
        "e fecha a saída quando o primeiro deles fecha, aqui colegaTerminou aos 150 milissegundos",
        150,
    )
    cy = 75
    x = 276
    d.linha(22, 44, x - 2, cy - 8, "espera")
    d.texto("ctx.Done(): fecharia em 1s", 138, 36)
    d.linha(22, 106, x - 2, cy + 8)
    d.texto("colegaTerminou: fecha aos 150ms", 138, 124, "valores")
    direita = d.no("qualquer", x, cy)
    x_fim = LARGURA - 22 - largura_no("trabalharAte")
    d.linha(direita + 2, cy, x_fim - 2, cy)
    d.texto("fecha aos 150ms", (direita + x_fim) / 2, cy - 8, "valores")
    d.no("trabalharAte", x_fim, cy)
    d.salvar("qualquer")


def batimento():
    d = Desenho(
        "Heartbeat: um batimento a cada 100 milissegundos e resultados aos 350 e aos 700; "
        "o trabalhador trava aos 1050, e 200 milissegundos depois do último batimento "
        "o supervisor o declara morto",
        150,
    )

    def x_de(ms):
        return 50 + ms * 0.5

    y_eixo = 84
    d.linha(x_de(0), y_eixo, x_de(1200) + 16, y_eixo, "eixo")
    d.texto("batimentos", x_de(100) - 6, y_eixo - 22, ancora="start")
    for ms in range(100, 1001, 100):
        d.linha(x_de(ms), y_eixo - 14, x_de(ms), y_eixo, ponta=False)
    for ms, n in [(350, 1), (700, 2)]:
        d.linha(x_de(ms), 34, x_de(ms), y_eixo, ponta=False)
        d.texto(f"resultado {n}", x_de(ms), 26, "valores")
    d.linha(x_de(1050), 34, x_de(1050), y_eixo, "alerta", ponta=False)
    d.texto("trava", x_de(1050), 26, "texto-alerta")
    for ms in (0, 500, 1000):
        d.linha(x_de(ms), y_eixo, x_de(ms), y_eixo + 6, "eixo", ponta=False)
        d.texto("0" if ms == 0 else f"{ms}ms", x_de(ms), y_eixo + 22)
    # Os dois intervalos sem sinal que fazem o supervisor desistir
    y_prazo = y_eixo + 34
    d.linha(x_de(1000), y_prazo, x_de(1200), y_prazo, "alerta", ponta=False)
    d.linha(x_de(1200), y_eixo - 8, x_de(1200), y_prazo, "alerta", ponta=False)
    d.texto("200ms sem sinal: trabalhador não responde", x_de(1200), y_prazo + 20, "texto-alerta", "end")
    d.salvar("batimento")


# --- Apêndices -----------------------------------------------------------------


def corrente():
    d = Desenho(
        "Daisy-chain: o valor 1 entra pela direita, passa por 10 mil gorrotinas elo, "
        "cada uma somando 1, e chega a main como 10001",
        110,
    )
    cy = 46
    direita = d.no("main", 22, cy)
    # (rótulo da seta que chega pela direita, o que vem depois dela)
    trechos = [("10001", "elo"), ("10000", "elo"), (None, "..."), ("3", "elo"), ("2", "elo"), ("1", None)]
    for valor, seguinte in trechos:
        vao = 70 if valor is None else 56
        if valor is None:
            d.texto("...", direita + vao / 2, cy + 4, "nota")
            d.texto("10 mil gorrotinas elo", direita + vao / 2, cy + 48)
        else:
            d.linha(direita + vao - 2, cy, direita + 2, cy)
            d.texto(valor, direita + vao / 2, cy - 8, "valores")
        direita += vao
        if seguinte == "elo":
            direita = d.no("elo", direita, cy)
    d.salvar("corrente")


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    for desenhar in (
        ola_mundo, geradores, trabalhador, pipeline, fan_out, tee, fan_in, grupo,
        backpressure, janelas_deslizantes, semaforo, lote, ticket,
        requisicao_resposta, dono_do_estado, barreira, primeiro,
        cancelamento, qualquer, batimento, corrente,
    ):
        desenhar()
