"""Jugadores automáticos. Todos tienen `elegir(estado) -> acción`, así el simulador los trata igual."""
from .minimax import Minimax  # algoritmo de búsqueda


class PoliticaMinimax:
    nombre = "minimax"  # nombre para los reportes

    def __init__(self, juego, minimax=None):
        self.mm = minimax or Minimax(juego)  # puede compartirse la caché entre políticas
        self._memo = {}  # estado -> acción ya decidida (acelera las simulaciones)

    def elegir(self, s):
        if s not in self._memo:  # decidir solo la primera vez
            self._memo[s] = self.mm.decidir(s).accion  # PNJ: mayor valor; persona: menor valor
        return self._memo[s]  # acción elegida


class PoliticaVoraz:
    nombre = "voraz"  # elige lo que más puntos esperados da en ese turno

    def __init__(self, juego):
        self.juego = juego  # para consultar reglas

    def elegir(self, s):
        acciones = self.juego.acciones(s)  # acciones legales
        return max(acciones, key=lambda a: self.juego.puntos_esperados(s, a))  # empate: la primera


class PoliticaAzar:
    nombre = "azar"  # elige una acción legal al azar

    def __init__(self, juego, rng):
        self.juego, self.rng = juego, rng  # reglas y generador propio

    def elegir(self, s):
        return self.rng.choice(self.juego.acciones(s))  # uniforme entre las acciones legales
