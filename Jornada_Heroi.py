"""
A* — Jornada do Herói
"""

import tkinter as tk
import random
import heapq # Forma mais eficais de extrair o mínimo
import math

# ─── Terrenos ─────────────────────────────────────────────────────────────────
TERRENOS = {
    'planicie':  {'icone': '🌿', 'nome': 'Planície',  'custo': 1,    'cor': '#c8e6c9'},
    'floresta':  {'icone': '🌲', 'nome': 'Floresta',  'custo': 2,    'cor': '#a5d6a7'},
    'pantano':   {'icone': '⛈️', 'nome': 'Pântano',   'custo': 3,    'cor': '#80cbc4'},
    'monstro':   {'icone': '🧌', 'nome': 'Monstro',   'custo': 4,    'cor': '#ef9a9a', 'custo_espada': 2},
    'montanha':  {'icone': '🏔️',  'nome': 'Montanha',  'custo': None, 'cor': '#bcaaa4'},
    'espada':    {'icone': '⚔',  'nome': 'Espada',    'custo': 1,    'cor': '#fff9c4'},
    'atalho':    {'icone': '✨', 'nome': 'Atalho',    'custo': 0,    'cor': '#e1bee7'},
    'inicio':    {'icone': '🧙', 'nome': 'Herói',     'custo': 0,    'cor': '#bbdefb'},
    'fim':       {'icone': '🍺', 'nome': 'Taberna',   'custo': 0,    'cor': '#ffe082'},
}

COR_ESTADO = {'aberto': "#18048a", 'fechado': "#f70707", 'caminho': "#06ec25"}

LINHAS, COLUNAS = 7, 10
TAM_CELULA      = 52
ATRASO_ANIM     = 35  # ms entre passos na animação

# Pesos para geração aleatória
TIPOS_ALEATORIOS = ['planicie','floresta','pantano','monstro','montanha','espada','atalho']
PESOS_ALEATORIOS = [38,        18,        12,       12,       8,         6,       6]

COR_FUNDO       = '#1a1a2e'
COR_PAINEL      = '#16213e'
COR_CARD        = '#0f3460'
COR_DESTAQUE    = '#e94560'
COR_DESTAQUE2   = '#f5a623'
COR_TEXTO       = '#e0e0e0'
COR_TEXTO_FRACO = '#9e9e9e'


def tipo_aleatorio():
    return random.choices(TIPOS_ALEATORIOS, weights=PESOS_ALEATORIOS, k=1)[0]


def custo_movimento(tipo, tem_espada):
    terreno = TERRENOS[tipo]
    if terreno['custo'] is None:
        return math.inf # Intransponível
    if tipo == 'monstro' and tem_espada:
        return terreno.get('custo_espada', terreno['custo'])
    return terreno['custo']


def heuristica(lin, col, lin_fim, col_fim):
    """Distância de Manhattan — estimativa de rodadas até a taberna."""
    return abs(lin - lin_fim) + abs(col - col_fim)


