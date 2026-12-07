import os

import pygame

from interfaz import (VENTANA, COLORES, ROJO, TABS, BOTON_CENTRO, BOTON_IZQUIERDA,
                      BOTON_DERECHA, BOTON_JUGAR, BOTON_SALIR, BOTON_EMPEZAR,
                      dibujar, dibujar_menu, dibujar_pantalla_apodo, dibujar_panel)
from logica import (VIDAS_POR_NIVEL, cargar_nivel, intentar_mover, recoger_llave,
                    quitar_llave_del_mapa, llego_a_la_puerta, crear_estado, mover_monstruos,
                    hay_colision)
from historial import validar_apodo, guardar_partida, mejor_tiempo, obtener_ranking

# Inicializar Pygame
pygame.init()

# Musica de fondo: suena de principio a fin, en bucle, en todas las pantallas.
# Si el computador no tiene audio, el juego sigue funcionando sin musica.
try:
    pygame.mixer.init()
    ruta_musica = os.path.join(os.path.dirname(os.path.abspath(__file__)), "musica.wav")
    pygame.mixer.music.load(ruta_musica)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)      # -1 = se repite sin parar
except (pygame.error, FileNotFoundError):
    pass

# Configurar ventana
pantalla = pygame.display.set_mode((VENTANA, VENTANA))

pygame.display.set_caption("Laberinto de la Llave")

# Configurar reloj
reloj = pygame.time.Clock()

# Direcciones del movimiento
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

NIVEL_FINAL = 3
TECLAS_NIVEL = [pygame.K_1, pygame.K_2, pygame.K_3]       # cambian el ranking del menu
TECLAS_CONFIRMAR = [pygame.K_RETURN, pygame.K_SPACE]


def tecla_pulsada(evento, teclas):
    """True si el evento es que se apreto alguna de las teclas de la lista."""

    return evento.type == pygame.KEYDOWN and evento.key in teclas


def clic_en(evento, boton):
    """True si el evento es un clic izquierdo del mouse dentro del boton."""

    return evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and boton.collidepoint(evento.pos)


def preparar_nivel(numero):
    """
    Carga el nivel y deja todo en su estado inicial:
    tiene_llave = False, pila vacia y cronometro en 0.
    """

    mapa, jugador, monstruos = cargar_nivel(numero)
    tiene_llave = False
    pila = []
    inicio = pygame.time.get_ticks()   # momento en que empieza el nivel (milisegundos)

    return mapa, jugador, monstruos, tiene_llave, pila, inicio


# ---------------------------------------------------------------------------
# Variables del juego
# ---------------------------------------------------------------------------

# estado = la pantalla en la que esta el programa:
#   "menu"            menu principal con el ranking
#   "apodo"           pide el apodo y muestra los controles
#   "jugando"         se esta jugando un nivel
#   "atrapado"        un monstruo lo atrapo: perdio una vida (todavia le quedan)
#   "nivel_completo"  gano el nivel y pasa al siguiente
#   "game_over"       se quedo sin vidas
#   "final"           gano el ultimo nivel
estado = "menu"

apodo = ""
error_apodo = ""

# Ranking del menu
nivel_ranking = 1
ranking = obtener_ranking(nivel_ranking)

# Partida
nivel = 1
vidas = VIDAS_POR_NIVEL
mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)

segundos = 0          # segundos que lleva el nivel
mensaje = ""          # aviso que se ve en la fila de abajo del tablero
record = None         # mejor tiempo de las partidas ganadas del nivel

# Ciclo principal del juego
ejecutando = True

