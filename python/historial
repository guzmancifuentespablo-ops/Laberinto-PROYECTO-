# PROYECTO INTEGRADOR JUEGO LABERINTO  equipo 4  (Pablo Guzman   Andres Simba  Kenneth  Viteri)
# Responsable: Equipo 4
# Archivo: historial.py
# Descripcion: valida el apodo y guarda cada partida en historial.csv.
#
# Formato del archivo (una linea por partida, SIN encabezado y SIN espacios):
#     apodo,nivel,resultado,tiempo
#     Andres,1,VICTORIA,48
# El modulo de C/C++ lee este mismo archivo para armar el ranking.

import os

# El historial esta en la misma carpeta que este archivo (python/historial.csv).
# Asi se guarda en el lugar correcto aunque el juego se ejecute desde otra carpeta.
RUTA_HISTORIAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial.csv")


def validar_apodo(apodo):
    """
    Revisa las reglas del apodo: no vacio, maximo 20 caracteres y sin comas.
    Devuelve "" si es valido, o el mensaje de error si no lo es.
    """

    apodo = apodo.strip()

    if apodo == "":
        return "El apodo no puede estar vacio"

    if "," in apodo:
        return "El apodo no puede tener comas"

    # El programa de C++ guarda el apodo en 20 bytes; una letra con tilde ocupa 2.
    if len(apodo.encode("utf-8")) > 20:
        return "Maximo 20 caracteres"

    return ""


def guardar_partida(apodo, nivel, resultado, tiempo):
    """
    Agrega una linea al historial.csv: apodo,nivel,resultado,tiempo
    Si el archivo no existe, se crea con la primera partida.
    El tiempo minimo que se guarda es 1 segundo (el historial pide un entero positivo).
    """

    if tiempo < 1:
        tiempo = 1

    linea = apodo + "," + str(nivel) + "," + resultado + "," + str(tiempo) + "\n"

    # Revisar si la ultima linea ya termina en salto de linea
    necesita_salto = False

    if os.path.exists(RUTA_HISTORIAL):
        archivo = open(RUTA_HISTORIAL, "r", encoding="utf-8")
        texto = archivo.read()
        archivo.close()

        if texto != "" and texto[-1] != "\n":
            necesita_salto = True

    archivo = open(RUTA_HISTORIAL, "a", encoding="utf-8")

    if necesita_salto:
        archivo.write("\n")

    archivo.write(linea)
    archivo.close()


def leer_partidas():
    """
    Lee historial.csv y devuelve una lista de partidas [apodo, nivel, resultado, tiempo].
    Igual que el programa de C++: se quitan los espacios de cada campo, el resultado
    se pasa a mayusculas y las lineas mal formadas se ignoran.
    """

    partidas = []

    if not os.path.exists(RUTA_HISTORIAL):
        return partidas

    archivo = open(RUTA_HISTORIAL, "r", encoding="utf-8")
    lineas = archivo.readlines()
    archivo.close()

    for linea in lineas:
        datos = linea.strip().split(",")

        if len(datos) != 4:
            continue

        apodo = datos[0].strip()
        nivel = datos[1].strip()
        resultado = datos[2].strip().upper()
        tiempo = datos[3].strip()

        if apodo == "" or not nivel.isdigit() or not tiempo.isdigit():
            continue

        if int(nivel) < 1 or int(nivel) > 3 or int(tiempo) < 1:
            continue

        if resultado != "VICTORIA" and resultado != "DERROTA":
            continue

        partidas.append([apodo, int(nivel), resultado, int(tiempo)])

    return partidas


def obtener_ranking(nivel):
    """
    Ranking de un nivel para el menu: devuelve una lista [[apodo, tiempo], ...]
    ordenada del MENOR al MAYOR tiempo.
    Solo cuentan las victorias y de cada jugador se queda su mejor tiempo.
    """

    # 1) Mejor tiempo de cada apodo en ese nivel (solo victorias)
    mejores = []

    for partida in leer_partidas():

        if partida[1] == nivel and partida[2] == "VICTORIA":

            encontrado = False

            for mejor in mejores:
                if mejor[0] == partida[0]:
                    encontrado = True

                    if partida[3] < mejor[1]:
                        mejor[1] = partida[3]

            if not encontrado:
                mejores.append([partida[0], partida[3]])

    # 2) Ordenamiento por insercion: cada jugador se coloca en su lugar de la lista ordenada
    ordenado = []

    for jugador in mejores:
        posicion = 0

        while posicion < len(ordenado) and ordenado[posicion][1] <= jugador[1]:
            posicion = posicion + 1

        ordenado.insert(posicion, jugador)

    return ordenado


def mejor_tiempo(nivel):
    """
    Devuelve el record del nivel: el menor tiempo entre las partidas ganadas.
    Si todavia no hay ninguna, devuelve None.
    """

    ranking = obtener_ranking(nivel)

    if len(ranking) == 0:
        return None

    return ranking[0][1]
