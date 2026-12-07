"""Estructuras de datos inmutables: Estado, Accion y Evento (sirven de clave de caché)."""
from collections import namedtuple  # tupla con nombres: s.puntos en vez de s[3]

from .constantes import NOMBRES, NINGUNA  # nombres para imprimir

# Foto completa de la partida. Los pares van indexados por jugador (0 = persona, 1 = PNJ).
# turno: turnos ya jugados (0..6); par = juega la persona, impar = el PNJ
# pos: zona de cada lancha · peces: peces que quedan por zona · puntos: de cada jugador
# red: 1 si aún tiene su red, 0 si ya la gastó
Estado = namedtuple("Estado", "turno pos peces puntos red")  # es una tupla: hashable, sirve de clave de caché

# Navegar + pescar es UNA sola decisión. destino = zona a la que navega; forma = NINGUNA, ANZUELO o RED
Accion = namedtuple("Accion", "destino forma")  # también hashable

# Lo que ocurrió al ejecutar una acción con dados reales (para mostrar en pantalla)
Evento = namedtuple("Evento", "jugador accion dado umbral estorbo capturados ganados dado_tormenta tormenta")  # solo para mostrar


def reemplazar(tupla, i, valor):
    """Devuelve una copia de la tupla con la posición i cambiada."""
    return tupla[:i] + (valor,) + tupla[i + 1:]  # corta y pega (las tuplas no se modifican)


def nombre_accion(a):
    """Texto corto de una acción, p. ej. 'Bahía + red'."""
    if a.forma == NINGUNA:  # sin pesca
        return f"{NOMBRES[a.destino]} ({NINGUNA})"  # solo navegar
    return f"{NOMBRES[a.destino]} + {a.forma}"  # navegar y pescar


def resumen(s):
    """Resumen de una línea del estado (útil para imprimir árboles y depurar)."""
    return (f"t={s.turno} pos={NOMBRES[s.pos[0]]}/{NOMBRES[s.pos[1]]} peces={list(s.peces[1:])} "
            f"pts={s.puntos[0]}-{s.puntos[1]} red={s.red}")  # todo en una línea
