"""Simulador de partidas completas entre dos políticas (sin interfaz)."""


def jugar_partida(juego, pol_persona, pol_pnj, dados):
    """Juega una partida entera. Devuelve (resultado desde el PNJ, historial, estado final)."""
    s = juego.estado_inicial()  # empieza la partida
    politicas = (pol_persona, pol_pnj)  # índice 0 = persona, 1 = PNJ
    historial = []  # lista de (jugador, estado antes, acción, evento)
    while not juego.es_terminal(s):  # hasta completar los 6 turnos
        j = juego.jugador(s)  # a quién le toca
        a = politicas[j].elegir(s)  # la política decide
        s2, ev = juego.ejecutar(s, a, dados)  # se lanzan los dados reales
        historial.append((j, s, a, ev))  # guardar el turno
        s = s2  # avanzar
    return juego.utilidad(s), historial, s  # +1 PNJ, 0 empate, -1 persona
