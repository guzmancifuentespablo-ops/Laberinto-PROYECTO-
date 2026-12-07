#include <iostream>
#include <iomanip>
#include <fstream>
#include <string>
#include <cctype>
#include <cstring>
#include "nodo.h"

using namespace std;

// Proyecto: Laberinto de la Llave
// Responsable: Equipo 4
// Lista enlazada de partidas, lectura del historial y ranking por nivel.
//
// Funciones que usa main.cpp:
//   insertarAlFinal  -> inserta una copia de la partida AL FINAL de la lista
//   liberarLista     -> libera todos los nodos y deja la lista vacia
//   leerHistorial    -> lee el csv, ignora lineas mal formadas; false si no abre el archivo
//   mostrarRanking   -> filtra victorias, ordena por insercion (nivel, tiempo) e imprime
//                       (no modifica la lista original)

// ---------------------------------------------------------------
// LISTA ENLAZADA
// ---------------------------------------------------------------

// Inserta una copia de la partida AL FINAL de la lista enlazada
void insertarAlFinal(Partida*& cabeza, const Partida& nueva) {

    Partida* nodoNuevo = new Partida;

    strncpy(nodoNuevo->apodo, nueva.apodo, sizeof(nodoNuevo->apodo) - 1);
    nodoNuevo->apodo[sizeof(nodoNuevo->apodo) - 1] = '\0';

    nodoNuevo->nivel = nueva.nivel;

    strncpy(nodoNuevo->resultado, nueva.resultado, sizeof(nodoNuevo->resultado) - 1);
    nodoNuevo->resultado[sizeof(nodoNuevo->resultado) - 1] = '\0';

    nodoNuevo->tiempo = nueva.tiempo;
    nodoNuevo->siguiente = nullptr;

    // Lista vacia: el nodo nuevo es la cabeza
    if (cabeza == nullptr) {
        cabeza = nodoNuevo;
        return;
    }

    // Recorrer hasta el ultimo nodo
    Partida* actual = cabeza;
    while (actual->siguiente != nullptr) {
        actual = actual->siguiente;
    }

    actual->siguiente = nodoNuevo;
}

// Libera la memoria de la lista
void liberarLista(Partida*& cabeza) {

    while (cabeza != nullptr) {
        Partida* temporal = cabeza;
        cabeza = cabeza->siguiente;
        delete temporal;
    }
}

// ---------------------------------------------------------------
// LECTURA DEL HISTORIAL
// ---------------------------------------------------------------

// Quita espacios, tabuladores, \r y \n del inicio y del final
static string quitarEspacios(const string& texto) {

    size_t inicio = 0;
    size_t fin = texto.size();

    while (inicio < fin && isspace((unsigned char)texto[inicio])) {
        inicio++;
    }

    while (fin > inicio && isspace((unsigned char)texto[fin - 1])) {
        fin--;
    }

    return texto.substr(inicio, fin - inicio);
}

static string aMayusculas(string texto) {

    for (size_t i = 0; i < texto.size(); i++) {
        texto[i] = (char)toupper((unsigned char)texto[i]);
    }

    return texto;
}

// Convierte un texto a entero. Devuelve false si no es un numero entero completo.
static bool convertirEntero(const string& texto, int& valor) {

    if (texto.empty()) {
        return false;
    }

    try {
        size_t usados = 0;
        valor = stoi(texto, &usados);
        return usados == texto.size();
    }
    catch (...) {
        return false;
    }
}

// Separa la linea por comas en exactamente 4 campos. Devuelve false si faltan o sobran.
static bool separarCampos(const string& linea, string campos[4]) {

    size_t inicio = 0;

    for (int i = 0; i < 3; i++) {
        size_t coma = linea.find(',', inicio);

        if (coma == string::npos) {
            return false;
        }

        campos[i] = linea.substr(inicio, coma - inicio);
        inicio = coma + 1;
    }

    campos[3] = linea.substr(inicio);

    // Si todavia hay otra coma, la linea tiene mas de 4 campos
    return campos[3].find(',') == string::npos;
}

