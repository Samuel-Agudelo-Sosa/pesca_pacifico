"""Juega una partida minimax vs minimax con semilla y escribe el árbol de sus DOS ÚLTIMOS turnos.

Uso:  python run_arbol.py --variante B --semilla 3 > arbol.txt
"""
import argparse  # argumentos de consola

from pesca.modelo import Juego, Dados, VARIANTES, resumen, nombre_accion  # modelo
from pesca.ia import Minimax, PoliticaMinimax  # IA
from pesca.experimentos.experimentos import jugar_partida  # simulador de partidas


def arbol_texto(juego, mm, s, turnos=2, sangria=0):
    """Líneas del árbol desde s, expandiendo `turnos` turnos (nodos MAX/MIN/AZAR con valores exactos)."""
    pad = "    " * sangria  # sangría según profundidad
    if juego.es_terminal(s) or turnos == 0:  # hoja
        return [f"{pad}HOJA  {resumen(s)}  → utilidad {juego.utilidad(s):+d}"]  # valor final
    tipo = "MAX (PNJ)" if juego.juega_max(s) else "MIN (persona)"  # tipo de nodo
    lineas = [f"{pad}[{tipo}] {resumen(s)}  valor = {mm.valor(s)}"]  # nodo de decisión
    for a in juego.acciones(s):  # cada acción
        q = mm._evaluar_accion(s, a)[0]  # valor esperado de la acción
        res = juego.resultados(s, a)  # hijos del nodo de azar
        etiqueta = "AZAR" if len(res) > 1 else "sin dado"  # ¿hay dado?
        lineas.append(f"{pad}  ├─ {nombre_accion(a)}  [{etiqueta}]  valor = {q}")  # la acción
        for p, h in res:  # cada resultado del dado
            lineas.append(f"{pad}  │    p = {p} ({float(p):.4f})")  # probabilidad exacta
            lineas += arbol_texto(juego, mm, h, turnos - 1, sangria + 2)  # subárbol
    return lineas  # texto completo


def main():
    ap = argparse.ArgumentParser()  # parser
    ap.add_argument("--variante", default="B", choices=list(VARIANTES))  # juego
    ap.add_argument("--semilla", type=int, default=3)  # partida reproducible
    args = ap.parse_args()  # leer argumentos
    juego = Juego(args.variante)  # reglas
    mm = Minimax(juego)  # IA sobre ese juego
    pol = PoliticaMinimax(juego, mm)  # misma política para los dos lados
    _, historial, _ = jugar_partida(juego, pol, pol, Dados(args.semilla))  # partida de ejemplo
    print("# Partida (minimax vs minimax)")  # título
    for j, s, a, ev in historial:  # turnos jugados
        print(f"turno {s.turno + 1}: {'PNJ' if j else 'Persona'} → {nombre_accion(a)} | dado={ev.dado} capturó={ev.capturados}"
              + (f" | d4 tormenta={ev.dado_tormenta}" if ev.dado_tormenta else ""))  # resumen del turno
    print("\n# Árbol de los dos últimos turnos (desde el inicio del turno 5)")  # título
    print("\n".join(arbol_texto(juego, mm, historial[4][1], turnos=2)))  # imprimir árbol


if __name__ == "__main__":
    main()
