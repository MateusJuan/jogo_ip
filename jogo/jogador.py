import pygame

from jogo.configuracoes import TAMANHO_CELULA, VELOCIDADE
from jogo.mapa import identificando_buraco, pode_andar
from jogo.arco import Flecha
from jogo.lagarto import ferir_lagarto, retangulo_lagarto


FPS_CAMINHADA = 18
MULTIPLICADOR_VELOCIDADE = 1.0

DIRECOES_TECLAS = {
    pygame.K_w: (0, -1),
    pygame.K_UP: (0, -1),
    pygame.K_s: (0, 1),
    pygame.K_DOWN: (0, 1),
    pygame.K_a: (-1, 0),
    pygame.K_LEFT: (-1, 0),
    pygame.K_d: (1, 0),
    pygame.K_RIGHT: (1, 0),
}


class Jogador:
    # representa o personagem controlado pelo jogador, sua posição, vida e cronômetros.
    def __init__(
        self, grade_x, grade_y, imagem, imagem_costas, caminhada_direita,
        caminhada_esquerda, caminhada_costas, caminhada_frente, respiracao_direita, respiracao_esquerda,
        ataque_direita=None, ataque_esquerda=None, ataque_costas=None, ataque_frente=None,
        ataque_cima=None, ataque_baixo=None
    ):
        # posição lógica na matriz (0 a 16).
        self.grade_x = grade_x
        self.grade_y = grade_y
        self.imagem = imagem
        self.imagem_esquerda = pygame.transform.flip(imagem, True, False)
        self.imagem_costas = imagem_costas
        self.caminhada_costas = caminhada_costas
        self.caminhada_frente = caminhada_frente
        self.caminhada_direita = caminhada_direita
        self.caminhada_esquerda = caminhada_esquerda
        self.tempo_animacao = 0.0
        self.respiracao_direita = respiracao_direita
        self.respiracao_esquerda = respiracao_esquerda
        self.tempo_respiracao = 0.0
        self.direcao_olhar = (1, 0)
        # Lembra o lado do personagem tambem durante deslocamentos verticais.
        self.direcao_lateral = 1
        # posição visual em pixels na tela (permite deslize suave entre células).
        self.x = float(grade_x * TAMANHO_CELULA)
        self.y = float(grade_y * TAMANHO_CELULA)
        # célula para onde o personagem está caminhando no momento.
        self.destino_x = grade_x
        self.destino_y = grade_y
        self.em_movimento = False
        # Mantem a animacao no quadro em que o personagem termina um passo.
        self.movendo_neste_quadro = False
        # sistema de vida (3 corações, permitindo frações de 0.5).
        self.vida_max = 3.0
        self.vida = 3.0
        # cronômetros em segundos para piscar (invulnerável) e travar movimento (parado).
        self.tempo_invulneravel = 0.0
        self.tempo_parado = 0.0
        # lista que guarda as últimas células seguras pisadas (para voltar antes da beirada).
        self.passos_seguros = [(grade_x, grade_y)]
        self.game_over = False
        
        # Inventário da Masmorra (5 itens)
        self.tem_espada = False
        self.tem_arco = False
        self.tem_chave_prata = False
        self.tem_chave_dourada = False
        self.tem_cajado = False

        self.inventario = []
        self.slot_selecionado = 0

        self.tempo_cooldown_ataque = 0.0  # Tempo restante para o próximo ataque
        self.duracao_cooldown = 0.24     # Intervalo em segundos entre os ataques
        self.atacando = False             # Flag para indicar se está executando o ataque

        self.ataque_direita = ataque_direita or [imagem]
        self.ataque_esquerda = ataque_esquerda or [self.imagem_esquerda]
        self.ataque_costas = ataque_costas
        self.ataque_frente = ataque_frente
        self.ataque_cima = ataque_cima or []
        self.ataque_baixo = ataque_baixo or []
        self.tempo_animacao_ataque = 0.0

    def definir_posicao(self, grade_x, grade_y):
        # teletransporta o jogador imediatamente para a célula (grade_x, grade_y).
        self.grade_x = grade_x
        self.grade_y = grade_y
        self.destino_x = grade_x
        self.destino_y = grade_y
        self.x = float(grade_x * TAMANHO_CELULA)
        self.y = float(grade_y * TAMANHO_CELULA)
        self.em_movimento = False
        self.movendo_neste_quadro = False
        self.tempo_animacao = 0.0
        self.tempo_respiracao = 0.0
        self.passos_seguros = [(grade_x, grade_y)]

    def levar_dano(self, quantidade):
        # desconta vida caso o jogador não esteja invulnerável e ativa o tempo de proteção.
        if self.tempo_invulneravel <= 0.0:
            self.vida = self.vida - quantidade
            if self.vida <= 0:
                self.vida = 0
                self.game_over = True
            else:
                self.tempo_invulneravel = 1.2
                self.tempo_parado = 0.4
            return True
        return False

    def atualizar(self, dt, teclas, mundo, historico_teclas=None):
        # atualiza o deslize do personagem quadro a quadro usando 'dt' (tempo decorrido).
        self.movendo_neste_quadro = False
        restante = dt
        velocidade = VELOCIDADE * MULTIPLICADOR_VELOCIDADE
        # variável booleana de controle para encerrar o while sem usar 'break' ou 'continue'.
        continuar_loop = True

        while restante > 0 and continuar_loop:
            pode_mover = True

            # se estiver parado em uma célula, lê o teclado para iniciar o próximo passo.
            if not self.em_movimento:
                dx, dy = self._direcao(teclas, historico_teclas)
                if not self._comecar_passo(dx, dy, mundo):
                    continuar_loop = False
                    pode_mover = False

            # se houver um passo ativo, desloca os pixels na direção da célula de destino.
            if pode_mover:
                alvo_x = self.destino_x * TAMANHO_CELULA
                alvo_y = self.destino_y * TAMANHO_CELULA
                diferenca_x = alvo_x - self.x
                diferenca_y = alvo_y - self.y
                distancia = (diferenca_x ** 2 + diferenca_y ** 2) ** 0.5

                if distancia == 0:
                    self._chegar(mundo)
                else:
                    self.movendo_neste_quadro = True
                    passo = velocidade * restante
                    if distancia <= passo:
                        # alcançou ou ultrapassou o centro da célula de destino neste quadro.
                        self.x = float(alvo_x)
                        self.y = float(alvo_y)
                        self._chegar(mundo)
                        restante -= distancia / velocidade
                    else:
                        # ainda está no meio do caminho: avança proporcionalmente.
                        proporcao = passo / distancia
                        self.x += diferenca_x * proporcao
                        self.y += diferenca_y * proporcao
                        restante = 0

        if self.movendo_neste_quadro:
            self.tempo_animacao += dt
            self.tempo_respiracao = 0.0
        else:
            self.tempo_animacao = 0.0
            self.tempo_respiracao += dt

        # desconta o tempo dos cronômetros de invulnerabilidade e paralisação.
        self.tempo_invulneravel -= dt / 1.5
        self.tempo_parado -= dt / 1.5
        if self.tempo_invulneravel <= 0:
            self.tempo_invulneravel = 0.0
        if self.tempo_parado <= 0:
            self.tempo_parado = 0.0

        # ATUALIZAÇÃO DO COOLDOWN E ANIMAÇÃO DE ATAQUE 
        if self.tempo_cooldown_ataque > 0:
            self.tempo_cooldown_ataque -= dt
            self.tempo_animacao_ataque += dt
            if self.tempo_cooldown_ataque <= 0:
                self.tempo_cooldown_ataque = 0.0
                self.atacando = False

    def desenhar(self, tela):
        # desenha o personagem na tela, alternando a visibilidade para piscar quando invulnerável.
        if self.tempo_invulneravel <= 0 or int(self.tempo_invulneravel * 12) % 2 == 0:
            imagem = self.imagem if self.direcao_lateral == 1 else self.imagem_esquerda
            x = round(self.x)
            y = round(self.y)
            dx, dy = self.direcao_olhar
            if (
                self.atacando
                and dy < 0
                and self.item_selecionado == "Espada"
                and self.ataque_cima
            ):
                quadros = self.ataque_cima
                progresso = self.tempo_animacao_ataque / self.duracao_cooldown
                indice = min(int(progresso * len(quadros)), len(quadros) - 1)
                imagem = quadros[indice]
                y -= imagem.get_height() - TAMANHO_CELULA
            elif (
                self.atacando
                and dy > 0
                and self.item_selecionado == "Espada"
                and self.ataque_baixo
            ):
                quadros = self.ataque_baixo
                progresso = self.tempo_animacao_ataque / self.duracao_cooldown
                indice = min(int(progresso * len(quadros)), len(quadros) - 1)
                imagem = quadros[indice]
            elif self.atacando and dx and self.item_selecionado == "Espada":
                quadros = self.ataque_direita if dx > 0 else self.ataque_esquerda
                progresso = self.tempo_animacao_ataque / self.duracao_cooldown
                indice = min(int(progresso * len(quadros)), len(quadros) - 1)
                imagem = quadros[indice]
                if dx < 0:
                    x -= imagem.get_width() - TAMANHO_CELULA
            elif self.movendo_neste_quadro:
                if self.direcao_olhar == (0, -1):
                    quadros = self.caminhada_costas
                elif self.direcao_olhar == (0, 1):
                    quadros = self.caminhada_frente
                elif self.direcao_lateral == -1:
                    quadros = self.caminhada_esquerda
                else:
                    quadros = self.caminhada_direita
                imagem = quadros[int(self.tempo_animacao * FPS_CAMINHADA) % len(quadros)]
            elif self.direcao_olhar == (0, -1):
                imagem = self.imagem_costas
            elif self.direcao_olhar == (0, 1):
                imagem = self.caminhada_frente[0]
            else:
                quadros = self.respiracao_direita
                if self.direcao_lateral == -1:
                    quadros = self.respiracao_esquerda
                imagem = quadros[int(self.tempo_respiracao * 8) % len(quadros)]

            tela.blit(imagem, (x, y))

            if (
                self.atacando
                and dy
                and self.item_selecionado == "Espada"
                and ((dy > 0 and not self.ataque_baixo)
                     or (dy < 0 and not self.ataque_cima))
            ):
                img_espada = self.ataque_costas if dy < 0 else self.ataque_frente
                if img_espada is not None:
                    tela.blit(img_espada, (round(self.x), round(self.y + dy * TAMANHO_CELULA)))

    def _direcao(self, teclas, historico_teclas=None):
        # lê a pilha de teclas pressionadas do fim para o início (priorizando a mais recente).
        direcao = (0, 0)
        if historico_teclas:
            indice = len(historico_teclas) - 1
            while indice >= 0 and direcao == (0, 0):
                tecla = historico_teclas[indice]
                if teclas[tecla] and tecla in DIRECOES_TECLAS:
                    direcao = DIRECOES_TECLAS[tecla]
                indice -= 1

        if direcao == (0, 0):
            if teclas[pygame.K_w] or teclas[pygame.K_UP]:
                direcao = (0, -1)
            elif teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
                direcao = (0, 1)
            elif teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
                direcao = (-1, 0)
            elif teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
                direcao = (1, 0)
        return direcao

    def _comecar_passo(self, dx, dy, mundo):
        # inicia o movimento para a célula vizinha se ela for caminhável e o jogador não estiver travado ou atacando.
        if dx == 0 and dy == 0:
            return False
        if self.tempo_parado > 0 or self.atacando:
            return False

        # Vira mesmo diante de uma parede e mantem esse lado quando para.
        if self.direcao_olhar != (dx, dy):
            self.tempo_animacao = 0.0
            self.tempo_respiracao = 0.0
        self.direcao_olhar = (dx, dy)
        if dx != 0:
            self.direcao_lateral = dx

        proximo_x = self.grade_x + dx
        proximo_y = self.grade_y + dy
        
        # Passamos 'self' para a função pode_andar verificar o inventário (chaves)
        if not pode_andar(mundo, proximo_x, proximo_y, self):
            self.movendo_neste_quadro = False
            return False

        self.destino_x = proximo_x
        self.destino_y = proximo_y
        self.em_movimento = True
        return True

    def _chegar(self, mundo):
        # executa quando o jogador termina de deslizar até a célula de destino.
        if not identificando_buraco(mundo, self.destino_x, self.destino_y):
            self.grade_x = self.destino_x
            self.grade_y = self.destino_y
            self.passos_seguros.append((self.grade_x, self.grade_y))
            self.em_movimento = False
        else:
            self.levar_dano(0.5)
            destino_seguro = self.passos_seguros[-1]
            if mundo.ident == "ala_oeste_a":
                destino_seguro = self._ponto_seguro_ala_oeste(mundo)
            self.definir_posicao(destino_seguro[0], destino_seguro[1])
            self.tempo_parado = 1.0
            self.em_movimento = False

    def _ponto_seguro_ala_oeste(self, mundo):
        # Cada lado do abismo tem uma plataforma fixa segura para reaparecer.
        meio = len(mundo.grade[0]) // 2
        lado = 1 if self.grade_x <= meio else -1
        candidato = (2, 8) if lado == 1 else (14, 8)
        if not identificando_buraco(mundo, *candidato) and pode_andar(mundo, *candidato, self):
            return candidato

        for distancia in range(1, meio + 1):
            x = candidato[0] + distancia * lado
            if not 0 <= x < len(mundo.grade[0]):
                break
            for y in range(7, 10):
                if pode_andar(mundo, x, y, self) and not identificando_buraco(mundo, x, y):
                    return x, y

        return self.passos_seguros[0]

    @property
    def item_selecionado(self):
        if self.slot_selecionado < len(self.inventario):
            return self.inventario[self.slot_selecionado]
        return None

    def receber_itens(self, itens):
        self.inventario.extend(itens)
        self.tem_espada = "Espada" in self.inventario
        self.tem_arco = "Arco" in self.inventario
        self.tem_chave_prata = "Chave de Prata" in self.inventario
        self.tem_chave_dourada = "Chave Dourada" in self.inventario
        self.tem_cajado = "Cajado Mágico" in self.inventario

    def ataque(self, inimigos=None, chefe=False):
        # executa um ataque básico na célula adjacente para a qual o jogador está olhando.
        if (
            self.item_selecionado != "Espada"
            or self.tempo_cooldown_ataque > 0.0
            or self.tempo_parado > 0
            or self.atacando
        ):
            return False

        self.tempo_cooldown_ataque = self.duracao_cooldown
        self.tempo_animacao_ataque = 0.0
        self.atacando = True

        dx, dy = self.direcao_olhar
        folga_frente = round(TAMANHO_CELULA * 0.3)
        folga_lado = -round(TAMANHO_CELULA * 0.2)

        if dx != 0:
            expansao_x, expansao_y = folga_frente, folga_lado
        else:
            expansao_x, expansao_y = folga_lado, folga_frente

        # cria a area de ataque um bloco a frente com alcance frontal e largura reduzida.
        area_ataque = pygame.Rect(
            round(self.x + dx * TAMANHO_CELULA),
            round(self.y + dy * TAMANHO_CELULA),
            TAMANHO_CELULA,
            TAMANHO_CELULA,
        ).inflate(expansao_x, expansao_y)

        # verifica se algum inimigo vivo encostou na area do golpe.
        if inimigos is not None:
            for inimigo in inimigos:
                if not inimigo.morto:
                    rect_inimigo = pygame.Rect(
                        round(inimigo.x),
                        round(inimigo.y),
                        TAMANHO_CELULA,
                        TAMANHO_CELULA,
                    )
                    if area_ataque.colliderect(rect_inimigo):
                        inimigo.levar_dano(1)
        if (chefe and chefe.get("tipo") != "chefao" and not chefe["morto"]
                and area_ataque.colliderect(retangulo_lagarto(chefe))):
            ferir_lagarto(chefe, 1, "espada")

    def atacar_arco(self, flechas, quadros_animacao=None):
        # dispara uma flecha na direção do olhar caso o item selecionado seja "Arco".
        if (
            self.item_selecionado != "Arco"
            or self.tempo_cooldown_ataque > 0.0
            or self.tempo_parado > 0
            or self.atacando
        ):
            return False

        self.tempo_cooldown_ataque = self.duracao_cooldown * 1.25
        self.tempo_animacao_ataque = 0.0
        self.atacando = True

        nova_flecha = Flecha(
            x=self.x,
            y=self.y,
            direcao=self.direcao_olhar,
            dano=1,
            velocidade=450.0,
            quadros=quadros_animacao,
        )
        flechas.append(nova_flecha)
        return True
