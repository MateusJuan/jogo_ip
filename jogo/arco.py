import pygame
import math

from jogo.blocos import GALERIA_CHAO, SOLIDOS
from jogo.configuracoes import TAMANHO_CELULA, TAMANHO_MAPA
from jogo.lagarto import ferir_lagarto, retangulo_lagarto
from jogo.chefao import POSICAO_ESTATUA, acertar_olho, obter_olho_atingido


class Projetil:
    # Base compartilhada pelas flechas do jogador e pelo fogo hostil do lagarto.
    def __init__(self, x, y, direcao, dano=1, velocidade=450.0,
                 dono="jogador", tipo_dano="flecha", tempo_vida=1.5, quadros=None, fps_animacao = 9.0):
        dx, dy = direcao
        if dx == 0 and dy == 0:
            dx, dy = 1, 0

        tamanho = (dx**2 + dy**2) ** 0.5
        self.direcao = (dx / tamanho, dy / tamanho)
        self.vx = self.direcao[0] * velocidade
        self.vy = self.direcao[1] * velocidade

        self.x = x + TAMANHO_CELULA / 2
        self.y = y + TAMANHO_CELULA / 2
        self.dano = dano
        self.dono = dono
        self.tipo_dano = tipo_dano
        self.ativa = True
        self.tempo_vida = tempo_vida
        self.quadros = quadros or []
        self.fps_animacao = fps_animacao
        self.tempo_animacao = 0.0

    def retangulo(self):
        tamanho = 14 if self.tipo_dano == "fogo" else 10
        return pygame.Rect(round(self.x - tamanho / 2), round(self.y - tamanho / 2),
                           tamanho, tamanho)

    def _bateu_em_solido(self, mundo):
        coluna = int(self.x // TAMANHO_CELULA)
        linha = int(self.y // TAMANHO_CELULA)
        if coluna < 0 or linha < 0 or coluna >= TAMANHO_MAPA or linha >= TAMANHO_MAPA:
            return True
        if mundo is None:
            return False
        if mundo.ident == "sala_chefe":
            x, y = POSICAO_ESTATUA
            corpo_chefao = pygame.Rect(
                x * TAMANHO_CELULA, y * TAMANHO_CELULA,
                3 * TAMANHO_CELULA, 3 * TAMANHO_CELULA,
            )
            if corpo_chefao.collidepoint(round(self.x), round(self.y)):
                return not (self.dono == "jogador" and self.tipo_dano == "flecha")
        return mundo.grade[linha][coluna] in SOLIDOS

    def atualizar(self, dt, mundo=None, inimigos=None, jogador=False, chefe=False):
        if not self.ativa:
            return
        if self.tempo_vida <= 0:
            self.ativa = False
            return
        intervalo = min(max(0.0, dt), self.tempo_vida)
        # Subpassos evitam atravessar paredes ou alvos entre dois quadros.
        distancia = (self.vx ** 2 + self.vy ** 2) ** 0.5 * intervalo
        passos = max(1, int(distancia / (TAMANHO_CELULA / 4)) + 1)
        indice = 0
        while indice < passos and self.ativa:
            self.x += self.vx * intervalo / passos
            self.y += self.vy * intervalo / passos
            if self._bateu_em_solido(mundo):
                self.ativa = False
            else:
                self._atingir_alvos(mundo, inimigos, jogador, chefe)
            indice += 1
        self.tempo_vida = max(0.0, self.tempo_vida - max(0.0, dt))
        if self.tempo_vida == 0:
            self.ativa = False
        elif self.quadros and self.tipo_dano != "fogo":
            self.tempo_animacao += max(0.0, dt)

    def _atingir_alvos(self, mundo, inimigos, jogador, chefe):
        area = self.retangulo()
        if self.dono != "jogador":
            if jogador and not jogador.game_over:
                alvo = pygame.Rect(round(jogador.x), round(jogador.y),
                                   TAMANHO_CELULA, TAMANHO_CELULA)
                if area.colliderect(alvo):
                    jogador.levar_dano(self.dano)
                    self.ativa = False
        elif self.tipo_dano == "flecha" and mundo is not None and mundo.ident == "sala_chefe":
            posicao_olho = obter_olho_atingido(area)
            if posicao_olho is not None:
                acertar_olho(mundo.chefe, posicao_olho)
            # A estÃ¡tua sÃ³ recebe dano pelos quadrados dos olhos.
            if retangulo_lagarto(chefe).colliderect(area):
                self.ativa = False
            return
        elif self.tipo_dano == "flecha" and mundo is not None and self._atingir_olho(mundo, area):
            return
        elif chefe and not chefe["morto"] and area.colliderect(retangulo_lagarto(chefe)):
            ferir_lagarto(chefe, self.dano, self.tipo_dano)
            self.ativa = False
        elif inimigos is not None:
            acertou = False
            indice = 0
            while indice < len(inimigos) and not acertou:
                inimigo = inimigos[indice]
                if not inimigo.morto:
                    rect_inimigo = pygame.Rect(
                        round(inimigo.x),
                        round(inimigo.y),
                        TAMANHO_CELULA,
                        TAMANHO_CELULA,
                    )
                    if area.colliderect(rect_inimigo):
                        inimigo.levar_dano(self.dano)
                        self.ativa = False
                        acertou = True
                indice += 1

    def _atingir_olho(self, mundo, area):
        olhos = getattr(mundo, "olhos", None)
        if not olhos:
            return False

        for (x, y), ativado in olhos.items():
            alvo = pygame.Rect(
                x * TAMANHO_CELULA + 4,
                y * TAMANHO_CELULA + 4,
                TAMANHO_CELULA - 8,
                TAMANHO_CELULA - 8,
            )
            if area.colliderect(alvo):
                self.ativa = False
                if not ativado:
                    olhos[(x, y)] = True
                if not mundo.ponte_ativada and all(olhos.values()):
                    for ponte_x in range(5, 13):
                        mundo.grade[8][ponte_x] = GALERIA_CHAO
                    mundo.ponte_ativada = True
                return True
        return False

    def desenhar(self, tela):
        if not self.ativa:
            return

        if self.tipo_dano == "fogo":
            self._desenhar_fogo(tela)
        elif self.quadros:
            indice = int(self.tempo_animacao * self.fps_animacao) % len(self.quadros)
            angulo = -math.degrees(math.atan2(self.direcao[1], self.direcao[0]))
            sprite = pygame.transform.rotate(self.quadros[indice], angulo)
            rect = sprite.get_rect(center=(round(self.x), round(self.y)))
            tela.blit(sprite, rect)
        else:
            pygame.draw.rect(tela, (240, 210, 90), self.retangulo())

    def _desenhar_fogo(self, tela):
        centro = pygame.Vector2(self.x, self.y)
        rumo = pygame.Vector2(self.direcao)
        lateral = pygame.Vector2(-rumo.y, rumo.x)
        oscilacao = int(self.tempo_vida * 24) % 3
        pygame.draw.polygon(tela, (163, 50, 32),
                            (centro + rumo * 8, centro + lateral * 7, centro - rumo * 22,
                             centro - rumo * 12 + lateral * 2, centro - lateral * 7))
        pygame.draw.polygon(tela, (255, 129, 45),
                            (centro + rumo * 7, centro + lateral * 5, centro - rumo * 15,
                             centro - lateral * 5))
        pygame.draw.polygon(tela, (255, 228, 134),
                            (centro + rumo * 5, centro + lateral * 3, centro - rumo * 7,
                             centro - lateral * 3))
        for distancia, desvio in ((19, -4), (25, 3), (29, -2)):
            faisca = centro - rumo * (distancia + oscilacao) + lateral * desvio
            pygame.draw.rect(tela, (214, 83, 37), (round(faisca.x), round(faisca.y), 2, 2))


# Preserva a interface ja usada pelo arco.
Flecha = Projetil
