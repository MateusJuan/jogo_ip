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
        arte, (101, 91, 76, 255), False,
        [_ponto_borda(px, py, lado, distancia, profundidade)
         for distancia, profundidade in crista], 2,
    )
    sombra = ((0, 7), (12, 6), (23, 8), (celula, 6))
    pygame.draw.lines(
        arte, (5, 7, 12, 255), False,
        [_ponto_borda(px, py, lado, distancia, profundidade)
         for distancia, profundidade in sombra], 2,
    )

    # Pequenas quebras de pedra marcam a borda irregular do vão.
    marca = (x * 13 + y * 7) % 15 + 7
    pygame.draw.line(
        arte, (40, 34, 30, 255),
        _ponto_borda(px, py, lado, marca, 2),
        _ponto_borda(px, py, lado, marca - 2, 5), 1,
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

    # O fundo quase preto cria um fosso profundo, sem reflexos ou marcas de água.
    textura.fill((7, 8, 12, 255))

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

        # Silhuetas discretas de alvenaria no fundo reforçam a profundidade do fosso.
        pygame.draw.line(
            detalhes, (36, 34, 34, 95),
            (esquerda + largura_componente // 5, centro_y),
            (direita - largura_componente // 5, centro_y), 1,
        )
        pygame.draw.line(
            detalhes, (24, 24, 28, 110),
            (centro_x, topo + altura_componente // 4),
            (centro_x, base - altura_componente // 4), 1,
        )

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
