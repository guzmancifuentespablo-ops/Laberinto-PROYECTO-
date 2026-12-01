import pygame

from interfaz import (MAPA, jugador, monstruo, VIDAS_INICIALES, NIVEL,
                      SEGUNDOS_APARICION, TAMANO_CELDA, dibujar)
from logica import (mover, recoger_llave, llego_a_la_puerta, hacer_aparecer,
                    mover_monstruo, crear_bala, mover_bala, revisar_choques,
                    pedir_apodo, guardar_partida, mejor_tiempo)


apodo = pedir_apodo()


pygame.init()


N = len(MAPA)
pantalla = pygame.display.set_mode(
    (N * TAMANO_CELDA, N * TAMANO_CELDA)
)

pygame.display.set_caption("Laberinto de la Llave")


reloj = pygame.time.Clock()


TECLAS = {
    pygame.K_UP: (-1, 0),
    pygame.K_DOWN: (1, 0),
    pygame.K_LEFT: (0, -1),
    pygame.K_RIGHT: (0, 1),
    pygame.K_w: (-1, 0),
    pygame.K_s: (1, 0),
    pygame.K_a: (0, -1),
    pygame.K_d: (0, 1)
}


bala = None


tiene_llave = False
vidas = VIDAS_INICIALES


resultado = ""


inicio = pygame.time.get_ticks()   # momento en que empieza la partida (milisegundos)
segundos = 0                       # segundos que lleva la partida
guardado = False                   # para guardar la partida una sola vez
record = None                      # mejor tiempo de las partidas ganadas


ejecutando = True

while ejecutando:

   
    if resultado == "":
        segundos = (pygame.time.get_ticks() - inicio) // 1000

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

       
        elif evento.type == pygame.KEYDOWN and resultado == "":

            if evento.key in TECLAS:
                direccion = TECLAS[evento.key]
                posicion_anterior = jugador
                jugador = mover(MAPA, jugador, direccion, tiene_llave)

                
                tiene_llave = recoger_llave(MAPA, jugador, tiene_llave)

                
                if llego_a_la_puerta(MAPA, jugador):
                    resultado = "VICTORIA"
                    print("Ganaste!")

                
                
                elif jugador != posicion_anterior:
                    monstruo = mover_monstruo(MAPA, monstruo, jugador)
                    jugador, bala, monstruo, vidas = revisar_choques(jugador, bala, monstruo, vidas)

        
        elif evento.type == pygame.MOUSEBUTTONDOWN and resultado == "":
            if evento.button == 1 and bala is None:
                bala = crear_bala(jugador, evento.pos[0], evento.pos[1], TAMANO_CELDA)

    
    if resultado == "":

        
        monstruo = hacer_aparecer(monstruo, segundos, SEGUNDOS_APARICION)

        
        jugador, bala, monstruo, vidas = revisar_choques(jugador, bala, monstruo, vidas)

        
        if bala is not None:
            bala = mover_bala(MAPA, bala, TAMANO_CELDA)
            jugador, bala, monstruo, vidas = revisar_choques(jugador, bala, monstruo, vidas)

       
        if vidas <= 0:
            resultado = "DERROTA"
            print("Perdiste, te quedaste sin vidas")

    
    if resultado != "" and guardado == False:
        guardar_partida(apodo, NIVEL, resultado, segundos)
        record = mejor_tiempo(NIVEL)
        guardado = True
        print("Partida guardada en el historial:", apodo, resultado, segundos, "segundos")

    
    dibujar(pantalla, MAPA, jugador, monstruo, bala, tiene_llave, vidas, segundos, resultado, record)

    pygame.display.flip()
    reloj.tick(30)


pygame.quit()
