from functools import lru_cache

import pygame

from jogo.configuracoes import TAMANHO_CELULA, TAMANHO_MAPA


@lru_cache(maxsize=1)
def _criar_ornamentos():
    celula = TAMANHO_CELULA
    tamanho = celula * TAMANHO_MAPA
    ultima = TAMANHO_MAPA - 1
    arte = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)

    tochas = (
        (3, 0, "norte"), (13, 0, "norte"),
        (3, ultima, "sul"), (13, ultima, "sul"),
        (0, 3, "oeste"), (0, 13, "oeste"),
        (ultima, 3, "leste"), (ultima, 13, "leste"),
    )

    luz = pygame.Surface(arte.get_size(), pygame.SRCALPHA)
    centros = []
    for x, y, lado in tochas:
        cx = x * celula + celula // 2
        cy = y * celula + celula // 2
        deslocamento = {
            "norte": (0, 10), "sul": (0, -10),
            "oeste": (10, 0), "leste": (-10, 0),
        }[lado]
        centros.append((cx + deslocamento[0], cy + deslocamento[1]))

    for cx, cy in centros:
        for raio in range(40, 3, -4):
            alpha = round(24 * (1 - raio / 44) ** 2)
            pygame.draw.circle(luz, (219, 144, 76, alpha), (cx, cy), raio)
    arte.blit(luz, (0, 0))

    # Filetes de bronze acompanham as quatro rotas do salão até a rosa central.
    centro = (tamanho // 2, tamanho // 2)
    caminhos = (
        ((centro[0], celula + 18), (centro[0], centro[1] - 58)),
        ((centro[0], centro[1] + 58), (centro[0], tamanho - celula - 18)),
        ((celula + 18, centro[1]), (centro[0] - 58, centro[1])),
        ((centro[0] + 58, centro[1]), (tamanho - celula - 18, centro[1])),
    )
    for inicio, fim in caminhos:
        pygame.draw.line(arte, (39, 43, 43, 150), inicio, fim, 5)
        pygame.draw.line(arte, (138, 111, 72, 150), inicio, fim, 2)
        for passo in range(18, 220, 20):
            dx = 1 if fim[0] > inicio[0] else -1 if fim[0] < inicio[0] else 0
            dy = 1 if fim[1] > inicio[1] else -1 if fim[1] < inicio[1] else 0
            x, y = inicio[0] + dx * passo, inicio[1] + dy * passo
            pygame.draw.polygon(arte, (174, 137, 82, 180),
                                ((x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)))

    # Rosa dos quatro acessos, gravada como mosaico no piso.
    cx, cy = centro
    externo = ((cx, cy - 61), (cx + 61, cy), (cx, cy + 61), (cx - 61, cy))
    interno = ((cx, cy - 52), (cx + 52, cy), (cx, cy + 52), (cx - 52, cy))
    miolo = ((cx, cy - 42), (cx + 42, cy), (cx, cy + 42), (cx - 42, cy))
    pygame.draw.polygon(arte, (36, 40, 41, 245), externo)
    pygame.draw.polygon(arte, (157, 121, 73, 245), interno)
    pygame.draw.polygon(arte, (62, 70, 66, 250), miolo)
    pygame.draw.lines(arte, (195, 160, 99, 230), True, interno, 2)

    pontas = (
        ((cx, cy - 34), (cx + 13, cy), (cx, cy - 9), (cx - 13, cy)),
        ((cx + 34, cy), (cx, cy + 13), (cx + 9, cy), (cx, cy - 13)),
        ((cx, cy + 34), (cx - 13, cy), (cx, cy + 9), (cx + 13, cy)),
        ((cx - 34, cy), (cx, cy - 13), (cx - 9, cy), (cx, cy + 13)),
    )
    for pontos in pontas:
        pygame.draw.polygon(arte, (177, 148, 98, 235), pontos)
    pygame.draw.polygon(arte, (39, 49, 43, 255),
                        ((cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)))
    pygame.draw.polygon(arte, (111, 137, 96, 255),
                        ((cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)))

    for x, y, lado in tochas:
        cx = x * celula + celula // 2
        cy = y * celula + celula // 2
        if lado == "norte":
            base, ponta = (cx, cy + 12), (cx, cy + 2)
        elif lado == "sul":
            base, ponta = (cx, cy - 12), (cx, cy - 22)
        elif lado == "oeste":
            base, ponta = (cx + 12, cy), (cx + 22, cy)
        else:
            base, ponta = (cx - 12, cy), (cx - 22, cy)

        pygame.draw.circle(arte, (34, 35, 34, 255), base, 8)
        pygame.draw.circle(arte, (139, 102, 62, 255), base, 6, 2)
        pygame.draw.line(arte, (177, 135, 79, 255), base, ponta, 3)
        px, py = ponta
        pygame.draw.polygon(arte, (218, 104, 49, 255),
                            ((px - 4, py + 3), (px - 2, py - 4),
                             (px, py - 1), (px + 3, py - 7),
                             (px + 5, py + 3)))
        pygame.draw.polygon(arte, (255, 197, 105, 255),
                            ((px - 2, py + 2), (px, py - 3), (px + 3, py + 2)))

    return arte


def desenhar_salao(tela):
    tela.blit(_criar_ornamentos(), (0, 0))
