import pygame

from constantes import ARQUIVO_RECORDE, COR_PRETO, FRAMES_DO_JOGO, COR_BRANCO
from jogo import Jogo, SemVidasError

def desenhar(tela, jogo, fonte):
    tela.fill(COR_PRETO)
    jogo.desenhar_labirinto(tela)
    jogo.desenhar_pellets(tela)
    jogo.desenha_super_pellets(tela)
    jogo.desenha_pellets_vida(tela)
    jogo.pacman.desenhar(tela)
    for fantasma in jogo.fantasmas:
        fantasma.desenhar(tela)
    texto = fonte.render(f"Pontos: {jogo.pontuacao:04d} Vidas: {jogo.vidas} Recorde: {jogo.recorde}",True, COR_BRANCO)
    tela.blit(texto, (10, tela.get_height() - 32))
    pygame.display.flip()


def main():
    pygame.init()
    jogo = Jogo()
    tela = pygame.display.set_mode(jogo.tamanho_tela())
    pygame.display.set_caption("PACMAN")
    relogio = pygame.time.Clock()
    fonte = pygame.font.SysFont(None, 32)

    rodando = True

    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT:
                    jogo.pacman.mover("esquerda", jogo.labirinto)
                elif evento.key == pygame.K_RIGHT:
                    jogo.pacman.mover("direita", jogo.labirinto)
                elif evento.key == pygame.K_UP:
                    jogo.pacman.mover("cima", jogo.labirinto)
                elif evento.key == pygame.K_DOWN:
                    jogo.pacman.mover("baixo", jogo.labirinto)

        try:
            jogo.atualizar()
        except SemVidasError:
            print(f"Fim de jogo! Pontuação: {jogo.pontuacao}")
            if jogo.pontuacao > jogo.recorde:
                jogo.salvar_recorde()
                print(f"Novo recorde salvo em {ARQUIVO_RECORDE}")
            rodando = False
        desenhar(tela, jogo, fonte)

        if jogo.venceu():
            proxima = jogo.numero_fase + 1
            if jogo.existe_fase(proxima):
                jogo.iniciar_fase(proxima)
                tela = pygame.display.set_mode(jogo.tamanho_tela())
            else:
                print(f"Você venceu! Pontuação final {jogo.pontuacao}")
                if jogo.pontuacao > jogo.recorde:
                    jogo.salvar_recorde()
                    print(f"Novo recorde salvo em {ARQUIVO_RECORDE}")
                rodando = False

        relogio.tick(FRAMES_DO_JOGO)

    pygame.quit()

if __name__ == "__main__":
    main()