# ─── Algoritmo A* ─────────────────────────────────────────────────────────────
def busca_aestrela(mapa, tem_espada_inicio):
    """
    Retorna (custo_total, caminho, passos_animacao).
    mapa[l][c] é dict com chave 'tipo'.
    passos_animacao: lista de ('aberto'|'fechado', lin, col, g, f).
    """
    lin_ini = col_ini = lin_fim = col_fim = None
    for l in range(LINHAS):
        for c in range(COLUNAS):
            if mapa[l][c]['tipo'] == 'inicio': lin_ini, col_ini = l, c
            if mapa[l][c]['tipo'] == 'fim':    lin_fim, col_fim = l, c
    if lin_ini is None or lin_fim is None:
        return None, [], []

    custo_g    = [[math.inf] * COLUNAS for _ in range(LINHAS)]
    pai        = [[None]     * COLUNAS for _ in range(LINHAS)]
    tem_espada = [[tem_espada_inicio] * COLUNAS for _ in range(LINHAS)]
    visitados  = set()
    passos     = []

    custo_g[lin_ini][col_ini] = 0
    fila_prioridade = [(heuristica(lin_ini, col_ini, lin_fim, col_fim), 0, lin_ini, col_ini)]

    while fila_prioridade:
        f, g, lin_atual, col_atual = heapq.heappop(fila_prioridade)
        if (lin_atual, col_atual) in visitados:
            continue
        visitados.add((lin_atual, col_atual))
        if mapa[lin_atual][col_atual]['tipo'] not in ('inicio', 'fim'):
            passos.append(('fechado', lin_atual, col_atual, g, f))

        if lin_atual == lin_fim and col_atual == col_fim:
            caminho, l, c = [], lin_fim, col_fim
            while pai[l][c]:
                lp, cp = pai[l][c]
                caminho.append((l, c))
                l, c = lp, cp
            caminho.append((lin_ini, col_ini))
            caminho.reverse() # Como pegou do fim para o começo
            return g, caminho, passos

        espada_atual = tem_espada[lin_atual][col_atual]
        for dl, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            prox_l, prox_c = lin_atual + dl, col_atual + dc
            if not (0 <= prox_l < LINHAS and 0 <= prox_c < COLUNAS):
                continue
            tipo_prox  = mapa[prox_l][prox_c]['tipo']
            espada_nova = espada_atual or (tipo_prox == 'espada')
            custo_mov   = custo_movimento(tipo_prox, espada_nova)
            if custo_mov == math.inf:
                continue
            novo_g = custo_g[lin_atual][col_atual] + custo_mov
            if novo_g < custo_g[prox_l][prox_c]: # Achou um caminho com custo menor
                custo_g[prox_l][prox_c] = novo_g
                pai[prox_l][prox_c] = (lin_atual, col_atual)
                tem_espada[prox_l][prox_c] = espada_nova
                novo_f = novo_g + heuristica(prox_l, prox_c, lin_fim, col_fim)
                heapq.heappush(fila_prioridade, (novo_f, novo_g, prox_l, prox_c))
                if (prox_l, prox_c) not in visitados:
                    passos.append(('aberto', prox_l, prox_c, novo_g, novo_f))

    return None, [], passos


