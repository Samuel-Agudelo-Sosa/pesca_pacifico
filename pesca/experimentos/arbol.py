"""Imprime el árbol de decisión de los últimos turnos (para calcularlo y verificarlo a mano)."""
from fractions import Fraction  # probabilidades exactas

from ..modelo import nombre_accion, resumen  # textos legibles


def arbol_texto(juego, mm, s, turnos=2, sangria=0):
    """Devuelve las líneas del árbol desde s, expandiendo `turnos` turnos (MAX/MIN/AZAR con valores)."""
    pad = "    " * sangria  # sangría según profundidad
    if juego.es_terminal(s) or turnos == 0:  # hoja
        return [f"{pad}HOJA  {resumen(s)}  → utilidad {juego.utilidad(s):+d}"]  # valor final
    tipo = "MAX (PNJ)" if juego.juega_max(s) else "MIN (persona)"  # tipo de nodo
    lineas = [f"{pad}[{tipo}] {resumen(s)}  valor = {mm.valor(s)}"]  # nodo de decisión
    for a in juego.acciones(s):  # cada acción
        q = mm._evaluar_accion(s, a)[0]  # valor esperado de la acción
        res = juego.resultados(s, a)  # hijos del nodo de azar
        etiqueta = "AZAR" if len(res) > 1 else "sin dado"  # ¿hay azar?
        lineas.append(f"{pad}  ├─ {nombre_accion(a)}  [{etiqueta}]  valor = {q}")  # la acción
        for p, h in res:  # cada resultado del dado
            lineas.append(f"{pad}  │    p = {p} ({float(p):.4f})")  # probabilidad exacta
            lineas += arbol_texto(juego, mm, h, turnos - 1, sangria + 2)  # subárbol
    return lineas  # texto completo
