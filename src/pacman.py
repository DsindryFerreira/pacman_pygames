import pygame
import math
from constantes import TAMANHO_CELULA, COR_AMARELO
from utilitario import eh_parede

ANGULOS = {"direita": 0, "baixo": 90, "esquerda": 180, "cima": 270}

class Pacman:
    """Representa o jogador. Guarda a posição e sabe se mover no labirinto"""
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.direcao = "direita"

    def posicao(self):
        return (self.linha, self.coluna)

    def desenhar(self, tela):
        centro_x = self.coluna * TAMANHO_CELULA + TAMANHO_CELULA // 2
        centro_y = self.linha * TAMANHO_CELULA + TAMANHO_CELULA // 2
        raio = TAMANHO_CELULA // 4

        base = ANGULOS[self.direcao]
        ciclo = pygame.time.get_ticks() % 300
        abertura = 40 if ciclo < 250 else 5

        pontos = [(centro_x, centro_y)]
        for graus in range(base + abertura, base + 360 - abertura + 1, 10):
            a = math.radians(graus)
            pontos.append((centro_x + raio * math.cos(a), centro_y + raio * math.sin(a)))

        pygame.draw.polygon(tela, COR_AMARELO, pontos)


    def mover(self, direcao, labirinto):
        self.direcao = direcao
        delta = {
            "cima": (0, -1),
            "baixo": (0, 1),
            "esquerda": (-1, 0),
            "direita": (1, 0)
        }

        d_coluna, d_linha = delta[direcao]
        nova_linha = self.linha + d_linha
        nova_coluna = self.coluna + d_coluna

        if not eh_parede(labirinto, nova_linha, nova_coluna):
            self.linha = nova_linha
            self.coluna = nova_coluna 

    