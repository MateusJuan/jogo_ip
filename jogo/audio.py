"""Reprodução contínua das trilhas específicas de cada mapa."""

import logging
import math
from pathlib import Path

import pygame


PASTA_MUSICAS = Path(__file__).resolve().parent.parent / "musica" / "audio"
TRILHAS_MAPAS = {
    "lobby": "01_entrada.mp3",
    "salao": "02_salao.mp3",
    "labirinto": "03_interruptores.mp3",
    "galeria": "04_abismo.mp3",
    "ala_leste": "05_lagarto.mp3",
    "torre": "06_guardiao.mp3",
    "vitoria": "07_vitoria_creditos.mp3",
}
ARQUIVO_CREDITOS = "08_creditos_loop.mp3"
VOLUME_MUSICA = 0.5
TEMPO_TRANSICAO = 3.0
TEMPO_ETAPA = TEMPO_TRANSICAO / 2
QUANTIDADE_CANAIS = 2

logger = logging.getLogger(__name__)


class TrilhaSonora:
    def __init__(self):
        self.disponivel = pygame.mixer.get_init() is not None
        self.faixa_atual = None
        self._pedida = None
        self._sons = {}
        self._canais = []
        self._canal = None
        self._canal_atual = None
        self._canal_saida = None
        self._canal_entrada = None
        self._faixas_canais = [None] * QUANTIDADE_CANAIS
        self._credito_loop = [False] * QUANTIDADE_CANAIS
        self._volumes = [0.0] * QUANTIDADE_CANAIS
        self._volumes_parada = [0.0] * QUANTIDADE_CANAIS
        self._volume_saida_inicial = 0.0
        self._volume_entrada_inicial = 0.0
        self._volume_total_inicial = 0.0
        self._volume = 0.0
        self._tempo = 0.0
        self._duracao = 0.0
        self._fase = None
        if not self.disponivel:
            return

        if pygame.mixer.get_num_channels() < QUANTIDADE_CANAIS:
            pygame.mixer.set_num_channels(QUANTIDADE_CANAIS)
        pygame.mixer.set_reserved(QUANTIDADE_CANAIS)
        self._canais = [
            pygame.mixer.Channel(indice) for indice in range(QUANTIDADE_CANAIS)
        ]
        self._canal = self._canais[0]
        for canal in self._canais:
            canal.set_volume(0.0)

        for faixa, arquivo in TRILHAS_MAPAS.items():
            try:
                # Carregar antes do jogo evita espera ao atravessar uma porta.
                self._sons[faixa] = pygame.mixer.Sound(str(PASTA_MUSICAS / arquivo))
            except (pygame.error, OSError) as erro:
                logger.warning("Não foi possível carregar a trilha %s: %s", faixa, erro)
        try:
            self._sons["creditos"] = pygame.mixer.Sound(
                str(PASTA_MUSICAS / ARQUIVO_CREDITOS)
            )
        except (pygame.error, OSError) as erro:
            logger.warning("Não foi possível carregar a trilha dos créditos: %s", erro)

    def tocar_mapa(self, identificador, reiniciar=False):
        faixa = identificador if identificador in TRILHAS_MAPAS else None
        self._solicitar(faixa, reiniciar)

    def parar(self):
        self._solicitar(None)

    def _solicitar(self, faixa, reiniciar=False):
        if faixa not in self._sons:
            faixa = None
        if not self.disponivel or (faixa == self._pedida and not reiniciar):
            return
        if not pygame.mixer.get_init():
            self.disponivel = False
            return

        self._pedida = faixa
        if faixa is None:
            self._iniciar_parada()
            return

        if reiniciar:
            self._iniciar_troca(faixa, reiniciar=True)
            return

        canal_da_faixa = self._canal_da_faixa(faixa)
        if canal_da_faixa is not None:
            if self._fase == "trocando" and canal_da_faixa == self._canal_saida:
                # Se o jogador voltar pela porta, reverte o crossfade atual.
                self._iniciar_transicao(self._canal_entrada, self._canal_saida)
            elif self._fase == "parando":
                outros = [
                    indice
                    for indice in self._canais_ativos()
                    if indice != canal_da_faixa
                ]
                if outros:
                    saida = max(outros, key=lambda i: self._volumes[i])
                    self._iniciar_transicao(saida, canal_da_faixa)
                else:
                    self._iniciar_entrada(canal_da_faixa)
            else:
                self._canal_atual = canal_da_faixa
                self._canal = self._canais[canal_da_faixa]
                self.faixa_atual = faixa
            return

        self._iniciar_troca(faixa)

    def _canais_ativos(self):
        return [
            indice
            for indice, faixa in enumerate(self._faixas_canais)
            if faixa is not None
        ]

    def _canal_da_faixa(self, faixa):
        for indice, faixa_canal in enumerate(self._faixas_canais):
            if faixa_canal == faixa:
                return indice
        return None

    def _iniciar_troca(self, faixa, reiniciar=False):
        ativos = self._canais_ativos()
        if not ativos:
            self._iniciar_faixa(faixa, 0)
            self._iniciar_entrada(0)
            return

        if len(ativos) == 1:
            saida = ativos[0]
            entrada = 1 - saida
        else:
            # Em pedidos muito rápidos, conserva o canal mais audível e reutiliza
            # o outro para a nova faixa. Assim sempre sobra áudio durante a troca.
            saida = max(ativos, key=lambda indice: self._volumes[indice])
            entrada = next(indice for indice in ativos if indice != saida)

        if reiniciar and len(ativos) == 1:
            # O jogo reinicia no começo do lobby, mas a transição continua suave.
            saida, entrada = ativos[0], 1 - ativos[0]

        self._parar_canal(entrada)
        self._iniciar_faixa(faixa, entrada)
        self._iniciar_transicao(saida, entrada)

    def _iniciar_faixa(self, faixa, indice):
        canal = self._canais[indice]
        canal.set_volume(0.0)
        canal.play(self._sons[faixa], loops=0 if faixa == "vitoria" else -1)
        self._credito_loop[indice] = False
        if faixa == "vitoria" and "creditos" in self._sons:
            try:
                canal.queue(self._sons["creditos"])
                self._credito_loop[indice] = True
            except (AttributeError, pygame.error) as erro:
                logger.warning("Não foi possível enfileirar a trilha dos créditos: %s", erro)
        self._faixas_canais[indice] = faixa
        self._volumes[indice] = 0.0

    def _iniciar_entrada(self, indice):
        self._fase = "entrando"
        self._tempo = 0.0
        self._duracao = TEMPO_ETAPA
        self._canal_atual = indice
        self._canal_saida = None
        self._canal_entrada = indice
        self._volume_entrada_inicial = self._volumes[indice]
        self._canal = self._canais[indice]
        self.faixa_atual = self._faixas_canais[indice]

    def _iniciar_transicao(self, saida, entrada):
        self._fase = "trocando"
        self._tempo = 0.0
        self._duracao = TEMPO_TRANSICAO
        self._canal_saida = saida
        self._canal_entrada = entrada
        self._canal_atual = entrada
        self._volume_saida_inicial = self._volumes[saida]
        self._volume_entrada_inicial = self._volumes[entrada]
        self._volume_total_inicial = math.hypot(
            self._volume_saida_inicial, self._volume_entrada_inicial
        )
        self._canal = self._canais[entrada]
        self.faixa_atual = self._faixas_canais[entrada]

    def _iniciar_parada(self):
        ativos = self._canais_ativos()
        if not ativos:
            self._fase = None
            self.faixa_atual = None
            return
        self._fase = "parando"
        self._tempo = 0.0
        self._duracao = TEMPO_ETAPA
        self._volumes_parada = self._volumes.copy()

    def _parar_canal(self, indice):
        canal = self._canais[indice]
        canal.set_volume(0.0)
        canal.stop()
        self._faixas_canais[indice] = None
        self._credito_loop[indice] = False
        self._volumes[indice] = 0.0

    def _silenciar(self):
        for indice in range(len(self._canais)):
            self._parar_canal(indice)
        self.faixa_atual = None
        self._canal_atual = None
        self._canal_saida = None
        self._canal_entrada = None
        self._fase = None
        self._volume = 0.0

    @staticmethod
    def _suavizar(progresso):
        return progresso * progresso * (3.0 - 2.0 * progresso)

    def _definir_volume(self, indice, volume):
        volume = max(0.0, min(VOLUME_MUSICA, volume))
        self._volumes[indice] = volume
        self._canais[indice].set_volume(volume)
        self._volume = max(self._volumes, default=0.0)

    def atualizar(self, dt):
        if not self.disponivel:
            return
        if not pygame.mixer.get_init():
            self.disponivel = False
            return
        self._manter_loop_creditos()
        if self._fase is None:
            return

        self._tempo = min(self._duracao, self._tempo + max(0.0, dt))
        progresso = min(1.0, self._tempo / self._duracao)
        suave = self._suavizar(progresso)

        if self._fase == "entrando":
            angulo = suave * math.pi / 2
            inicio = self._volume_entrada_inicial
            volume = inicio + (VOLUME_MUSICA - inicio) * math.sin(angulo)
            self._definir_volume(self._canal_entrada, volume)
            if progresso == 1.0:
                self._fase = None
            return

        if self._fase == "trocando":
            angulo = suave * math.pi / 2
            saida = self._volume_saida_inicial * math.cos(angulo)
            volume_total = self._volume_total_inicial + (
                VOLUME_MUSICA - self._volume_total_inicial
            ) * suave
            entrada = math.sqrt(max(0.0, volume_total**2 - saida**2))
            self._definir_volume(self._canal_saida, saida)
            self._definir_volume(self._canal_entrada, entrada)
            if progresso == 1.0:
                self._parar_canal(self._canal_saida)
                self._definir_volume(self._canal_entrada, VOLUME_MUSICA)
                self._canal_atual = self._canal_entrada
                self._canal = self._canais[self._canal_atual]
                self.faixa_atual = self._faixas_canais[self._canal_atual]
                self._canal_saida = None
                self._fase = None
            return

        if self._fase == "parando":
            multiplicador = math.cos(suave * math.pi / 2)
            for indice in range(len(self._canais)):
                if self._faixas_canais[indice] is not None:
                    self._definir_volume(
                        indice, self._volumes_parada[indice] * multiplicador
                    )
            if progresso == 1.0:
                self._silenciar()

    def _manter_loop_creditos(self):
        faixa_creditos = self._sons.get("creditos")
        if faixa_creditos is None:
            return
        for indice, deve_repetir in enumerate(self._credito_loop):
            if not deve_repetir:
                continue
            canal = self._canais[indice]
            try:
                ocupado = canal.get_busy()
                fila = canal.get_queue()
                if ocupado and fila is None:
                    # O canal termina a música de vitória e já está nos créditos;
                    # enfileirar novamente mantém a tela final tocando sem pausas.
                    canal.queue(faixa_creditos)
            except (AttributeError, pygame.error):
                continue

    def encerrar(self):
        if self.disponivel and pygame.mixer.get_init():
            self._silenciar()
        self._sons.clear()
        self.disponivel = False
        self.faixa_atual = None
