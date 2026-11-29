# PROYECTO INTEGRADOR JUEGO LABERINTO  equipo 4  (Pablo Guzman   Andres Simba  Kenneth  Viteri)
# Responsable: Equipo 4
# Archivo: logica.py
# Descripción: Controla los movimientos del jugador.

import csv
from datetime import datetime


def mover_jugador(mapa, jugador, direccion, llaves, puerta_abierta):
    nueva_fila = jugador[0] + direccion[0]
    nueva_col = jugador[1] + direccion[1]

    # Revisar limites del mapa
    if nueva_fila < 0 or nueva_fila >= len(mapa):
        return jugador, llaves, puerta_abierta, False, False
    if nueva_col < 0 or nueva_col >= len(mapa[0]):
        return jugador, llaves, puerta_abierta, False, False

    casilla = mapa[nueva_fila][nueva_col]

    # Pared (1) bloquea
    if casilla == 1:
        return jugador, llaves, puerta_abierta, False, False

    # Puerta (3): si no esta abierta y tienes al menos 1 llave, la abre
    if casilla == 3 and not puerta_abierta:
        if llaves > 0:
            llaves -= 1
            puerta_abierta = True
        else:
            return jugador, llaves, puerta_abierta, False, False

    # Recoger llave (2)
    if casilla == 2:
        llaves += 1
        mapa[nueva_fila][nueva_col] = 0

    # Si pisa la puerta (3) estando abierta, gana
    gano = False
    if casilla == 3 and puerta_abierta:
        gano = True

    return [nueva_fila, nueva_col], llaves, puerta_abierta, True, gano


def interactuar_puerta(mapa, jugador, llaves, puerta_abierta):
    # Revisa si esta sobre la puerta o en una casilla vecina a la puerta (3)
    vecinos = [
        [jugador[0], jugador[1]],
        [jugador[0] - 1, jugador[1]],
        [jugador[0] + 1, jugador[1]],
        [jugador[0], jugador[1] - 1],
        [jugador[0], jugador[1] + 1]
    ]

    for f, c in vecinos:
        if 0 <= f < len(mapa) and 0 <= c < len(mapa[0]):
            if mapa[f][c] == 3:
                if puerta_abierta:
                    return llaves, True, "PUERTA ABIERTA! ENTRA PARA GANAR"
                if llaves > 0:
                    llaves -= 1
                    puerta_abierta = True
                    return llaves, True, "USASTE UNA LLAVE: PUERTA ABIERTA!"
                return llaves, False, "NECESITAS UNA LLAVE PARA ABRIR LA PUERTA"

    return llaves, puerta_abierta, "ACERCATE A LA PUERTA VERDE"


def crear_disparo(jugador, ultima_direccion):
    # Crea una bala en la casilla siguiente hacia donde mira/se movio el jugador
    fila = jugador[0] + ultima_direccion[0]
    col = jugador[1] + ultima_direccion[1]
    return {
        "pos": [fila, col],
        "dir": [ultima_direccion[0], ultima_direccion[1]]
    }


def actualizar_disparos(mapa, balas, monstruos):
    balas_activas = []

    for bala in balas:
        nf = bala["pos"][0] + bala["dir"][0]
        nc = bala["pos"][1] + bala["dir"][1]

        # Si sale del mapa o choca con pared (1), la bala desaparece
        if nf < 0 or nf >= len(mapa) or nc < 0 or nc >= len(mapa[0]):
            continue
        if mapa[nf][nc] == 1:
            continue

        bala["pos"] = [nf, nc]

        # Revisar si impacta a algun monstruo
        golpeo_monstruo = False
        for i in range(len(monstruos)):
            if monstruos[i] == bala["pos"]:
                monstruos.pop(i)
                golpeo_monstruo = True
                break

        if not golpeo_monstruo:
            balas_activas.append(bala)

    return balas_activas, monstruos


def mover_monstruos(mapa, monstruos, jugador):
    nuevos_monstruos = []
    movimientos = [[-1, 0], [1, 0], [0, -1], [0, 1]]

    for m in monstruos:
        fila = m[0]
        col = m[1]
        mejor_pos = [fila, col]
        mejor_distancia = abs(fila - jugador[0]) + abs(col - jugador[1])

        for mov in movimientos:
            nf = fila + mov[0]
            nc = col + mov[1]

            if 0 <= nf < len(mapa) and 0 <= nc < len(mapa[0]):
                if mapa[nf][nc] != 1:
                    distancia = abs(nf - jugador[0]) + abs(nc - jugador[1])
                    if distancia < mejor_distancia:
                        mejor_distancia = distancia
                        mejor_pos = [nf, nc]

        nuevos_monstruos.append(mejor_pos)

    return nuevos_monstruos


def guardar_resultado(apodo, resultado, segundos, archivo="historial.csv"):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"{apodo},{resultado},{round(segundos, 2)},{fecha}\n"

    f = open(archivo, "a", encoding="utf-8")
    f.write(linea)
    f.close()


def obtener_ranking(archivo="historial.csv", top=3):
    partidas_ganadas = []

    try:
        f = open(archivo, "r", encoding="utf-8")
        lector = csv.DictReader(f)
        for fila in lector:
            if fila.get("resultado") == "ganado":
                partidas_ganadas.append({
                    "apodo": fila.get("apodo", "Jugador"),
                    "tiempo": float(fila.get("tiempo", 9999))
                })
        f.close()
    except FileNotFoundError:
        return []

    # Ordenamiento burbuja por menor tiempo
    n = len(partidas_ganadas)
    for i in range(n):
        for j in range(0, n - i - 1):
            if partidas_ganadas[j]["tiempo"] > partidas_ganadas[j + 1]["tiempo"]:
                partidas_ganadas[j], partidas_ganadas[j + 1] = partidas_ganadas[j + 1], partidas_ganadas[j]

    return partidas_ganadas[:top]
