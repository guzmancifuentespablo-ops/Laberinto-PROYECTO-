#include <iostream>
#include <string>
#include "nodo.h"

using namespace std;

// Funciones definidas en ranking.cpp
void liberarLista(Partida*& cabeza);
bool leerHistorial(const string& ruta, Partida*& cabeza);
void mostrarRanking(Partida* cabeza);

// Para compilar (dentro de la carpeta cpp_datos):
//     g++ main.cpp ranking.cpp -o ranking
//
// El programa lee ../python/historial.csv. Tambien se puede indicar otro archivo:
//     ./ranking ruta/al/historial.csv

int main(int argc, char* argv[]) {

    string ruta = "../python/historial.csv";

    if (argc > 1) {
        ruta = argv[1];
    }

    Partida* cabeza = nullptr;

    // Leer el historial y construir la lista enlazada
    if (!leerHistorial(ruta, cabeza)) {
        cout << "No existe historial.csv" << endl;
        return 1;
    }

    // Filtrar, ordenar por insercion e imprimir el ranking
    mostrarRanking(cabeza);

    // Liberar la memoria de la lista enlazada
    liberarLista(cabeza);

    return 0;
}


