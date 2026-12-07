"""Estructuras de datos inmutables: Estado, Accion y Evento (sirven de clave de caché)."""
from typing import NamedTuple, Tuple  # tipos para documentar los campos

from .constantes import NOMBRES, NINGUNA, NOMBRES_JUGADOR  # nombres para imprimir


class Estado(NamedTuple):
    """Foto completa de la partida. Los pares van indexados por jugador (0=persona, 1=PNJ)."""
    turno: int  # turnos ya jugados (0..6); par = juega la persona, impar = el PNJ
    pos: Tuple[int, int]  # zona donde está la lancha de cada jugador
    peces: Tuple[int, ...]  # peces que quedan en cada zona (compartidos)
    puntos: Tuple[int, int]  # puntos de cada jugador
    red: Tuple[int, int]  # 1 si el jugador aún tiene su red, 0 si ya la gastó
    carnada: Tuple[int, int]  # carnadas disponibles (solo variante A; 0 en las demás)


class Accion(NamedTuple):
    """Navegar + pescar es UNA sola decisión."""
    destino: int  # zona a la que navega (puede ser la misma en la que está)
    forma: str  # NINGUNA, ANZUELO, CARNADA o RED


class Evento(NamedTuple):
    """Lo que ocurrió al ejecutar una acción con dados reales (para mostrar en pantalla)."""
    jugador: int  # quién jugó
    accion: Accion  # qué decidió
    dado: int  # resultado del d6 (anzuelo) o d4 (red); 0 si no se lanzó
    umbral: int  # d6 mínimo que necesitaba (0 si no aplica)
    estorbo: bool  # había rival en la zona al pescar
    capturados: int  # peces capturados
    ganados: int  # puntos ganados por la pesca
    dado_tormenta: int  # resultado del d4 de tormenta (0 si no se lanzó)
    tormenta: bool  # hubo tormenta (variante B)


def reemplazar(tupla, i, valor):
    """Devuelve una copia de la tupla con la posición i cambiada."""
    return tupla[:i] + (valor,) + tupla[i + 1:]  # corta y pega (las tuplas no se modifican)


def nombre_accion(a: Accion) -> str:
    """Texto corto de una acción, p. ej. 'Bahía + red'."""
    if a.forma == NINGUNA:  # sin pesca
        return f"{NOMBRES[a.destino]} ({NINGUNA})"  # solo navegar
    return f"{NOMBRES[a.destino]} + {a.forma}"  # navegar y pescar


def resumen(s: Estado) -> str:
    """Resumen de una línea del estado (útil para imprimir árboles y depurar)."""
    return (f"t={s.turno} pos={NOMBRES[s.pos[0]]}/{NOMBRES[s.pos[1]]} peces={list(s.peces[1:])} "
            f"pts={s.puntos[0]}-{s.puntos[1]} red={s.red} carnada={s.carnada}")  # todo en una línea


def nombre_jugador(j: int) -> str:
    """Nombre visible del jugador j."""
    return NOMBRES_JUGADOR[j]  # 'Persona' o 'PNJ'
