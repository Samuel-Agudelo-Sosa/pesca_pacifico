"""Clases de datos del juego: Estado, Accion y Evento (POO sin librerías extra).

Estado y Accion definen __eq__ y __hash__ POR CONTENIDO: dos estados con los mismos datos son "iguales"
y tienen el mismo hash, así la caché de minimax reconoce estados repetidos. Por eso son INMUTABLES
por convención: nunca se modifican, siempre se crea uno nuevo.
"""
from .constantes import NOMBRES, NINGUNA  # nombres para imprimir


class Estado:
    """Foto completa de la partida. Los pares van indexados por jugador (0 = persona, 1 = PNJ)."""
    __slots__ = ("turno", "pos", "peces", "puntos", "red", "_clave", "_hash")  # menos memoria por objeto

    def __init__(self, turno, pos, peces, puntos, red):
        self.turno = turno  # turnos ya jugados (0..6); par = juega la persona, impar = el PNJ
        self.pos = pos  # tupla (zona persona, zona PNJ)
        self.peces = peces  # tupla: peces que quedan en cada zona (compartidos)
        self.puntos = puntos  # tupla (puntos persona, puntos PNJ)
        self.red = red  # tupla: 1 si el jugador aún tiene su red, 0 si ya la gastó
        self._clave = (turno, pos, peces, puntos, red)  # lo que identifica al estado
        self._hash = hash(self._clave)  # se calcula una sola vez (el estado no cambia)

    def __eq__(self, otro):
        return isinstance(otro, Estado) and self._clave == otro._clave  # iguales si tienen los mismos datos

    def __hash__(self):
        return self._hash  # mismo contenido → mismo hash → misma entrada de la caché

    def __repr__(self):
        return f"Estado{self._clave}"  # para depurar e imprimir


class Accion:
    """Navegar + pescar es UNA sola decisión."""
    __slots__ = ("destino", "forma", "_clave", "_hash")  # menos memoria por objeto

    def __init__(self, destino, forma):
        self.destino = destino  # zona a la que navega (puede ser la misma en la que está)
        self.forma = forma  # NINGUNA, ANZUELO o RED
        self._clave = (destino, forma)  # lo que identifica a la acción
        self._hash = hash(self._clave)  # hash fijo

    def __eq__(self, otro):
        return isinstance(otro, Accion) and self._clave == otro._clave  # iguales si mismo destino y forma

    def __hash__(self):
        return self._hash  # permite usarla como clave de diccionario

    def __repr__(self):
        return f"Accion{self._clave}"  # para depurar e imprimir


class Evento:
    """Lo que ocurrió al ejecutar una acción con dados reales (solo para mostrar en pantalla)."""

    def __init__(self, jugador, accion, dado, umbral, estorbo, capturados, ganados, dado_tormenta, tormenta):
        self.jugador = jugador  # quién jugó
        self.accion = accion  # qué decidió
        self.dado = dado  # resultado del d6 (anzuelo) o d4 (red); 0 si no se lanzó
        self.umbral = umbral  # d6 mínimo que necesitaba (0 si no aplica)
        self.estorbo = estorbo  # había rival en la zona al pescar
        self.capturados = capturados  # peces capturados
        self.ganados = ganados  # puntos ganados por la pesca
        self.dado_tormenta = dado_tormenta  # resultado del d4 de tormenta (0 si no se lanzó)
        self.tormenta = tormenta  # hubo tormenta (variante B)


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
