"""Juega una partida minimax vs minimax con semilla y escribe el árbol de sus DOS ÚLTIMOS turnos.

Uso:  python run_arbol.py --variante base --semilla 3 > arbol.txt
"""
import argparse  # argumentos

from pesca.modelo import Juego, Dados, VARIANTES, resumen, nombre_accion  # modelo
from pesca.ia import Minimax, PoliticaMinimax  # IA
from pesca.experimentos.simulador import jugar_partida  # simulador
from pesca.experimentos.arbol import arbol_texto  # impresor de árbol


def main():
    ap = argparse.ArgumentParser()  # parser
    ap.add_argument("--variante", default="base", choices=list(VARIANTES))  # juego
    ap.add_argument("--semilla", type=int, default=3)  # partida reproducible
    args = ap.parse_args()  # leer
    juego = Juego(args.variante)  # reglas
    mm = Minimax(juego)  # IA sobre ese juego
    _, historial, final = jugar_partida(juego, PoliticaMinimax(juego, mm), PoliticaMinimax(juego, mm), Dados(args.semilla))  # partida
    print("# Partida (minimax vs minimax)")  # título
    for j, s, a, ev in historial:  # turnos jugados
        print(f"turno {s.turno + 1}: {'PNJ' if j else 'Persona'} → {nombre_accion(a)} | dado={ev.dado} capturó={ev.capturados}")  # resumen
    print("\n# Árbol de los dos últimos turnos (desde el inicio del turno 5)")  # título
    s5 = historial[4][1]  # estado antes del turno 5
    print("\n".join(arbol_texto(juego, mm, s5, turnos=2)))  # imprimir árbol


if __name__ == "__main__":
    main()