while ejecutando:

    # El tiempo solo corre mientras se esta jugando
    if estado == "jugando":
        segundos = (pygame.time.get_ticks() - inicio) // 1000

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

        # ------------------------- MENU PRINCIPAL -------------------------
        elif estado == "menu":

            # Cambiar el nivel del ranking
            for i in range(3):
                if tecla_pulsada(evento, [TECLAS_NIVEL[i]]) or clic_en(evento, TABS[i]):
                    nivel_ranking = i + 1
                    ranking = obtener_ranking(nivel_ranking)

            if tecla_pulsada(evento, [pygame.K_RETURN]) or clic_en(evento, BOTON_JUGAR):
                error_apodo = ""
                estado = "apodo"

            elif tecla_pulsada(evento, [pygame.K_ESCAPE]) or clic_en(evento, BOTON_SALIR):
                ejecutando = False

        # ------------------------- PANTALLA DEL APODO -------------------------
        elif estado == "apodo":

            if tecla_pulsada(evento, [pygame.K_ESCAPE]):
                ranking = obtener_ranking(nivel_ranking)
                estado = "menu"

            elif tecla_pulsada(evento, [pygame.K_RETURN]) or clic_en(evento, BOTON_EMPEZAR):

                # Si el apodo no es valido se muestra el error y se vuelve a pedir
                error_apodo = validar_apodo(apodo)

                if error_apodo == "":
                    apodo = apodo.strip()
                    nivel = 1
                    vidas = VIDAS_POR_NIVEL
                    mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                    segundos = 0
                    mensaje = ""
                    estado = "jugando"

            elif evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_BACKSPACE:
                    apodo = apodo[:-1]
                    error_apodo = ""

                elif len(apodo) < 20 and evento.unicode != "":
                    if evento.unicode.isprintable():
                        apodo = apodo + evento.unicode
                        error_apodo = ""

        # ------------------------- JUGANDO -------------------------
        elif estado == "jugando":

            if evento.type == pygame.KEYDOWN:

                # Esc: volver al menu (la partida no se guarda)
                if evento.key == pygame.K_ESCAPE:
                    ranking = obtener_ranking(nivel_ranking)
                    estado = "menu"

                # R: reiniciar el nivel actual
                elif evento.key == pygame.K_r:
                    mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                    vidas = VIDAS_POR_NIVEL
                    segundos = 0
                    mensaje = "Nivel reiniciado"

                # Z: deshacer la ultima jugada (pop de la pila)
                elif evento.key == pygame.K_z:

                    if len(pila) == 0:
                        mensaje = "No hay jugadas para deshacer"
                    else:
                        estado_guardado = pila.pop()
                        mapa = estado_guardado["mapa"]
                        jugador = estado_guardado["jugador"]
                        tiene_llave = estado_guardado["tiene_llave"]
                        monstruos = estado_guardado["monstruos"]
                        mensaje = "Jugada deshecha"

                # Teclas de movimiento: se ejecuta el turno
                elif evento.key in TECLAS:

                    # (2) Validar la jugada. Un rechazo no consume turno.
                    nueva_posicion, mensaje = intentar_mover(mapa, jugador, TECLAS[evento.key], tiene_llave)

                    if nueva_posicion is not None:

                        # (3) push(S): guardar el estado ANTES de mover
                        pila.append(crear_estado(mapa, jugador, tiene_llave, monstruos))

                        jugador_antes = jugador
                        monstruos_antes = []
                        for m in monstruos:
                            monstruos_antes.append(m[:])

                        # (4) Mover al jugador; si pisa la llave, la recoge
                        jugador = nueva_posicion
                        tiene_llave = recoger_llave(mapa, jugador, tiene_llave)

                        if llego_a_la_puerta(mapa, jugador, tiene_llave):

                            # Gano el nivel: se guarda en el historial
                            guardar_partida(apodo, nivel, "VICTORIA", segundos)
                            record = mejor_tiempo(nivel)

                            if nivel < NIVEL_FINAL:
                                estado = "nivel_completo"
                            else:
                                estado = "final"

                        else:
                            # (5) BFS: cada monstruo avanza una casilla hacia el jugador
                            monstruos = mover_monstruos(mapa, monstruos, jugador)

                            # (6) Colision: si un monstruo lo alcanza, pierde una vida
                            if hay_colision(jugador_antes, jugador, monstruos_antes, monstruos):
                                vidas = vidas - 1

                                if vidas > 0:
                                    estado = "atrapado"
                                else:
                                    # Sin vidas: derrota. Se guarda en el historial
                                    guardar_partida(apodo, nivel, "DERROTA", segundos)
                                    record = mejor_tiempo(nivel)
                                    estado = "game_over"

        # ------------------------- PERDIO UNA VIDA -------------------------
        elif estado == "atrapado":

            if tecla_pulsada(evento, TECLAS_CONFIRMAR) or clic_en(evento, BOTON_CENTRO):
                # El jugador y los monstruos vuelven al inicio del nivel,
                # pero la LLAVE se mantiene si ya la habia recogido y el tiempo sigue contando
                tenia_llave = tiene_llave

                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)

                if tenia_llave:
                    tiene_llave = True
                    quitar_llave_del_mapa(mapa)

                inicio = pygame.time.get_ticks() - segundos * 1000
                mensaje = ""
                estado = "jugando"

        # ------------------------- GANO EL NIVEL -------------------------
        elif estado == "nivel_completo":

            if tecla_pulsada(evento, TECLAS_CONFIRMAR) or clic_en(evento, BOTON_CENTRO):
                nivel = nivel + 1
                vidas = VIDAS_POR_NIVEL
                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                segundos = 0
                mensaje = ""
                estado = "jugando"

        # ------------------------- SE QUEDO SIN VIDAS / GANO TODO -------------------------
        elif estado == "game_over" or estado == "final":

            # Boton de la izquierda: reiniciar TODO el juego desde el nivel 1
            if tecla_pulsada(evento, [pygame.K_RETURN, pygame.K_r]) or clic_en(evento, BOTON_IZQUIERDA):
                nivel = 1
                vidas = VIDAS_POR_NIVEL
                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                segundos = 0
                mensaje = ""
                estado = "jugando"

            # Boton de la derecha: volver al menu principal
            elif tecla_pulsada(evento, [pygame.K_ESCAPE]) or clic_en(evento, BOTON_DERECHA):
                ranking = obtener_ranking(nivel_ranking)
                estado = "menu"

    # ---------------------------------------------------------------------
    # Dibujar la pantalla que corresponda
    # ---------------------------------------------------------------------
    if estado == "menu":
        dibujar_menu(pantalla, nivel_ranking, ranking)

    elif estado == "apodo":
        dibujar_pantalla_apodo(pantalla, apodo, error_apodo, pygame.time.get_ticks())

    else:
        # Primero el tablero y encima el panel de cada estado
        dibujar(pantalla, mapa, jugador, monstruos, tiene_llave, nivel, segundos, vidas, mensaje)

        # Texto del record para los paneles de victoria
        linea_record = ""
        if record is not None:
            if record == segundos:
                linea_record = "NUEVO RECORD!"
            else:
                linea_record = "Record del nivel: " + str(record) + " s"

        if estado == "atrapado":
            if vidas == 1:
                linea_vidas = "Te queda 1 vida"
            else:
                linea_vidas = "Te quedan " + str(vidas) + " vidas"

            if tiene_llave:
                linea_nivel = "Vuelves al inicio y conservas la llave"
            else:
                linea_nivel = "Vuelves al inicio del nivel " + str(nivel)

            lineas = [linea_vidas, linea_nivel, "Tiempo: " + str(segundos) + " s"]
            dibujar_panel(pantalla, "EL MONSTRUO TE ATRAPO", ROJO, lineas, [[BOTON_CENTRO, "CONTINUAR"]])

        elif estado == "nivel_completo":
            lineas = ["Pasas al nivel " + str(nivel + 1), "Tiempo: " + str(segundos) + " s"]
            if linea_record != "":
                lineas.append(linea_record)

            dibujar_panel(pantalla, "GANASTE!", COLORES[2], lineas, [[BOTON_CENTRO, "SIGUIENTE NIVEL"]])

        elif estado == "game_over":
            lineas = ["El monstruo te atrapo", "Te quedaste sin vidas en el nivel " + str(nivel), "Reiniciar empieza desde el nivel 1"]
            dibujar_panel(pantalla, "PERDISTE", ROJO, lineas,
                          [[BOTON_IZQUIERDA, "REINICIAR JUEGO"], [BOTON_DERECHA, "MENU PRINCIPAL"]])

        elif estado == "final":
            lineas = ["Superaste los " + str(NIVEL_FINAL) + " niveles", "Tiempo del nivel " + str(NIVEL_FINAL) + ": " + str(segundos) + " s"]
            if linea_record != "":
                lineas.append(linea_record)

            dibujar_panel(pantalla, "COMPLETASTE EL JUEGO!", COLORES[2], lineas,
                          [[BOTON_IZQUIERDA, "JUGAR DE NUEVO"], [BOTON_DERECHA, "MENU PRINCIPAL"]])

    pygame.display.flip()
    reloj.tick(30)

# Cerrar Pygame
pygame.quit()