# ─── Interface Gráfica ────────────────────────────────────────────────────────
class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("A* — Jornada do Herói")
        self.configure(bg=COR_FUNDO)
        self.resizable(False, False)

        self.numero_rodada  = 1
        self.dados_mapa     = []
        self.passos_anim    = []
        self.indice_anim    = 0
        self.id_anim        = None
        self.ultimo_caminho = []
        self.ultimo_custo   = None

        self._montar_interface()
        self._novo_mapa(anunciar=False)

    # ── Montagem da interface ──────────────────────────────────────────────────
    def _montar_interface(self):
        # Barra superior
        barra = tk.Frame(self, bg=COR_PAINEL)
        barra.pack(fill='x')
        tk.Label(barra, text="JORNADA DO HERÓI — A*",
                 font=('Segoe UI', 14, 'bold'), bg=COR_PAINEL, fg=COR_DESTAQUE, pady=8
                 ).pack(side='left', padx=14)
        self.rotulo_rodada = tk.Label(barra, text="Rodada 1",
                                      font=('Segoe UI', 12, 'bold'), bg=COR_PAINEL, fg=COR_DESTAQUE2)
        self.rotulo_rodada.pack(side='right', padx=14)

        # Área principal
        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(padx=10, pady=8)

        # Canvas do mapa
        largura_canvas = COLUNAS * TAM_CELULA + 2
        altura_canvas  = LINHAS  * TAM_CELULA + 2
        self.canvas = tk.Canvas(corpo, width=largura_canvas, height=altura_canvas,
                                bg='#0d1b2a', highlightthickness=1,
                                highlightbackground=COR_CARD)
        self.canvas.pack(side='left', padx=(0, 10))

        # Painel lateral
        painel = tk.Frame(corpo, bg=COR_FUNDO, width=210)
        painel.pack(side='left', fill='y')
        painel.pack_propagate(False)

        # Seção: Busca
        self._secao(painel, "BUSCA A*")
        self._botao(painel, "▶  Executar animado",  COR_DESTAQUE,  self._executar_animado)
        self._botao(painel, "⏭  Passo a passo",     COR_CARD,      self._passo)
        self._botao(painel, "⚡  Resultado direto",  COR_CARD,      self._executar_direto)
        self._botao(painel, "↺  Limpar",             COR_CARD,      lambda: self._limpar(renderizar=True))
        self._divisor(painel)

        # Seção: Mapa
        self._secao(painel, "MAPA")
        self._botao(painel, "▷▷  Próxima Rodada",   COR_DESTAQUE2, self._proxima_rodada)
        self._botao(painel, "?  Novo mapa",          COR_CARD,      lambda: self._novo_mapa())
        self._divisor(painel)

        # Seção: Herói
        self._secao(painel, "HERÓI")
        self.var_espada = tk.BooleanVar(value=False)
        tk.Checkbutton(painel, text="Começa com espada",
                       variable=self.var_espada,
                       command=lambda: self._limpar(renderizar=True),
                       bg=COR_FUNDO, fg=COR_TEXTO, selectcolor=COR_CARD,
                       activebackground=COR_FUNDO, activeforeground=COR_TEXTO,
                       font=('Segoe UI', 10)).pack(anchor='w', padx=6, pady=4)
        self._divisor(painel)

        # Seção: Resultados
        self._secao(painel, "RESULTADOS")
        self.stat_rodadas  = self._cartao_stat(painel, "Rodadas gastas")
        self.stat_visitadas = self._cartao_stat(painel, "Células visitadas")
        self.stat_passos   = self._cartao_stat(painel, "Passos no caminho")
        self._divisor(painel)

        # Seção: Legenda
        self._secao(painel, "LEGENDA")
        custos_legenda = {
            'planicie':'1 rod.', 'floresta':'2 rod.', 'pantano':'3 rod.',
            'monstro':'4 (2 c/⚔)', 'montanha':'bloq.',
            'espada':'bônus', 'atalho':'0 rod.'
        }
        for tipo, custo_str in custos_legenda.items():
            info = TERRENOS[tipo]
            linha = tk.Frame(painel, bg=COR_FUNDO)
            linha.pack(fill='x', padx=6, pady=1)
            tk.Label(linha, text=info['icone'], font=('Segoe UI Emoji', 11),
                     bg=COR_FUNDO, fg=COR_TEXTO, width=3).pack(side='left')
            tk.Label(linha, text=f"{info['nome']} — {custo_str}",
                     font=('Segoe UI', 9), bg=COR_FUNDO, fg=COR_TEXTO_FRACO).pack(side='left')
        self._divisor(painel)

        # Estados de busca
        self._secao(painel, "CORES DA BUSCA")
        for cor, descricao in [(COR_ESTADO['aberto'],  'Aberto (na fila)'),
                               (COR_ESTADO['fechado'], 'Fechado (visitado)'),
                               (COR_ESTADO['caminho'], 'Caminho final')]:
            linha = tk.Frame(painel, bg=COR_FUNDO)
            linha.pack(fill='x', padx=6, pady=1)
            tk.Frame(linha, bg=cor, width=13, height=13).pack(side='left', padx=(0, 6))
            tk.Label(linha, text=descricao, font=('Segoe UI', 9),
                     bg=COR_FUNDO, fg=COR_TEXTO_FRACO).pack(side='left')

        # Barra de status
        self.var_mensagem = tk.StringVar(value="Bem-vindo! Execute o A* para encontrar o caminho.")
        tk.Label(self, textvariable=self.var_mensagem,
                 font=('Segoe UI', 9), bg=COR_PAINEL, fg=COR_TEXTO_FRACO,
                 anchor='w', pady=4).pack(fill='x', padx=10, pady=(0, 6))

    def _secao(self, pai, texto):
        tk.Label(pai, text=texto, font=('Courier New', 8, 'bold'),
                 bg=COR_FUNDO, fg=COR_TEXTO_FRACO).pack(anchor='w', padx=6, pady=(6, 1))

    def _botao(self, pai, texto, cor, comando):
        tk.Button(pai, text=texto, font=('Segoe UI', 10), bg=cor, fg=COR_TEXTO,
                  activebackground=COR_DESTAQUE, activeforeground='white',
                  relief='flat', bd=0, pady=6, cursor='hand2',
                  command=comando).pack(fill='x', padx=6, pady=2)

    def _divisor(self, pai):
        tk.Frame(pai, bg=COR_CARD, height=1).pack(fill='x', padx=6, pady=4)

    def _cartao_stat(self, pai, rotulo):
        quadro = tk.Frame(pai, bg=COR_CARD)
        quadro.pack(fill='x', padx=6, pady=2)
        tk.Label(quadro, text=rotulo, font=('Segoe UI', 8),
                 bg=COR_CARD, fg=COR_TEXTO_FRACO).pack(anchor='w', padx=8, pady=(4, 0))
        valor = tk.Label(quadro, text='—', font=('Segoe UI', 15, 'bold'),
                         bg=COR_CARD, fg=COR_DESTAQUE2)
        valor.pack(anchor='w', padx=8, pady=(0, 4))
        return valor

    # ── Geração e mutação do mapa ──────────────────────────────────────────────
    def _novo_mapa(self, anunciar=True):
        self._limpar(renderizar=False)
        mapa = [[{'tipo': tipo_aleatorio(), 'estado': 'nenhum'} for _ in range(COLUNAS)] for _ in range(LINHAS)]
        mapa[0][0]['tipo']               = 'inicio'
        mapa[LINHAS-1][COLUNAS-1]['tipo'] = 'fim'

        # Garantir espada no mapa
        tem_espada = any(mapa[l][c]['tipo'] == 'espada' for l in range(LINHAS) for c in range(COLUNAS))
        if not tem_espada:
            l, c = random.randint(1, LINHAS-2), random.randint(1, COLUNAS-2)
            mapa[l][c]['tipo'] = 'espada'

        # Desobstruir vizinhos de início e fim
        for pl, pc in [(0, 0), (LINHAS-1, COLUNAS-1)]:
            for dl, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nl, nc = pl+dl, pc+dc
                if 0 <= nl < LINHAS and 0 <= nc < COLUNAS:
                    if mapa[nl][nc]['tipo'] == 'montanha':
                        mapa[nl][nc]['tipo'] = 'planicie'

        self.dados_mapa = mapa
        self._renderizar()
        if anunciar:
            self._mensagem("Novo mapa gerado!")

    def _mutar_mapa(self):
        """Aplica eventos aleatórios (estocásticos) ao mapa para a próxima rodada."""
        qtd_mudancas = random.randint(5, 12)
        for _ in range(qtd_mudancas):
            l = random.randint(0, LINHAS-1)
            c = random.randint(0, COLUNAS-1)
            if self.dados_mapa[l][c]['tipo'] in ('inicio', 'fim'):
                continue
            self.dados_mapa[l][c]['tipo'] = tipo_aleatorio()

        eventos_possiveis = ['monstro', 'avalanche', 'limpeza', 'espada', 'atalho']
        pesos_eventos     = [25,        20,          20,        20,       15      ]
        eventos_sorteados = random.choices(eventos_possiveis, weights=pesos_eventos, k=random.randint(1, 3))
        avisos = []
        for evento in eventos_sorteados:
            if evento == 'monstro':
                l, c = random.randint(1, LINHAS-2), random.randint(1, COLUNAS-2)
                if self.dados_mapa[l][c]['tipo'] not in ('inicio', 'fim'):
                    self.dados_mapa[l][c]['tipo'] = 'monstro'
                    avisos.append("👹 Monstro surgiu!")
            elif evento == 'avalanche':
                linha = random.randint(1, LINHAS-2)
                for _ in range(random.randint(2, 4)):
                    col = random.randint(0, COLUNAS-1)
                    if self.dados_mapa[linha][col]['tipo'] not in ('inicio', 'fim'):
                        self.dados_mapa[linha][col]['tipo'] = 'montanha'
                avisos.append("⛰ Avalanche! Novas montanhas!")
            elif evento == 'limpeza':
                removidas = 0
                for l in range(LINHAS):
                    for c in range(COLUNAS):
                        if self.dados_mapa[l][c]['tipo'] == 'montanha' and removidas < 3:
                            if random.random() < 0.4:
                                self.dados_mapa[l][c]['tipo'] = 'planicie'
                                removidas += 1
                if removidas:
                    avisos.append("🌿 Montanhas desmoronaram!")
            elif evento == 'espada':
                l, c = random.randint(1, LINHAS-2), random.randint(1, COLUNAS-2)
                if self.dados_mapa[l][c]['tipo'] not in ('inicio', 'fim'):
                    self.dados_mapa[l][c]['tipo'] = 'espada'
                    avisos.append("⚔ Espada apareceu!")
            elif evento == 'atalho':
                l, c = random.randint(1, LINHAS-2), random.randint(1, COLUNAS-2)
                if self.dados_mapa[l][c]['tipo'] not in ('inicio', 'fim'):
                    self.dados_mapa[l][c]['tipo'] = 'atalho'
                    avisos.append("✨ Atalho revelado!")

        self._renderizar()
        if avisos:
            self.after(400, lambda: self._mensagem("  |  ".join(avisos)))

    # ── Renderização ──────────────────────────────────────────────────────────
    def _renderizar(self):
        self.canvas.delete('all')
        tem_espada = self.var_espada.get()
        for l in range(LINHAS):
            for c in range(COLUNAS):
                self._desenhar_celula(l, c, tem_espada)

    def _desenhar_celula(self, lin, col, tem_espada):
        celula = self.dados_mapa[lin][col]
        tipo   = celula['tipo']
        estado = celula.get('estado', 'nenhum')

        x0 = col * TAM_CELULA + 1
        y0 = lin * TAM_CELULA + 1
        x1 = x0 + TAM_CELULA - 1
        y1 = y0 + TAM_CELULA - 1

        cor_fundo = COR_ESTADO.get(estado) if estado != 'nenhum' else TERRENOS[tipo]['cor']
        self.canvas.create_rectangle(x0, y0, x1, y1,
                                     fill=cor_fundo, outline='#263238', width=0.5)

        cx = x0 + TAM_CELULA // 2
        cy = y0 + TAM_CELULA // 2 - 3
        self.canvas.create_text(cx, cy, text=TERRENOS[tipo]['icone'],
                                font=('Segoe UI Emoji', 19), anchor='center')

        if tipo not in ('montanha', 'inicio', 'fim'):
            custo = custo_movimento(tipo, tem_espada)
            texto_custo = '∞' if custo == math.inf else str(int(custo))
            self.canvas.create_text(x1 - 3, y1 - 2, text=texto_custo,
                                    font=('Courier New', 8), fill='#546e7a', anchor='se')

        if estado == 'caminho':
            self.canvas.create_oval(cx-4, y1-10, cx+4, y1-3, fill='#00c853', outline='')

    def _redesenhar_celula(self, lin, col):
        self._desenhar_celula(lin, col, self.var_espada.get())

    # ── Controle da Busca ─────────────────────────────────────────────────────
    def _limpar(self, renderizar=True):
        if self.id_anim:
            self.after_cancel(self.id_anim)
            self.id_anim = None
        self.passos_anim    = []
        self.indice_anim    = 0
        self.ultimo_caminho = []
        self.ultimo_custo   = None
        if self.dados_mapa:
            for l in range(len(self.dados_mapa)):
                for c in range(len(self.dados_mapa[0])):
                    self.dados_mapa[l][c]['estado'] = 'nenhum'
        self.stat_rodadas.config(text='—')
        self.stat_visitadas.config(text='—')
        self.stat_passos.config(text='—')
        if renderizar:
            self._renderizar()

    def _calcular(self):
        return busca_aestrela(self.dados_mapa, self.var_espada.get())

    def _executar_direto(self):
        self._limpar(renderizar=False)
        custo, caminho, passos = self._calcular()
        exploradas = sum(1 for p in passos if p[0] == 'fechado')
        for estado, l, c, g, f in passos:
            self.dados_mapa[l][c]['estado'] = estado
        if caminho:
            for l, c in caminho[1:-1]:
                self.dados_mapa[l][c]['estado'] = 'caminho'
        self._renderizar()
        self._atualizar_stats(custo, exploradas, len(caminho)-2 if caminho else 0)
        if custo is not None:
            self._mensagem(f"Caminho: {custo} rodadas  |  {len(caminho)-2} passos  |  {exploradas} células visitadas")
        else:
            self._mensagem("Sem caminho! O herói não conseguiu chegar na taberna.")

    def _executar_animado(self):
        self._limpar(renderizar=True)
        custo, caminho, passos = self._calcular()
        self.ultimo_caminho = caminho
        self.ultimo_custo   = custo
        self.passos_anim    = passos
        self.indice_anim    = 0
        self._animar()

    def _animar(self):
        if self.indice_anim >= len(self.passos_anim):
            self._finalizar_animacao()
            return
        estado, l, c, g, f = self.passos_anim[self.indice_anim]
        self.indice_anim += 1
        if self.dados_mapa[l][c]['tipo'] not in ('inicio', 'fim'):
            self.dados_mapa[l][c]['estado'] = estado
            self._redesenhar_celula(l, c)
        exploradas = sum(1 for p in self.passos_anim[:self.indice_anim] if p[0] == 'fechado')
        self.stat_visitadas.config(text=str(exploradas))
        self.id_anim = self.after(ATRASO_ANIM, self._animar)

    def _finalizar_animacao(self):
        caminho = self.ultimo_caminho
        custo   = self.ultimo_custo
        if caminho:
            for l, c in caminho[1:-1]:
                self.dados_mapa[l][c]['estado'] = 'caminho'
                self._redesenhar_celula(l, c)
        exploradas = sum(1 for p in self.passos_anim if p[0] == 'fechado')
        self._atualizar_stats(custo, exploradas, len(caminho)-2 if caminho else 0)
        if custo is not None:
            self._mensagem(f"Caminho encontrado! {custo} rodadas  |  {len(caminho)-2} passos")
        else:
            self._mensagem("Sem caminho encontrado!")

    def _passo(self):
        if not self.passos_anim:
            self._limpar(renderizar=True)
            custo, caminho, passos = self._calcular()
            self.ultimo_caminho = caminho
            self.ultimo_custo   = custo
            self.passos_anim    = passos
            self.indice_anim    = 0
            self._mensagem("Passo a passo ativo — clique novamente para avançar.")
            return
        if self.indice_anim >= len(self.passos_anim):
            self._finalizar_animacao()
            self.passos_anim = []
            return
        estado, l, c, g, f = self.passos_anim[self.indice_anim]
        self.indice_anim += 1
        if self.dados_mapa[l][c]['tipo'] not in ('inicio', 'fim'):
            self.dados_mapa[l][c]['estado'] = estado
            self._redesenhar_celula(l, c)
        nome_terreno = TERRENOS[self.dados_mapa[l][c]['tipo']]['nome']
        exploradas   = sum(1 for p in self.passos_anim[:self.indice_anim] if p[0] == 'fechado')
        self.stat_visitadas.config(text=str(exploradas))
        acao = "Fechando" if estado == 'fechado' else "Abrindo"
        self._mensagem(f"{nome_terreno} — {acao} ({l},{c})  g={g}  f={f:.0f}  —  passo {self.indice_anim}/{len(self.passos_anim)}")

    def _atualizar_stats(self, custo, exploradas, qtd_passos):
        self.stat_rodadas.config(text=str(custo) if custo is not None else '∞')
        self.stat_visitadas.config(text=str(exploradas))
        self.stat_passos.config(text=str(qtd_passos))

    # ── Controle de Rodadas ───────────────────────────────────────────────────
    def _proxima_rodada(self):
        if self.id_anim:
            self.after_cancel(self.id_anim)
            self.id_anim = None
        self._executar_direto()
        self.numero_rodada += 1
        self.rotulo_rodada.config(text=f"Rodada {self.numero_rodada}")
        self.after(600, self._mutar_mapa)
        self.after(800, lambda: self._limpar(renderizar=True))

    def _mensagem(self, texto):
        self.var_mensagem.set(texto)


# ─── Inicialização ────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app = Aplicacao()
    app.mainloop()