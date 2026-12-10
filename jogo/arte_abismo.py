from functools import lru_cache

import pygame

from jogo.blocos import BURACOS
from jogo.configuracoes import TAMANHO_CELULA, TAMANHO_MAPA


def _componentes(celulas):
    restantes = set(celulas)
    componentes = []
    while restantes:
        inicio = min(restantes)
        restantes.remove(inicio)
        pilha = [inicio]
        componente = [inicio]
        while pilha:
            x, y = pilha.pop()
            for vizinho in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if vizinho in restantes:
                    restantes.remove(vizinho)
                    pilha.append(vizinho)
                    componente.append(vizinho)
        componentes.append(tuple(componente))
    return tuple(componentes)


def _ponto_borda(px, py, lado, distancia, profundidade):
    celula = TAMANHO_CELULA
    if lado == "norte":
        return px + distancia, py + profundidade
    if lado == "sul":
        return px + distancia, py + celula - profundidade
    if lado == "oeste":
        return px + profundidade, py + distancia
    return px + celula - profundidade, py + distancia


def _desenhar_borda(arte, x, y, lado):
    celula = TAMANHO_CELULA
    px, py = x * celula, y * celula
    perfil = ((0, 0), (celula, 0), (celula, 6), (30, 5), (21, 8), (9, 5), (0, 7))
    pontos = [_ponto_borda(px, py, lado, distancia, profundidade)
              for distancia, profundidade in perfil]
    pygame.draw.polygon(arte, (15, 25, 32, 255), pontos)

    crista = ((1, 1), (8, 2), (15, 1), (22, 2), (31, 1), (38, 2))
    pygame.draw.lines(
        arte, (111, 127, 115, 255), False,
        [_ponto_borda(px, py, lado, distancia, profundidade)
         for distancia, profundidade in crista], 2,
    )
    sombra = ((0, 7), (12, 6), (23, 8), (celula, 6))
    pygame.draw.lines(
        arte, (5, 12, 21, 255), False,
        [_ponto_borda(px, py, lado, distancia, profundidade)
         for distancia, profundidade in sombra], 2,
    )

    marca = (x * 13 + y * 7) % 15 + 7
    fissura = ((marca, 2), (marca - 2, 4), (marca + 1, 6))
    pygame.draw.lines(
        arte, (30, 45, 48, 255), False,
        [_ponto_borda(px, py, lado, distancia, profundidade)
         for distancia, profundidade in fissura], 1,
    )


@lru_cache(maxsize=24)
def _criar_arte_abismo(celulas):
    celula = TAMANHO_CELULA
    largura = celula * TAMANHO_MAPA
    altura = celula * TAMANHO_MAPA
    buracos = set(celulas)
    textura = pygame.Surface((largura, altura), pygame.SRCALPHA)
    mascara = pygame.Surface((largura, altura), pygame.SRCALPHA)
    detalhes = pygame.Surface((largura, altura), pygame.SRCALPHA)

    for y in range(altura):
        proporcao = y / max(1, altura - 1)
        cor = (
            round(31 - 19 * proporcao),
            round(53 - 35 * proporcao),
            round(68 - 37 * proporcao),
            255,
        )
        pygame.draw.line(textura, cor, (0, y), (largura - 1, y))

    for x, y in celulas:
        pygame.draw.rect(mascara, (255, 255, 255, 255),
                         (x * celula, y * celula, celula, celula))

    for componente in _componentes(celulas):
        esquerda = min(x for x, _ in componente) * celula
        topo = min(y for _, y in componente) * celula
        direita = (max(x for x, _ in componente) + 1) * celula
        base = (max(y for _, y in componente) + 1) * celula
        centro_x = (esquerda + direita) // 2
        centro_y = (topo + base) // 2
        largura_componente = direita - esquerda
        altura_componente = base - topo

        # Camadas largas de água escura dão escala ao vazio sem pontilhado repetido.
        for proporcao, cor, espessura in (
            (0.88, (74, 119, 132, 35), 2),
            (0.66, (45, 88, 105, 42), 2),
            (0.43, (17, 42, 62, 48), 0),
        ):
            meia_largura = max(celula // 2, round(largura_componente * proporcao / 2))
            meia_altura = max(celula // 2, round(altura_componente * proporcao / 2))
            retangulo = pygame.Rect(
                centro_x - meia_largura, centro_y - meia_altura,
                meia_largura * 2, meia_altura * 2,
            )
            pygame.draw.ellipse(detalhes, cor, retangulo, espessura)

        fluxo = (
            (esquerda + largura_componente // 8, centro_y + altura_componente // 5),
            (centro_x - largura_componente // 7, centro_y - altura_componente // 9),
            (centro_x + largura_componente // 6, centro_y + altura_componente // 12),
            (direita - largura_componente // 9, centro_y - altura_componente // 5),
        )
        pygame.draw.lines(detalhes, (83, 133, 142, 38), False, fluxo, 2)

    textura.blit(detalhes, (0, 0))
    textura.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    recorte_anterior = textura.get_clip()
    for x, y in celulas:
        textura.set_clip(pygame.Rect(x * celula, y * celula, celula, celula))
        for lado, vizinho in (
            ("norte", (x, y - 1)), ("sul", (x, y + 1)),
            ("oeste", (x - 1, y)), ("leste", (x + 1, y)),
        ):
            if vizinho not in buracos and 0 <= vizinho[0] < TAMANHO_MAPA and 0 <= vizinho[1] < TAMANHO_MAPA:
                _desenhar_borda(textura, x, y, lado)
    textura.set_clip(recorte_anterior)

    return textura


def desenhar_abismo(tela, mundo):
    celulas = tuple(
        (x, y)
        for y, linha in enumerate(mundo.grade)
        for x, bloco in enumerate(linha)
        if bloco in BURACOS
    )
    if celulas:
        tela.blit(_criar_arte_abismo(celulas), (0, 0))
