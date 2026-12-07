"""Pruebas de reglas y minimax contra los ejemplos y tablas del enunciado."""
import unittest  # framework de pruebas estándar
from fractions import Fraction as F  # fracciones exactas

from pesca.modelo import *  # noqa: F401,F403  (Juego, Estado, Accion, constantes)
from pesca.modelo.estado import Estado, Accion  # estructuras
from pesca.ia import Minimax  # algoritmo


def prob_exito(juego, s, a):
    """Probabilidad de que el anzuelo capture un pez (suma de resultados donde sube el puntaje)."""
    j = juego.jugador(s)  # quién pesca
    return sum(p for p, h in juego.resultados(s, a) if h.puntos[j] > s.puntos[j])  # P(ganar puntos)


def estado(turno=0, pos=(MANGLAR, BAHIA), peces=(0, 3, 3, 4, 1), puntos=(0, 0), red=(0, 0)):
    return Estado(turno, pos, peces, puntos, red)  # atajo para armar estados de prueba


class TestReglas(unittest.TestCase):
    def test_tabla_anzuelo_base(self):
        j = Juego("base")  # juego base
        for zona, esperado in [(MANGLAR, F(5, 6)), (BAHIA, F(4, 6)), (ARRECIFE, F(3, 6)), (MAR, F(1, 6))]:
            s = estado(pos=(PUERTO, PUERTO))  # sin rival en la zona
            self.assertEqual(prob_exito(j, s, Accion(zona, ANZUELO)), esperado)  # tabla 2.1

    def test_estorbo_pide_uno_mas_en_el_anzuelo(self):
        j = Juego("base")  # base
        for zona, u in [(MANGLAR, 3), (BAHIA, 4), (ARRECIFE, 5), (MAR, 7)]:  # umbral con rival en la zona
            self.assertEqual(j.umbral(zona, True), u)  # 7 = imposible

    def test_mar_abierto_con_estorbo_imposible(self):
        j = Juego("base")  # rival en la misma zona
        s = estado(pos=(MAR, MAR))  # ambos en mar abierto
        self.assertEqual(prob_exito(j, s, Accion(MAR, ANZUELO)), F(0))  # imposible

    def test_red_distribucion_y_estorbo(self):
        j = Juego("base")  # base
        s = estado(pos=(PUERTO, PUERTO), red=(1, 1))  # red disponible, sin estorbo
        r = {h.puntos[0]: p for p, h in j.resultados(s, Accion(ARRECIFE, RED))}  # puntos -> prob
        self.assertEqual(r, {0: F(1, 2), 3: F(1, 4), 6: F(1, 4)})  # 0/1/2 peces * 3 puntos
        s = estado(pos=(ARRECIFE, ARRECIFE), red=(1, 1))  # con estorbo: 1 pez menos
        r = {h.puntos[0]: p for p, h in j.resultados(s, Accion(ARRECIFE, RED))}  # puntos -> prob
        self.assertEqual(r, {0: F(3, 4), 3: F(1, 4)})  # solo con 4 captura 1

    def test_red_no_captura_mas_de_los_que_quedan_y_se_gasta(self):
        j = Juego("base")  # base
        s = estado(pos=(PUERTO, PUERTO), peces=(0, 3, 3, 4, 1), red=(1, 1))  # mar con 1 pez
        for p, h in j.resultados(s, Accion(MAR, RED)):  # todos los resultados
            self.assertLessEqual(h.puntos[0], 4)  # máximo 1 pez * 4 puntos
            self.assertEqual(h.red[0], 0)  # la red se gasta siempre

    def test_pescar_es_obligatorio_si_hay_peces(self):
        j = Juego("base")  # base
        formas = {a.forma for a in j.acciones(j.estado_inicial()) if a.destino == MANGLAR}  # opciones en manglar
        self.assertNotIn(NINGUNA, formas)  # no se puede navegar sin pescar
        s = estado(peces=(0, 0, 3, 4, 1), pos=(PUERTO, PUERTO))  # manglar agotado
        self.assertEqual([a.forma for a in j.acciones(s) if a.destino == MANGLAR], [NINGUNA])  # solo navegar

    def test_tormenta_variante_B(self):
        j = Juego("B")  # variante B
        s = estado(pos=(PUERTO, PUERTO), puntos=(0, 0))  # persona en el puerto
        res = j.resultados(s, Accion(ARRECIFE, ANZUELO))  # pesca en arrecife
        p_puerto = sum(p for p, h in res if h.pos[0] == PUERTO)  # arrastrada al puerto
        self.assertEqual(p_puerto, F(1, 4))  # d4 = 1
        for p, h in res:  # puntos nunca negativos
            self.assertGreaterEqual(h.puntos[0], 0)  # mínimo 0
        s2 = estado(pos=(PUERTO, PUERTO), puntos=(5, 0))  # ya tenía 5 puntos
        res = j.resultados(s2, Accion(ARRECIFE, ANZUELO))  # pesca en arrecife
        self.assertIn(5 + 3 - 1, {h.puntos[0] for p, h in res})  # captura 3 y la tormenta resta 1 (tras sumar)
        self.assertEqual(Juego("base").resultados(s2, Accion(ARRECIFE, ANZUELO))[0][1].pos[0], ARRECIFE)  # base: sin tormenta
        res = j.resultados(s2, Accion(BAHIA, ANZUELO))  # bahía no tiene tormenta
        self.assertTrue(all(h.pos[0] == BAHIA for p, h in res))  # nadie vuelve al puerto

    def test_probabilidades_suman_uno(self):
        for v in ("base", "B"):  # ambos juegos
            j = Juego(v)  # juego
            s = j.estado_inicial()  # estado inicial
            for a in j.acciones(s):  # cada acción
                self.assertEqual(sum(p for p, _ in j.resultados(s, a)), 1)  # distribución válida


class TestMinimax(unittest.TestCase):
    def test_ejemplo_4_1_del_enunciado(self):
        j = Juego("base")  # base
        # Turno 6 (índice 5, juega PNJ), 2-2, PNJ en Manglar (1 pez), persona en Mar, Arrecife con 4, PNJ sin red
        s = Estado(5, (MAR, MANGLAR), (0, 1, 0, 4, 0), (2, 2), (0, 0))  # estado del ejemplo
        d = Minimax(j).decidir(s)  # búsqueda
        valores = {(a.destino, a.forma): q for a, q in d.valores}  # acción -> valor
        self.assertEqual(valores[(MANGLAR, ANZUELO)], F(5, 6))  # quedarse y pescar
        self.assertEqual(valores[(PUERTO, NINGUNA)], 0)  # volver al puerto: empate
        self.assertEqual(valores[(ARRECIFE, ANZUELO)], F(1, 2))  # ir al arrecife
        self.assertEqual(d.valor, F(5, 6))  # valor del nodo MAX
        self.assertEqual((d.accion.destino, d.accion.forma), (MANGLAR, ANZUELO))  # se queda en el Manglar

    def test_cache_no_cambia_el_valor(self):
        j = Juego("base")  # base
        s = Estado(3, (BAHIA, ARRECIFE), (0, 2, 1, 3, 1), (3, 4), (0, 1))  # estado a medio juego
        con, sin = Minimax(j, True).valor(s), Minimax(j, False).valor(s)  # con y sin caché
        self.assertEqual(con, sin)  # la caché es solo una optimización exacta


if __name__ == "__main__":
    unittest.main()
