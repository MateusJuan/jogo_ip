import random

import pygame

from jogo.configuracoes import TAMANHO_CELULA


POSICAO_ESTATUA = (7, 7)
# Linha 2 da estátua: coluna 1 para o olho esquerdo, coluna 3 para o direito.
OLHO_ESQUERDO = (POSICAO_ESTATUA[0], POSICAO_ESTATUA[1] + 1)
OLHO_DIREITO = (POSICAO_ESTATUA[0] + 2, POSICAO_ESTATUA[1] + 1)
OLHOS = (OLHO_ESQUERDO, OLHO_DIREITO)
DURACAO_IMPACTO = 1.4


def criar_chefao():
    return {
        "tipo": "chefao",
        "x": float(POSICAO_ESTATUA[0] * TAMANHO_CELULA),
        "y": float(POSICAO_ESTATUA[1] * TAMANHO_CELULA),
        "morto": False,
        "vida": 6,
        "vida_max": 6,
        "estagio": 0,
        "olhos_atingidos": [False, False],
        "acertos_no_estagio": 0,
        "recompensa_criada": False,
        "impacto_restante": 0.0,
        "blocos": [
            {"x": 1.0, "y": 1.0, "eixo": "x", "direcao": 1},
            {"x": 13.0, "y": 13.0, "eixo": "y", "direcao": -1},
        ],
        "bloco_ativo": 0,
        "espera": 0.0,
        "movendo": False,
        "progresso": 0.0,
    }


def acertar_olho(chefe, posicao):
    if chefe["morto"] or chefe["impacto_restante"] > 0 or posicao not in OLHOS:
        return False
    indice = OLHOS.index(posicao)
    chefe["olhos_atingidos"][indice] = True
    chefe["vida"] -= 1
    chefe["acertos_no_estagio"] += 1
    if chefe["acertos_no_estagio"] >= 2:
        if chefe["estagio"] == 2:
            if chefe["movendo"]:
                bloco = chefe["blocos"][chefe["bloco_ativo"]]
                coordenada = "x" if bloco["eixo"] == "x" else "y"
                bloco[coordenada] += bloco["direcao"] * chefe["progresso"]
                chefe["progresso"] = 0.0
            chefe["morto"] = True
            chefe["impacto_restante"] = DURACAO_IMPACTO
            chefe["movendo"] = False
        else:
            chefe["estagio"] += 1
            chefe["olhos_atingidos"] = [False, False]
            chefe["acertos_no_estagio"] = 0
    return True


def _planejar_passo(chefe, jogador, bloco):
    # Escolhe primeiro o eixo que mais aproxima o bloco do jogador.
    centro_bloco_x = bloco["x"] + 1.5
    centro_bloco_y = bloco["y"] + 1.5
    dx = jogador.x / TAMANHO_CELULA + 0.5 - centro_bloco_x
    dy = jogador.y / TAMANHO_CELULA + 0.5 - centro_bloco_y
    eixos = ("x", "y") if abs(dx) >= abs(dy) else ("y", "x")
    chefe_area = pygame.Rect(POSICAO_ESTATUA[0], POSICAO_ESTATUA[1], 3, 3)

    for eixo in eixos:
        diferenca = dx if eixo == "x" else dy
        direcoes = (1 if diferenca >= 0 else -1, -1 if diferenca >= 0 else 1)
        for direcao in direcoes:
            x = bloco["x"] + (direcao if eixo == "x" else 0)
            y = bloco["y"] + (direcao if eixo == "y" else 0)
            area = pygame.Rect(round(x), round(y), 3, 3)
            if not (1 <= x <= 13 and 1 <= y <= 13) or area.colliderect(chefe_area):
                continue
            outro = chefe["blocos"][1 - chefe["bloco_ativo"]]
            if area.colliderect(pygame.Rect(round(outro["x"]), round(outro["y"]), 3, 3)):
                continue
            bloco["eixo"] = eixo
            bloco["direcao"] = direcao
            return True
    return False


