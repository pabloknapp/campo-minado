import pygame
import random

class RankingManager:
    def __init__(self, filename="ranking.txt"):
        self.filename = filename
        self.scores = {}

    def load_ranking(self):
        try:
            with open(self.filename, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            nome, wins_str, loss_points_str = line.split(',')
                            self.scores[nome] = {
                                'wins': int(wins_str),
                                'loss_points': int(loss_points_str)
                            }
                        except ValueError:
                            pass
        except FileNotFoundError:
            pass

    def save_ranking(self):
        with open(self.filename, 'w') as f:
            for nome, data in self.scores.items():
                f.write(f"{nome},{data['wins']},{data['loss_points']}\n")

    def update_score(self, nome, resultado, pontos_perda=0):
        if nome not in self.scores:
            self.scores[nome] = {'wins': 0, 'loss_points': 0}
        
        if resultado == 'vitoria':
            self.scores[nome]['wins'] += 1
            
        elif resultado == 'derrota':
            self.scores[nome]['loss_points'] += pontos_perda
        
        self.save_ranking()

COR_BRANCA = (255, 255, 255)
COR_PRETA = (0, 0, 0)
COR_CINZA_CLARO = (200, 200, 200)
COR_CINZA_ESCURO = (140, 140, 140)
COR_VERMELHA = (255, 0, 0)
COR_AZUL = (0, 0, 255)
COR_VERDE = (0, 128, 0)
COR_ROXA = (128, 0, 128)
COR_MARROM = (128, 0, 0)
COR_TURQUESA = (0, 128, 128)

CORES_NUMEROS = {
    1: COR_AZUL,
    2: COR_VERDE,
    3: COR_VERMELHA,
    4: COR_ROXA,
    5: COR_MARROM,
    6: COR_TURQUESA,
    7: COR_PRETA,
    8: COR_CINZA_ESCURO
}

TAMANHO_CELULA = 30
TAMANHO_MENU = (400, 400)

DIFICULDADES = {
    'facil': {'size': (10, 10), 'minas': 10},
    'medio': {'size': (16, 16), 'minas': 40},
    'dificil': {'size': (22, 22), 'minas': 80}
}

class Celula:
    def __init__(self, linha, col, tamanho_celula):
        self.linha = linha
        self.col = col
        self.rect = pygame.Rect(
            col * tamanho_celula,
            linha * tamanho_celula,
            tamanho_celula,
            tamanho_celula
        )
        self.e_mina = False
        self.e_revelada = False
        self.e_bandeira = False
        self.minas_adjacentes = 0

    def desenhar(self, surface, font, game_over=False):
        cor_fundo = COR_CINZA_ESCURO
        
        if self.e_revelada:
            if self.e_mina:
                cor_fundo = COR_VERMELHA
            else:
                cor_fundo = COR_CINZA_CLARO
        
        pygame.draw.rect(surface, cor_fundo, self.rect)
        
        if self.e_revelada:
            if self.e_mina:
                centro = self.rect.center
                pygame.draw.circle(surface, COR_PRETA, centro, int(TAMANHO_CELULA * 0.3))
            elif self.minas_adjacentes > 0:
                cor_numero = CORES_NUMEROS.get(self.minas_adjacentes, COR_PRETA)
                texto = font.render(str(self.minas_adjacentes), True, cor_numero)
                texto_rect = texto.get_rect(center=self.rect.center)
                surface.blit(texto, texto_rect)
        
        elif self.e_bandeira:
            texto = font.render('F', True, COR_VERMELHA)
            texto_rect = texto.get_rect(center=self.rect.center)
            surface.blit(texto, texto_rect)

        elif game_over and self.e_mina and not self.e_bandeira:
            centro = self.rect.center
            pygame.draw.circle(surface, COR_PRETA, centro, int(TAMANHO_CELULA * 0.3))

        pygame.draw.rect(surface, COR_PRETA, self.rect, 1)

class JogoCampoMinado:
    
    def __init__(self):
        pygame.init()
        
        print("--- CAMPO MINADO ---")
        self.nome_usuario = input("Digite seu nome de jogador: ").strip().lower()
        if not self.nome_usuario:
            self.nome_usuario = "visitante"
        print(f"Bem-vindo, {self.nome_usuario}! Carregando jogo...")
        
        self.ranking_manager = RankingManager()
        self.ranking_manager.load_ranking()

        pygame.display.set_caption("Campo Minado")
        self.screen = pygame.display.set_mode(TAMANHO_MENU)
        self.clock = pygame.time.Clock()
        self.font_celula = pygame.font.SysFont('Arial', 20, bold=True)
        self.font_menu = pygame.font.SysFont('Arial', 30)
        self.font_game_over = pygame.font.SysFont('Arial', 40, bold=True)
        
        self.estado_jogo = 'menu'
        self.tabuleiro = []
        self.linhas, self.colunas, self.num_minas = 0, 0, 0
        self.primeiro_clique = True
        self.rodando = True
        self.criar_botoes_menu()

    def criar_botoes_menu(self):
        self.botoes_menu = {}
        largura_btn, altura_btn = 200, 50
        x_central = (TAMANHO_MENU[0] - largura_btn) // 2
        
        y_facil = 150
        self.botoes_menu['facil'] = {
            'rect': pygame.Rect(x_central, y_facil, largura_btn, altura_btn),
            'texto': 'Fácil'
        }
        
        y_medio = y_facil + altura_btn + 20
        self.botoes_menu['medio'] = {
            'rect': pygame.Rect(x_central, y_medio, largura_btn, altura_btn),
            'texto': 'Médio'
        }
        
        y_dificil = y_medio + altura_btn + 20
        self.botoes_menu['dificil'] = {
            'rect': pygame.Rect(x_central, y_dificil, largura_btn, altura_btn),
            'texto': 'Difícil'
        }

    def iniciar_jogo(self, dificuldade):
        config = DIFICULDADES[dificuldade]
        self.linhas, self.colunas = config['size']
        self.num_minas = config['minas']
        
        largura_tela = self.colunas * TAMANHO_CELULA
        altura_tela = self.linhas * TAMANHO_CELULA
        self.screen = pygame.display.set_mode((largura_tela, altura_tela))
        
        self.estado_jogo = 'jogando'
        self.primeiro_clique = True
        self.criar_tabuleiro()

    def criar_tabuleiro(self):
        self.tabuleiro = [
            [Celula(r, c, TAMANHO_CELULA) for c in range(self.colunas)]
            for r in range(self.linhas)
        ]

    def plantar_minas(self, linha_segura, col_segura):
        minas_plantadas = 0
        while minas_plantadas < self.num_minas:
            r = random.randint(0, self.linhas - 1)
            c = random.randint(0, self.colunas - 1)
            
            if (r, c) == (linha_segura, col_segura):
                continue
                
            celula = self.tabuleiro[r][c]
            if not celula.e_mina:
                celula.e_mina = True
                minas_plantadas += 1
        
        self.calcular_minas_adjacentes()

    def calcular_minas_adjacentes(self):
        for r in range(self.linhas):
            for c in range(self.colunas):
                if not self.tabuleiro[r][c].e_mina:
                    count = 0
                    for vizinho in self.obter_vizinhos(r, c):
                        if vizinho.e_mina:
                            count += 1
                    self.tabuleiro[r][c].minas_adjacentes = count

    def obter_vizinhos(self, r, c):
        vizinhos = []
        for dr in range(-1, 2):
            for dc in range(-1, 2):
                if dr == 0 and dc == 0:
                    continue
                
                nr, nc = r + dr, c + dc
                
                if 0 <= nr < self.linhas and 0 <= nc < self.colunas:
                    vizinhos.append(self.tabuleiro[nr][nc])
        return vizinhos

    def revelar_celula(self, linha, col):
        
        if self.primeiro_clique:
            self.plantar_minas(linha, col)
            self.primeiro_clique = False
            
        celula = self.tabuleiro[linha][col]
        
        if celula.e_bandeira or celula.e_revelada:
            return
            
        celula.e_revelada = True
        
        if celula.e_mina:
            self.game_over('derrota')
        elif celula.minas_adjacentes == 0:
            self.flood_fill(linha, col)
            
        self.verificar_vitoria()

    def flood_fill(self, r, c):
        pilha = [(r, c)]
        
        while pilha:
            curr_r, curr_c = pilha.pop()
            
            for vizinho in self.obter_vizinhos(curr_r, curr_c):
                if not vizinho.e_revelada and not vizinho.e_bandeira:
                    vizinho.e_revelada = True
                    if vizinho.minas_adjacentes == 0:
                        pilha.append((vizinho.linha, vizinho.col))

    def colocar_bandeira(self, linha, col):
        celula = self.tabuleiro[linha][col]
        if not celula.e_revelada:
            celula.e_bandeira = not celula.e_bandeira

    def verificar_vitoria(self):
        for r in range(self.linhas):
            for c in range(self.colunas):
                celula = self.tabuleiro[r][c]
                if not celula.e_mina and not celula.e_revelada:
                    return
        
        self.game_over('vitoria')

    def game_over(self, resultado):
        self.estado_jogo = resultado
        
        if resultado == 'vitoria':
            self.ranking_manager.update_score(self.nome_usuario, 'vitoria')
        
        elif resultado == 'derrota':
            pontos_perda = 0
            for r in range(self.linhas):
                for c in range(self.colunas):
                    if self.tabuleiro[r][c].e_revelada:
                        pontos_perda += 100
            
            self.ranking_manager.update_score(self.nome_usuario, 'derrota', pontos_perda)
            
            for r in range(self.linhas):
                for c in range(self.colunas):
                    if self.tabuleiro[r][c].e_mina:
                        self.tabuleiro[r][c].e_revelada = True

    def rodar(self):
        while self.rodando:
            self.tratar_eventos()
            self.desenhar()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        print(f"Obrigado por jogar, {self.nome_usuario}!")

    def tratar_eventos(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.rodando = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                
                if self.estado_jogo == 'menu':
                    self.tratar_clique_menu(pos)
                
                elif self.estado_jogo == 'jogando':
                    linha = pos[1] // TAMANHO_CELULA
                    col = pos[0] // TAMANHO_CELULA
                    
                    if 0 <= linha < self.linhas and 0 <= col < self.colunas:
                        if event.button == 1:
                            self.revelar_celula(linha, col)
                        elif event.button == 3:
                            self.colocar_bandeira(linha, col)

                elif self.estado_jogo in ['vitoria', 'derrota']:
                    self.estado_jogo = 'menu'
                    self.screen = pygame.display.set_mode(TAMANHO_MENU)

    def tratar_clique_menu(self, pos):
        for dificuldade, data in self.botoes_menu.items():
            if data['rect'].collidepoint(pos):
                self.iniciar_jogo(dificuldade)
                return

    def desenhar(self):
        if self.estado_jogo == 'menu':
            self.desenhar_menu()
        else:
            self.desenhar_tabuleiro()
            if self.estado_jogo in ['vitoria', 'derrota']:
                self.desenhar_overlay_fim_jogo()

    def desenhar_menu(self):
        self.screen.fill(COR_CINZA_CLARO)
        
        texto_titulo = self.font_menu.render("Campo Minado", True, COR_PRETA)
        rect_titulo = texto_titulo.get_rect(center=(TAMANHO_MENU[0] // 2, 70))
        self.screen.blit(texto_titulo, rect_titulo)
        
        for data in self.botoes_menu.values():
            pygame.draw.rect(self.screen, COR_CINZA_ESCURO, data['rect'])
            pygame.draw.rect(self.screen, COR_PRETA, data['rect'], 2)
            
            texto_btn = self.font_menu.render(data['texto'], True, COR_PRETA)
            rect_btn = texto_btn.get_rect(center=data['rect'].center)
            self.screen.blit(texto_btn, rect_btn)

    def desenhar_tabuleiro(self):
        self.screen.fill(COR_CINZA_ESCURO)
        game_over = self.estado_jogo in ['vitoria', 'derrota']
        
        for r in range(self.linhas):
            for c in range(self.colunas):
                self.tabuleiro[r][c].desenhar(self.screen, self.font_celula, game_over)
    
    def desenhar_overlay_fim_jogo(self):
        
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        
        if self.estado_jogo == 'vitoria':
            texto_msg = "Você Venceu!"
            cor_msg = COR_VERDE
        else:
            texto_msg = "Game Over!"
            cor_msg = COR_VERMELHA
            
        texto = self.font_game_over.render(texto_msg, True, cor_msg)
        texto_rect = texto.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 30))
        
        texto_sub = self.font_menu.render("Clique para voltar ao menu", True, COR_BRANCA)
        texto_sub_rect = texto_sub.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 + 30))
        
        self.screen.blit(overlay, (0, 0))
        self.screen.blit(texto, texto_rect)
        self.screen.blit(texto_sub, texto_sub_rect)

if __name__ == "__main__":
    jogo = JogoCampoMinado()
    jogo.rodar()