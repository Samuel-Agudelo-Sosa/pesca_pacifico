"""IA: minimax con nodos de azar y políticas de comparación. Solo conoce la INTERFAZ del juego."""
from .minimax import Minimax, Decision, desempate_puntos_esperados  # algoritmo principal
from .politicas import PoliticaMinimax, PoliticaVoraz, PoliticaAzar  # jugadores automáticos