def atualizar_chefao(chefe, dt, jogador):
    if chefe["morto"]:
        chefe["impacto_restante"] = max(0.0, chefe["impacto_restante"] - dt)
        return

    estagio = chefe["estagio"]
    duracao_passo = (0.42, 0.30, 0.20)[estagio]
    intervalo = (0.75, 0.48, 0.24)[estagio]
    if chefe["movendo"]:
        chefe["progresso"] += max(0.0, dt) / duracao_passo
        if chefe["progresso"] >= 1.0:
            bloco = chefe["blocos"][chefe["bloco_ativo"]]
            if bloco["eixo"] == "x":
                bloco["x"] += bloco["direcao"]
            else:
                bloco["y"] += bloco["direcao"]
            chefe["movendo"] = False
            chefe["progresso"] = 0.0
            chefe["espera"] = intervalo
            chefe["bloco_ativo"] = 1 - chefe["bloco_ativo"]
    else:
        bloco = chefe["blocos"][chefe["bloco_ativo"]]
        passo_disponivel = _planejar_passo(chefe, jogador, bloco)
        chefe["espera"] = max(0.0, chefe["espera"] - max(0.0, dt))
        if chefe["espera"] == 0.0 and passo_disponivel:
            chefe["movendo"] = True
            chefe["progresso"] = 0.0

    # O bloco sÃ³ causa dano no intervalo em que estÃ¡ deslizando uma cÃ©lula.
    if chefe["movendo"] and chefe["progresso"] > 0.0:
        bloco = chefe["blocos"][chefe["bloco_ativo"]]
        x, y = bloco["x"], bloco["y"]
        if bloco["eixo"] == "x":
            x += bloco["direcao"] * chefe["progresso"]
        else:
            y += bloco["direcao"] * chefe["progresso"]
        area_bloco = pygame.Rect(round(x * TAMANHO_CELULA), round(y * TAMANHO_CELULA),
                                 3 * TAMANHO_CELULA, 3 * TAMANHO_CELULA)
        area_jogador = pygame.Rect(round(jogador.x), round(jogador.y),
                                   TAMANHO_CELULA, TAMANHO_CELULA)
        if area_bloco.colliderect(area_jogador):
            jogador.levar_dano(0.5)


def desenhar_chefao(tela, chefe, imagens):
    x, y = POSICAO_ESTATUA
    area = pygame.Rect(x * TAMANHO_CELULA, y * TAMANHO_CELULA,
                       3 * TAMANHO_CELULA, 3 * TAMANHO_CELULA)
    if chefe["morto"]:
        tela.blit(imagens["chefao_sprites"][9], area)
        _desenhar_blocos(tela, chefe, imagens)
        if chefe["impacto_restante"] > 0:
            for linha in range(3):
                for coluna in range(3):
                    if random.random() < 0.72:
                        quadro = random.choice(imagens["impactos_chefao"])
                        tela.blit(quadro, (area.x + coluna * TAMANHO_CELULA,
                                           area.y + linha * TAMANHO_CELULA))
        return

    estado_olhos = chefe["olhos_atingidos"]
    variante = 0 if not any(estado_olhos) else (1 if estado_olhos[0] else 2)
    indice = chefe["estagio"] * 3 + variante
    tela.blit(imagens["chefao_sprites"][indice], area)

    _desenhar_blocos(tela, chefe, imagens)


def _desenhar_blocos(tela, chefe, imagens):
    for indice_bloco, bloco in enumerate(chefe["blocos"]):
        px, py = bloco["x"], bloco["y"]
        ativo = chefe["movendo"] and indice_bloco == chefe["bloco_ativo"]
        if not chefe["morto"] and not chefe["movendo"] and indice_bloco == chefe["bloco_ativo"]:
            direcao = bloco["direcao"]
            if bloco["eixo"] == "x":
                perigo_x = bloco["x"] + (3 if direcao > 0 else -1)
                perigo_y = bloco["y"] + 1
            else:
                perigo_x = bloco["x"] + 1
                perigo_y = bloco["y"] + (3 if direcao > 0 else -1)
            tela.blit(imagens["perigo"], (round(perigo_x * TAMANHO_CELULA),
                                           round(perigo_y * TAMANHO_CELULA)))
        if ativo:
            if bloco["eixo"] == "x":
                px += bloco["direcao"] * chefe["progresso"]
            else:
                py += bloco["direcao"] * chefe["progresso"]
        imagem = (imagens["bloco_chefe_movendo"] if ativo
                  else imagens["bloco_chefe_parado"])
        tela.blit(imagem, (round(px * TAMANHO_CELULA), round(py * TAMANHO_CELULA)))


def obter_olho_atingido(area):
    x, y = POSICAO_ESTATUA
    corpo = pygame.Rect(x * TAMANHO_CELULA, y * TAMANHO_CELULA,
                        3 * TAMANHO_CELULA, 3 * TAMANHO_CELULA)
    if not area.colliderect(corpo):
        return None
    meio = corpo.centerx
    return OLHO_ESQUERDO if area.centerx < meio else OLHO_DIREITO
