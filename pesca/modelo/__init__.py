"""MODELO: reglas, estado y dados. No importa nada de IA, vista ni controlador."""
from .constantes import *  # noqa: F401,F403  (constantes públicas del juego)
from .estado import Estado, Accion, Evento, nombre_accion, resumen  # estructuras de datos
from .dados import Dados  # generador de dados con semilla
from .juego import Juego  # reglas del juego
