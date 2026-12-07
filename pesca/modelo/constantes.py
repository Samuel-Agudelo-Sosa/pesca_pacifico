"""Constantes del juego: mapa, zonas y parámetros fijos (solo datos, sin lógica)."""

PUERTO, MANGLAR, BAHIA, ARRECIFE, MAR = 0, 1, 2, 3, 4  # identificador de cada zona
NOMBRES = ("Puerto", "Manglar", "Bahía", "Arrecife", "Mar abierto")  # nombre visible de cada zona
VECINOS = {  # grafo del mapa: qué zonas son vecinas
    PUERTO: (MANGLAR, BAHIA),  # el puerto toca Manglar y Bahía
    MANGLAR: (PUERTO, ARRECIFE),  # el Manglar toca Puerto y Arrecife
    BAHIA: (PUERTO, ARRECIFE),  # la Bahía toca Puerto y Arrecife
    ARRECIFE: (MANGLAR, BAHIA, MAR),  # el Arrecife toca Manglar, Bahía y Mar abierto
    MAR: (ARRECIFE,),  # Mar abierto solo toca el Arrecife
}
PUNTOS_POR_PEZ = (0, 1, 2, 3, 4)  # puntos de cada pez según la zona
PECES_INICIALES = (0, 3, 3, 4, 1)  # peces al inicio por zona (el puerto no tiene)
UMBRAL_ANZUELO = (7, 2, 3, 4, 6)  # d6 mínimo por zona (7 = imposible, como en el puerto)
ZONAS_TORMENTA = (ARRECIFE, MAR)  # zonas con riesgo de tormenta (variante B)
TURNOS_TOTALES = 6  # 3 turnos de cada jugador, alternados
PERSONA, PNJ = 0, 1  # índice de cada jugador (la persona empieza)
NOMBRES_JUGADOR = ("Persona", "PNJ")  # nombre visible de cada jugador

NINGUNA = "sin pesca"  # forma de pesca: no se pesca (puerto o zona agotada)
ANZUELO = "anzuelo"  # forma de pesca: anzuelo normal
CARNADA = "anzuelo con carnada"  # forma de pesca: anzuelo gastando carnada (variante A)
RED = "red"  # forma de pesca: red (una sola vez por partida)

VARIANTES = {  # claves aceptadas por Juego y su nombre visible
    "base": "Juego base",  # reglas de la sección 2
    "A": "Variante A: carnada",  # sección 3.1
    "B": "Variante B: mal tiempo",  # sección 3.2
}
