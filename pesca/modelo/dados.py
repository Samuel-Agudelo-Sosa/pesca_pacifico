"""Dados reales de la partida (con semilla para poder repetirla). La IA NO usa esta clase."""
import random  # generador pseudoaleatorio


class Dados:
    def __init__(self, semilla=None):
        self.semilla = semilla  # semilla configurable (None = aleatoria)
        self._rng = random.Random(semilla)  # generador propio: no toca el global

    def lanzar(self, caras: int) -> int:
        """Lanza un dado de `caras` caras (4 o 6) y devuelve 1..caras."""
        return self._rng.randint(1, caras)  # uniforme entre 1 y caras
