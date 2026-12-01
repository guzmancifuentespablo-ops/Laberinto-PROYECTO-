import pygame


MAPA = [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 2, 1],
    [1, 0, 1, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 3],
    [1, 1, 1, 1, 1, 1, 1]
]


jugador = [1, 1]

monstruo = {"fila": 5, "columna": 5, "sentido": -1, "estado": "esperando"}


SEGUNDOS_APARICION = 1


NIVEL = 1


VIDAS_INICIALES = 3


TAMANO_CELDA = 80
N = len(MAPA)


COLORES = {
    0: (200, 245, 200),  
    1: (0, 0, 0),        
    2: (255, 220, 0),    
    3: (0, 180, 0)      
}

NEGRO = (15, 80, 100)
BLANCO = (255, 255, 255)
ROJO = (200, 30, 30)      
NARANJA = (255, 140, 0)   


pygame.font.init()
FUENTE = pygame.font.SysFont(None, 32)
FUENTE_GRANDE = pygame.font.SysFont(None, 80)


def dibujar(pantalla, mapa, jugador, monstruo, bala, tiene_llave, vidas, segundos, resultado, record):
    """Dibuja el laberinto, el jugador, el monstruo, la bala y los textos."""

    pantalla.fill((255, 255, 255))

    
    for fila in range(N):
        for columna in range(N):

            valor = mapa[fila][columna]

            rectangulo = pygame.Rect(
                columna * TAMANO_CELDA,
                fila * TAMANO_CELDA,
                TAMANO_CELDA,
                TAMANO_CELDA
            )

            pygame.draw.rect(
                pantalla,
                COLORES[valor],
                rectangulo
            )

            pygame.draw.rect(
                pantalla,
                (100, 100, 100),
                rectangulo,
                1
            )

    
    centro_x = jugador[1] * TAMANO_CELDA + TAMANO_CELDA // 2
    centro_y = jugador[0] * TAMANO_CELDA + TAMANO_CELDA // 2

    pygame.draw.circle(
        pantalla,
        NEGRO,
        (centro_x, centro_y),
        TAMANO_CELDA // 3
    )

    
    if monstruo["estado"] == "vivo":
        x = monstruo["columna"] * TAMANO_CELDA
        y = monstruo["fila"] * TAMANO_CELDA

        triangulo = [
            (x + TAMANO_CELDA // 2, y + 15),                 
            (x + 15, y + TAMANO_CELDA - 15),                
            (x + TAMANO_CELDA - 15, y + TAMANO_CELDA - 15)   
        ]

        pygame.draw.polygon(pantalla, ROJO, triangulo)

    
    if bala is not None:
        pygame.draw.circle(
            pantalla,
            NARANJA,
            (bala["x"], bala["y"]),
            TAMANO_CELDA // 12
        )

   
    if tiene_llave:
        texto = FUENTE.render("Llave: SI", True, COLORES[2])
    else:
        texto = FUENTE.render("Llave: NO", True, BLANCO)

    pantalla.blit(texto, (10, 28))

    
    texto_tiempo = FUENTE.render("Tiempo: " + str(segundos), True, BLANCO)
    pantalla.blit(texto_tiempo, (210, 28))

    
    texto_vidas = FUENTE.render("Vidas: " + str(vidas), True, BLANCO)
    pantalla.blit(texto_vidas, (N * TAMANO_CELDA - 130, 28))

   
    if resultado != "":
        ancho = N * TAMANO_CELDA

        if resultado == "VICTORIA":
            color = COLORES[2]
            frase = "GANASTE!"
        else:
            color = ROJO
            frase = "PERDISTE"

        fondo = pygame.Rect(60, 190, ancho - 120, 200)
        pygame.draw.rect(pantalla, (0, 0, 0), fondo)
        pygame.draw.rect(pantalla, color, fondo, 4)

        mensaje = FUENTE_GRANDE.render(frase, True, color)
        x = (ancho - mensaje.get_width()) // 2
        pantalla.blit(mensaje, (x, 210))

        
        linea_tiempo = FUENTE.render("Tiempo: " + str(segundos) + " s", True, BLANCO)
        x = (ancho - linea_tiempo.get_width()) // 2
        pantalla.blit(linea_tiempo, (x, 295))

       
        if record is not None:
            if resultado == "VICTORIA" and record == segundos:
                linea_record = FUENTE.render("NUEVO RECORD!", True, color)
            else:
                linea_record = FUENTE.render("Record: " + str(record) + " s", True, BLANCO)

            x = (ancho - linea_record.get_width()) // 2
            pantalla.blit(linea_record, (x, 335))
