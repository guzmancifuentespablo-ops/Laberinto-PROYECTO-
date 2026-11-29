import pygame

# 0 = camino, 1 = pared, 2 = llave, 3 = puerta
MAPA = [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 2, 1],
    [1, 0, 1, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 3],
    [1, 1, 1, 1, 1, 1, 1]
]

jugador = [1, 1]            # [fila, columna]
monstruos = [[3, 5]]        # Lista de monstruos [fila, columna]

TAMANO_CELDA = 80
N = len(MAPA)

#Diccionario de colores para cada tipo de casilla
COLORES = {
    0: (200, 245, 200),  # camino
    1: (0, 0, 0),        # pared
    2: (255, 220, 0),    # llave
    3: (0, 180, 0)       # puerta
}

COLOR_JUGADOR = (15, 80, 100) #Color del circulo del jugador
COLOR_MONSTRUO = (220, 30, 30) #Color del circulo del monstruo
COLOR_BALA = (255, 120, 0) #Los disparos


def dibujar(pantalla, mapa, jugador, monstruos, balas, llaves, puerta_abierta, mensaje, ranking):
    pantalla.fill((255, 255, 255))

    # 1. Dibujar los cuadritos del laberinto
    for fila in range(len(mapa)):
        for col in range(len(mapa[fila])):
            valor = mapa[fila][col]
        
            rect = pygame.Rect(col * TAMANO_CELDA, fila * TAMANO_CELDA, TAMANO_CELDA, TAMANO_CELDA)
            pygame.draw.rect(pantalla, COLORES[valor], rect)
            pygame.draw.rect(pantalla, (100, 100, 100), rect, 1)

            # Si es puerta (3), pintar un borde o marca si ya se abrio
            if valor == 3 and puerta_abierta:
                pygame.draw.rect(pantalla, (120, 255, 120), rect, 5)

    # 2. Dibujar los monstruos
    for m in monstruos:
        m_x = m[1] * TAMANO_CELDA + TAMANO_CELDA // 2 #Centro horizontal en pixeles
        m_y = m[0] * TAMANO_CELDA + TAMANO_CELDA // 2 #Centro vertical en pixeles
        pygame.draw.circle(pantalla, COLOR_MONSTRUO, (m_x, m_y), TAMANO_CELDA // 3)

    # 3. Dibujar lod disparos 
    for bala in balas:
        b_x = bala["pos"][1] * TAMANO_CELDA + TAMANO_CELDA // 2 
        b_y = bala["pos"][0] * TAMANO_CELDA + TAMANO_CELDA // 2 
        pygame.draw.circle(pantalla, COLOR_BALA, (b_x, b_y), TAMANO_CELDA // 6)

    # 4. Dibujar el jugador
    j_x = jugador[1] * TAMANO_CELDA + TAMANO_CELDA // 2
    j_y = jugador[0] * TAMANO_CELDA + TAMANO_CELDA // 2
    pygame.draw.circle(pantalla, COLOR_JUGADOR, (j_x, j_y), TAMANO_CELDA // 3)

    fuente = pygame.font.SysFont(None, 28)
    alto_pantalla = len(mapa) * TAMANO_CELDA

    # 5. Contador de llaves 
    texto_llaves = f"Llaves: {llaves}"
    pygame.draw.rect(pantalla, (20, 20, 20), (8, alto_pantalla - 36, 140, 28))
    pantalla.blit(fuente.render(texto_llaves, True, (255, 220, 0)), (14, alto_pantalla - 31))

    # 6. Mensaje de estado arriba a la izquierda
    if mensaje != "":
        pygame.draw.rect(pantalla, (20, 20, 20), (8, 8, 360, 30))
        pantalla.blit(fuente.render(mensaje, True, (255, 255, 255)), (14, 13))

    # 7. Mostrar top 3 del ranking en la esquina superior derecha al terminar
    if ranking and mensaje != "":
        x_rank = len(mapa[0]) * TAMANO_CELDA - 230
        y_rank = 10
        pygame.draw.rect(pantalla, (20, 20, 20), (x_rank - 6, y_rank - 4, 224, 26 * (len(ranking) + 1)))
        pantalla.blit(fuente.render("RANKING (MEJOR TIEMPO)", True, (255, 220, 0)), (x_rank, y_rank))
        for i, item in enumerate(ranking):
            linea_r = f"{i + 1}. {item['apodo']} - {item['tiempo']}s"
            pantalla.blit(fuente.render(linea_r, True, (255, 255, 255)), (x_rank, y_rank + 24 * (i + 1)))
