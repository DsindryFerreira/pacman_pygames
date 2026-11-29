import json

import pygame
from fantasma_aleatorio import FantasmaAleatorio
from fantasma_perseguidor import FantasmaPerseguidor
from fantasma_parado import FantasmaParado
from pacman import Pacman
from constantes import ARQUIVO_RECORDE, COR_FANTASMA_PERSEGUIDOR, COR_VERMELHO, TAMANHO_CELULA, COR_AZUL, COR_BRANCO, PONTOS_POR_PELLETS, COR_VERDE, PONTOS_POR_SUPER_PELLETS, VIDAS_INICIAIS, COR_FANTASMA_ALEATORIO, COR_FANTASMA_PARADO, PASTA_MAP, ALTURA_PLACAR
import random
import math

TIPOS_FANTASMA = {
    "aleatorio": (FantasmaAleatorio, COR_FANTASMA_ALEATORIO),
    "perseguidor": (FantasmaPerseguidor, COR_FANTASMA_PERSEGUIDOR),
    "parado": (FantasmaParado, COR_FANTASMA_PARADO),
}

FORMATO_CORACAO = [
        "01100110",
        "11111111",
        "11111111",
        "11111111",
        "01111110", 
        "00111100",
        "00011000"
] 

class SemVidasError(Exception):
    """Exceção personalizada lançada quando o jogador perde todas as vidas"""

class Jogo:
    """
    Controla o estado geral da partida: pontuação, pellets restantes. 
    A pontuação é "privado" (self._pontuacao) e só pode ser lido de fora através
    da propriedade "pontuacao".
    """

    def __init__(self):
        self._pontuacao = 0
        self._vidas = VIDAS_INICIAIS
        self.recorde = self.carregar_recorde()
        self.contador = 0

        self.iniciar_fase(1)

    def iniciar_fase(self, numero):
        self.numero_fase = numero
        fase = self.carregar_fase(numero)
        self.labirinto = fase["LABIRINTO"]

        linha_pacman, coluna_pacman = fase["POSICAO_PACMAN"]
        self.posicao_inicial_pacman = (linha_pacman, coluna_pacman)
        self.pacman = Pacman(linha_pacman, coluna_pacman)

        self.pellets = self.criar_pellets()
        self.super_pellets = self.criar_super_pellets()
        self.pellets_vida = self.criar_pellets_vida()

        self.fantasmas = []
        for dados in fase.get("FANTASMAS", []):
            classe, cor = TIPOS_FANTASMA[dados["TIPO"]]
            linha, coluna = dados["POSICAO"]
            self.fantasmas.append(classe(linha, coluna, cor))

    @property
    def pontuacao(self):
        return self._pontuacao

    @property
    def vidas(self):
        return self._vidas

    def tamanho_tela(self):
        largura = len(self.labirinto[0]) * TAMANHO_CELULA
        altura = len(self.labirinto) * TAMANHO_CELULA + ALTURA_PLACAR
        return largura, altura

    def atualizar(self):
        posicao_atual = self.pacman.posicao()
        if posicao_atual in self.pellets:
            self.pellets.remove(posicao_atual)
            self._pontuacao += PONTOS_POR_PELLETS
        elif posicao_atual in self.super_pellets:
            self.super_pellets.remove(posicao_atual)
            self._pontuacao += PONTOS_POR_SUPER_PELLETS
        elif posicao_atual in self.pellets_vida:
            self.pellets_vida.remove(posicao_atual)
            if self._vidas != VIDAS_INICIAIS:
                self._vidas += 1

        self.contador += 1
        if self.contador % 15 == 0:
            for fantasma in self.fantasmas:
                fantasma.mover(self.pacman, self.labirinto)

        for fantasma in self.fantasmas:
            if fantasma.posicao() == self.pacman.posicao():
                fantasma.voltar_ao_inicio()
                self.perde_vida()

    def desenhar_labirinto(self, tela):
       
        for linha in range(len(self.labirinto)):
            for coluna in range(len(self.labirinto[0])):
                if self.labirinto[linha][coluna] == 1:
                    retangulo = pygame.Rect(
                        coluna * TAMANHO_CELULA,
                        linha * TAMANHO_CELULA,
                        TAMANHO_CELULA,
                        TAMANHO_CELULA
                    )
                    pygame.draw.rect(tela, COR_AZUL, retangulo)

    def criar_pellets(self):
        pellets = {
            (linha, coluna)
            for linha in range(len(self.labirinto))
            for coluna in range(len(self.labirinto[0]))
            if self.labirinto[linha][coluna] == 0
        }

        pellets.remove(self.pacman.posicao())

        return pellets

    def criar_super_pellets(self):
        super_pellets = random.sample(list(self.pellets), 4)
        for pellet in super_pellets:
            self.pellets.remove(pellet)

        return super_pellets

    def criar_pellets_vida(self):
        pellets_vida = random.sample(list(self.pellets), 1)
        for pellet in pellets_vida:
            self.pellets.remove(pellet)

        return pellets_vida
        

    def desenhar_pellets(self, tela):
        
        for linha, coluna in self.pellets:
            centro_x = coluna * TAMANHO_CELULA + TAMANHO_CELULA // 2
            centro_y = linha * TAMANHO_CELULA + TAMANHO_CELULA // 2
            pygame.draw.circle(tela, COR_BRANCO, (centro_x, centro_y), TAMANHO_CELULA // 10)

    def desenha_super_pellets(self, tela):
        for linha, coluna in self.super_pellets:
            centro_x = coluna * TAMANHO_CELULA + TAMANHO_CELULA // 2
            centro_y = linha * TAMANHO_CELULA + TAMANHO_CELULA // 2
            pygame.draw.circle(tela, COR_VERDE, (centro_x, centro_y), TAMANHO_CELULA // 6)

    def desenha_pellets_vida(self, tela):
    
        for linha, coluna in self.pellets_vida:
            px = max(2, int((TAMANHO_CELULA * 0.55) // 8))
            inicio_x = coluna * TAMANHO_CELULA + (TAMANHO_CELULA - px * 8) // 2
            inicio_y = linha * TAMANHO_CELULA + (TAMANHO_CELULA - px * 7) // 2
            
            for l_idx, row in enumerate(FORMATO_CORACAO):
                for c_idx, char in enumerate(row):
                    if char == "1":
                        pygame.draw.rect(
                            tela, 
                            COR_VERMELHO, 
                            (inicio_x + c_idx * px, inicio_y + l_idx * px, px, px)
                        )

    def perde_vida(self):
        self._vidas -= 1
        self.pacman.linha, self.pacman.coluna = self.posicao_inicial_pacman
        if self._vidas == 0:
            raise SemVidasError("O jogador perdeu todas as vidas!")

    def salvar_recorde(self):
        with open(ARQUIVO_RECORDE, "w", encoding="utf-8") as arquivo:
            json.dump({"recorde": self._pontuacao}, arquivo)

    def carregar_recorde(self):
        try:
            with open(ARQUIVO_RECORDE, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                return(dados.get("recorde", 0))
        except FileNotFoundError:
            return 0

    def existe_fase(self, numero):
        with open(PASTA_MAP / "fases.json", "r", encoding="utf-8") as arquivo:
            fases = json.load(arquivo)
        return str(numero) in fases

    def carregar_fase(self, numero):
        with open(PASTA_MAP / "fases.json", "r", encoding="utf-8") as arquivo:
            fases = json.load(arquivo)
        return fases[str(numero)]

    def venceu(self):
        return len(self.pellets) == 0