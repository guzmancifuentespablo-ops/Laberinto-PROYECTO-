# PROYECTO INTEGRADOR JUEGO LABERINTO  equipo 4  (Pablo Guzman   Andres Simba  Kenneth  Viteri)
# Responsable: Equipo 4
# Archivo: logica.py
# Descripción: Controla los movimientos, la llave, la puerta, el monstruo, las balas
#              y el historial de partidas.

import os

 
VELOCIDAD_BALA = 40

RUTA_HISTORIAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial.csv")


def es_camino(mapa, fila, columna):

    if fila < 0 or fila >= len(mapa):
        return False

    if columna < 0 or columna >= len(mapa[0]):
        return False

    return mapa[fila][columna] == 0


def mover(mapa, jugador, direccion, tiene_llave):

    nueva_fila = jugador[0] + direccion[0]
    nueva_columna = jugador[1] + direccion[1]

   
    if nueva_fila < 0 or nueva_fila >= len(mapa):
        return jugador

    if nueva_columna < 0 or nueva_columna >= len(mapa[0]):
        return jugador

    
    if mapa[nueva_fila][nueva_columna] == 1:
        return jugador

    
    if mapa[nueva_fila][nueva_columna] == 3 and tiene_llave == False:
        print("La puerta esta cerrada, primero busca la llave")
        return jugador

  
    return [nueva_fila, nueva_columna]


def recoger_llave(mapa, jugador, tiene_llave):
 

    if mapa[jugador[0]][jugador[1]] == 2:
        mapa[jugador[0]][jugador[1]] = 0
        tiene_llave = True
        print("Recogiste la llave")

    return tiene_llave


def llego_a_la_puerta(mapa, jugador):
   

    return mapa[jugador[0]][jugador[1]] == 3


def hacer_aparecer(monstruo, segundos, segundos_aparicion):
  

    if monstruo["estado"] == "esperando" and segundos >= segundos_aparicion:
        monstruo["estado"] = "vivo"
        print("Aparecio el monstruo")

    return monstruo


def mover_monstruo(mapa, monstruo, jugador):
  

   
    if monstruo["estado"] != "vivo":
        return monstruo

    movimientos = [[-1, 0], [1, 0], [0, -1], [0, 1]]

    fila = monstruo["fila"]
    columna = monstruo["columna"]

    mejor_fila = fila
    mejor_columna = columna
    mejor_distancia = abs(fila - jugador[0]) + abs(columna - jugador[1])

    for mov in movimientos:
        nueva_fila = fila + mov[0]
        nueva_columna = columna + mov[1]

        
        if 0 <= nueva_fila < len(mapa) and 0 <= nueva_columna < len(mapa[0]):
            if mapa[nueva_fila][nueva_columna] != 1:
                distancia = abs(nueva_fila - jugador[0]) + abs(nueva_columna - jugador[1])

                if distancia < mejor_distancia:
                    mejor_distancia = distancia
                    mejor_fila = nueva_fila
                    mejor_columna = nueva_columna

    monstruo["fila"] = mejor_fila
    monstruo["columna"] = mejor_columna

    return monstruo


def crear_bala(jugador, mouse_x, mouse_y, tamano_celda):
  

    centro_x = jugador[1] * tamano_celda + tamano_celda // 2
    centro_y = jugador[0] * tamano_celda + tamano_celda // 2

    diferencia_x = mouse_x - centro_x
    diferencia_y = mouse_y - centro_y

    velocidad_x = 0
    velocidad_y = 0

    if abs(diferencia_x) > abs(diferencia_y):
        
        if diferencia_x > 0:
            velocidad_x = VELOCIDAD_BALA
        else:
            velocidad_x = -VELOCIDAD_BALA
    else:
        
        if diferencia_y > 0:
            velocidad_y = VELOCIDAD_BALA
        else:
            velocidad_y = -VELOCIDAD_BALA

    bala = {
        "x": centro_x,          
        "y": centro_y,
        "vx": velocidad_x,      # cuantos pixeles avanza por cuadro
        "vy": velocidad_y,
        "fila": jugador[0],     # celda de la matriz donde esta la bala
        "columna": jugador[1]
    }

    return bala


def mover_bala(mapa, bala, tamano_celda):
   

    nueva_x = bala["x"] + bala["vx"]
    nueva_y = bala["y"] + bala["vy"]

    # Pasar de pixeles a celda de la matriz
    nueva_fila = nueva_y // tamano_celda
    nueva_columna = nueva_x // tamano_celda

    if es_camino(mapa, nueva_fila, nueva_columna):
        bala["x"] = nueva_x
        bala["y"] = nueva_y
        bala["fila"] = nueva_fila
        bala["columna"] = nueva_columna
        return bala

    return None


def revisar_choques(jugador, bala, monstruo, vidas):
  

    # 1) Bala contra monstruo
    if monstruo["estado"] == "vivo" and bala is not None:
        if bala["fila"] == monstruo["fila"] and bala["columna"] == monstruo["columna"]:
            monstruo["estado"] = "muerto"
            bala = None
            print("Monstruo eliminado")

    # 2) Monstruo contra jugador
    if monstruo["estado"] == "vivo":
        if jugador[0] == monstruo["fila"] and jugador[1] == monstruo["columna"]:
            jugador = [1, 1]   # posición inicial del jugador
            vidas = vidas - 1
            print("El monstruo te atrapo. Vidas que te quedan:", vidas)

    return jugador, bala, monstruo, vidas


def pedir_apodo():
    

    apodo = input("Escribe tu apodo: ")
    apodo = apodo.replace(",", "")   # las comas romperian el archivo CSV
    apodo = apodo.strip()            # quita espacios al inicio y al final
    apodo = apodo[:20]               # maximo 20 letras (lo exige el programa de C++)

    if apodo == "":
        apodo = "jugador"

    return apodo


def guardar_partida(apodo, nivel, resultado, tiempo):
  

    linea = apodo + "," + str(nivel) + "," + resultado + "," + str(tiempo) + "\n"

    # Si el archivo no existe, se crea con el encabezado
    if not os.path.exists(RUTA_HISTORIAL):
        archivo = open(RUTA_HISTORIAL, "w")
        archivo.write("apodo,nivel,resultado,tiempo\n")
        archivo.close()

    # Revisar si la ultima linea ya termina en salto de linea
    archivo = open(RUTA_HISTORIAL, "r")
    texto = archivo.read()
    archivo.close()

    archivo = open(RUTA_HISTORIAL, "a")

    if texto != "" and texto[-1] != "\n":
        archivo.write("\n")

    archivo.write(linea)
    archivo.close()


def mejor_tiempo(nivel):
   

    if not os.path.exists(RUTA_HISTORIAL):
        return None

    archivo = open(RUTA_HISTORIAL, "r")
    lineas = archivo.readlines()
    archivo.close()

    mejor = None

    # lineas[1:] salta la primera linea, que es el encabezado
    for linea in lineas[1:]:
        datos = linea.strip().split(",")

        if len(datos) == 4 and datos[1] == str(nivel) and datos[2] == "VICTORIA":
            if datos[3].isdigit():
                tiempo = int(datos[3])

                if mejor is None or tiempo < mejor:
                    mejor = tiempo

    return mejor
