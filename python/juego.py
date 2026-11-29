import time
import pygame
from interfaz import (
    MAPA,
    jugador as jug_ini,
    monstruos as mon_ini,
    TAMANO_CELDA,
    N,
    dibujar
)
from logica import (
    mover_jugador,
    interactuar_puerta,
    crear_disparo,
    actualizar_disparos,
    mover_monstruos,
    guardar_resultado,
    obtener_ranking
)

pygame.init()
pantalla = pygame.display.set_mode((N * TAMANO_CELDA, N * TAMANO_CELDA))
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


def nueva_partida():
    mapa_copia = [fila[:] for fila in MAPA]
    return (
        mapa_copia,
        jug_ini[:],
        [m[:] for m in mon_ini],
        [],
        [0, 1],
        0,
        False,
        False,
        "",
        time.time(),
        []
    )


(
    mapa,
    jugador,
    monstruos,
    balas,
    ultima_dir,
    llaves,
    puerta_abierta,
    juego_terminado,
    mensaje,
    inicio,
    ranking
) = nueva_partida()

corriendo = True
while corriendo:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            corriendo = False

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_r:
                (
                    mapa,
                    jugador,
                    monstruos,
                    balas,
                    ultima_dir,
                    llaves,
                    puerta_abierta,
                    juego_terminado,
                    mensaje,
                    inicio,
                    ranking
                ) = nueva_partida()

            elif not juego_terminado:
                # Mover jugador
                if evento.key in TECLAS:
                    dir_elegida = TECLAS[evento.key]
                    ultima_dir = [dir_elegida[0], dir_elegida[1]]
                    jugador, llaves, puerta_abierta, movio, gano = mover_jugador(
                        mapa, jugador, dir_elegida, llaves, puerta_abierta
                    )

                    if movio:
                        mensaje = ""
                        if gano:
                            mensaje = "GANASTE!"
                            juego_terminado = True
                            guardar_resultado("Jugador1", "ganado", time.time() - inicio)
                            ranking = obtener_ranking()
                        else:
                            monstruos = mover_monstruos(mapa, monstruos, jugador)
                            if jugador in monstruos:
                                mensaje = "TE ATRAPO EL MONSTRUO!"
                                juego_terminado = True
                                guardar_resultado("Jugador1", "perdido", time.time() - inicio)
                                ranking = obtener_ranking()

                # Disparar con ESPACIO
                elif evento.key == pygame.K_SPACE:
                    balas.append(crear_disparo(jugador, ultima_dir))

                # Interactuar con la puerta con E
                elif evento.key == pygame.K_e:
                    llaves, puerta_abierta, mensaje = interactuar_puerta(
                        mapa, jugador, llaves, puerta_abierta
                    )

    # Actualizar balas en cada cuadro
    if not juego_terminado and len(balas) > 0:
        balas, monstruos = actualizar_disparos(mapa, balas, monstruos)

    dibujar(
        pantalla,
        mapa,
        jugador,
        monstruos,
        balas,
        llaves,
        puerta_abierta,
        mensaje,
        ranking
    )
    pygame.display.flip()
    reloj.tick(30)

pygame.quit()