bool leerHistorial(const string& ruta, Partida*& cabeza) {

    ifstream archivo(ruta);

    if (!archivo.is_open()) {
        return false;
    }

    string linea;

    while (getline(archivo, linea)) {

        string campos[4];

        // 4 campos separados por coma
        if (!separarCampos(linea, campos)) {
            continue;
        }

        // trim a cada campo y resultado en mayusculas
        string apodo = quitarEspacios(campos[0]);
        string nivelTexto = quitarEspacios(campos[1]);
        string resultado = aMayusculas(quitarEspacios(campos[2]));
        string tiempoTexto = quitarEspacios(campos[3]);

        int nivel = 0;
        int tiempo = 0;

        // Linea valida: apodo (1 a 20), nivel 1 a 3, resultado VICTORIA o DERROTA, tiempo entero > 0
        if (apodo.empty() || apodo.length() > 20) {
            continue;
        }

        if (!convertirEntero(nivelTexto, nivel) || nivel < 1 || nivel > 3) {
            continue;
        }

        if (resultado != "VICTORIA" && resultado != "DERROTA") {
            continue;
        }

        if (!convertirEntero(tiempoTexto, tiempo) || tiempo <= 0) {
            continue;
        }

        // Crear la partida e insertarla al final de la lista
        Partida nueva{};
        strncpy(nueva.apodo, apodo.c_str(), sizeof(nueva.apodo) - 1);
        strncpy(nueva.resultado, resultado.c_str(), sizeof(nueva.resultado) - 1);
        nueva.nivel = nivel;
        nueva.tiempo = tiempo;
        nueva.siguiente = nullptr;

        insertarAlFinal(cabeza, nueva);
    }

    archivo.close();

    return true;
}

// ---------------------------------------------------------------
// RANKING
// ---------------------------------------------------------------

// Crea una lista nueva solo con las victorias, dejando el menor tiempo de cada (apodo, nivel)
static Partida* filtrarMejoresVictorias(Partida* cabeza) {

    Partida* mejores = nullptr;

    for (Partida* actual = cabeza; actual != nullptr; actual = actual->siguiente) {

        if (strcmp(actual->resultado, "VICTORIA") != 0) {
            continue;
        }

        // Buscar si ese jugador ya tiene una victoria en ese nivel
        Partida* existente = mejores;

        while (existente != nullptr) {
            if (strcmp(existente->apodo, actual->apodo) == 0 && existente->nivel == actual->nivel) {
                break;
            }
            existente = existente->siguiente;
        }

        if (existente == nullptr) {
            insertarAlFinal(mejores, *actual);
        }
        else if (actual->tiempo < existente->tiempo) {
            existente->tiempo = actual->tiempo;
        }
    }

    return mejores;
}

// Devuelve true si a va ANTES que b: primero el nivel menor y, en el mismo nivel, el menor tiempo
static bool vaAntes(const Partida* a, const Partida* b) {

    if (a->nivel != b->nivel) {
        return a->nivel < b->nivel;
    }

    return a->tiempo < b->tiempo;
}

// Ordenamiento por insercion sobre la lista enlazada.
// Se saca el primer nodo de la lista desordenada y se inserta en su lugar dentro de la ordenada.
static Partida* ordenarPorInsercion(Partida* desordenada) {

    Partida* ordenada = nullptr;

    while (desordenada != nullptr) {

        Partida* nodo = desordenada;
        desordenada = desordenada->siguiente;

        // Va al inicio de la lista ordenada
        if (ordenada == nullptr || vaAntes(nodo, ordenada)) {
            nodo->siguiente = ordenada;
            ordenada = nodo;
        }
        // Buscar su lugar dentro de la lista ordenada
        else {
            Partida* actual = ordenada;

            while (actual->siguiente != nullptr && !vaAntes(nodo, actual->siguiente)) {
                actual = actual->siguiente;
            }

            nodo->siguiente = actual->siguiente;
            actual->siguiente = nodo;
        }
    }

    return ordenada;
}

void mostrarRanking(Partida* cabeza) {

    Partida* ranking = filtrarMejoresVictorias(cabeza);
    ranking = ordenarPorInsercion(ranking);

    cout << "\nRANKING POR NIVEL (mejor tiempo de cada jugador)\n";

    if (ranking == nullptr) {
        cout << "\nTodavia no hay partidas ganadas.\n";
        return;
    }

    int nivelActual = 0;
    int posicion = 0;

    for (Partida* actual = ranking; actual != nullptr; actual = actual->siguiente) {

        // Nuevo nivel: la posicion vuelve a 1
        if (actual->nivel != nivelActual) {
            nivelActual = actual->nivel;
            posicion = 0;

            cout << "\nNivel " << nivelActual << "\n";
            cout << "Pos  " << left << setw(21) << "Apodo" << right << setw(5) << "Nivel" << setw(10) << "Tiempo" << "\n";
        }

        posicion++;

        cout << setw(3) << right << posicion << "  "
             << left << setw(21) << actual->apodo
             << right << setw(5) << actual->nivel
             << setw(8) << actual->tiempo << " s\n";
    }

    cout << endl;

    liberarLista(ranking);
}
