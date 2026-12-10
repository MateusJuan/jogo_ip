"""Reproduz a mesma trilha durante todo o jogo, em todos os mapas."""

import logging
from pathlib import Path

import pygame


PASTA_MUSICAS = Path(__file__).resolve().parent.parent / "assets" / "musicas"
ARQUIVO_TRILHA = "tema_principal.ogg"
IDENTIFICADORES_MAPAS = (
    "lobby",
    "salao",
    "labirinto",
    "ala_oeste_b",
    "galeria",
    "ala_leste",
    "torre",
    "vitoria",
)
TRILHAS_MAPAS = {mapa: ARQUIVO_TRILHA for mapa in IDENTIFICADORES_MAPAS}
VOLUME_MUSICA = 0.5
TEMPO_TRANSICAO = 3.0
TEMPO_ETAPA = TEMPO_TRANSICAO / 2

logger = logging.getLogger(__name__)


class TrilhaSonora:
    def __init__(self):
        self.disponivel = pygame.mixer.get_init() is not None
        self.faixa_atual = None
        self._pedida = None
        self._sons = {}
        self._canal = None
        self._volume = 0.0
        self._volume_inicial = 0.0
        self._volume_final = 0.0
        self._tempo = 0.0
        self._fase = None
        if not self.disponivel:
            return

        if pygame.mixer.get_num_channels() < 1:
            pygame.mixer.set_num_channels(1)
        pygame.mixer.set_reserved(1)
        self._canal = pygame.mixer.Channel(0)
        self._canal.set_volume(0.0)
        try:
            self._sons["geral"] = pygame.mixer.Sound(
                str(PASTA_MUSICAS / ARQUIVO_TRILHA)
            )
        except (pygame.error, OSError) as erro:
            logger.warning("Não foi possível carregar a trilha do jogo: %s", erro)

    def tocar_mapa(self, identificador, reiniciar=False):
        """Garante a trilha geral sem reiniciá-la ao mudar ou reiniciar um mapa."""
        if not self.disponivel or "geral" not in self._sons:
            return
        if not pygame.mixer.get_init():
            self.disponivel = False
            return

        self._pedida = "geral"
        if self._canal.get_busy():
            if self._fase == "saindo":
                self._preparar_etapa("entrando", VOLUME_MUSICA)
            return

        self._canal.set_volume(0.0)
        self._volume = 0.0
        self._canal.play(self._sons["geral"], loops=-1)
        self.faixa_atual = "geral"
        self._preparar_etapa("entrando", VOLUME_MUSICA)

    def parar(self):
        if not self.disponivel or self._canal is None:
            return
        if not pygame.mixer.get_init():
            self.disponivel = False
            return
        if self._fase == "saindo":
            return
        if not self._canal.get_busy():
            self.faixa_atual = None
            self._fase = None
            return
        self._pedida = None
        self._preparar_etapa("saindo", 0.0)

    def _preparar_etapa(self, fase, volume_final):
        self._fase = fase
        self._volume_inicial = self._volume
        self._volume_final = volume_final
        self._tempo = 0.0

    def atualizar(self, dt):
        if not self.disponivel:
            return
        if not pygame.mixer.get_init():
            self.disponivel = False
            return
        if self._fase is None:
            return

        self._tempo = min(TEMPO_ETAPA, self._tempo + max(0.0, dt))
        progresso = self._tempo / TEMPO_ETAPA
        suave = progresso * progresso * (3.0 - 2.0 * progresso)
        self._volume = self._volume_inicial + (
            self._volume_final - self._volume_inicial
        ) * suave
        self._canal.set_volume(self._volume)

        if progresso < 1.0:
            return
        if self._fase == "saindo":
            self._canal.stop()
            self._volume = 0.0
            self._canal.set_volume(0.0)
            self.faixa_atual = None
        self._fase = None

    def encerrar(self):
        if self.disponivel and pygame.mixer.get_init() and self._canal is not None:
            self._canal.set_volume(0.0)
            self._canal.stop()
        self._sons.clear()
        self.disponivel = False
        self.faixa_atual = None
