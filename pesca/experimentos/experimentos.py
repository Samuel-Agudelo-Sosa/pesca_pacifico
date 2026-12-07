"""Experimentos 1, 2, 3 y 4 del enunciado. Devuelven datos; el formateo está en reporte.py."""
import math  # raíz cuadrada para el error estándar
import random  # generador de las políticas al azar
from collections import Counter  # contadores de uso

from ..modelo import Dados, CARNADA, PERSONA, PNJ  # dados y constantes
from ..ia import PoliticaMinimax, PoliticaVoraz, PoliticaAzar  # jugadores automáticos
from .simulador import jugar_partida  # simulador de partidas


def experimento1(juego, mm):
    """Valor del estado inicial y de cada primera acción de la persona."""
    return mm.decidir(juego.estado_inicial())  # Decision con todos los valores


def experimento2(juego, mm, n, semilla):
    """Minimax vs minimax, n partidas: el promedio debe acercarse al valor inicial."""
    pol = PoliticaMinimax(juego, mm)  # la misma política juega ambos lados (MAX o MIN según el nodo)
    dados = Dados(semilla)  # dados reproducibles
    cont = {1: 0, 0: 0, -1: 0}  # victorias PNJ, empates, victorias persona
    uso = {"visitas": [Counter(), Counter()], "carnada": [Counter(), Counter()],
           "tormentas": [0, 0], "partidas": n}  # estadísticas para el experimento 4
    for _ in range(n):  # n partidas
        r, historial, _ = jugar_partida(juego, pol, pol, dados)  # una partida
        cont[r] += 1  # contar resultado
        for j, s, a, ev in historial:  # registrar el uso de zonas y carnada
            uso["visitas"][j][a.destino] += 1  # visita a la zona de destino
            if a.forma == CARNADA:  # variante A
                uso["carnada"][j][(a.destino, s.turno // 2 + 1)] += 1  # (zona, nº de turno propio)
            uso["tormentas"][j] += ev.tormenta  # variante B
    media = (cont[1] - cont[-1]) / n  # promedio de +1/0/-1
    var = (cont[1] + cont[-1]) / n - media ** 2  # varianza muestral
    ee = math.sqrt(var / n)  # error estándar de la media
    return {"n": n, "cont": cont, "media": media, "ee": ee, "uso": uso}  # datos del experimento


def experimento3(juego, mm, n, semilla):
    """3 PNJ (minimax, voraz, azar) contra 2 personas simuladas (azar, voraz), n partidas por pareja."""
    pnjs = {"minimax": lambda: PoliticaMinimax(juego, mm),  # PNJ óptimo
            "voraz": lambda: PoliticaVoraz(juego),  # PNJ de puntos esperados
            "azar": lambda: PoliticaAzar(juego, random.Random(semilla + 1))}  # PNJ aleatorio
    personas = {"azar": lambda: PoliticaAzar(juego, random.Random(semilla + 2)),  # persona aleatoria
                "voraz": lambda: PoliticaVoraz(juego)}  # persona voraz
    tabla = {}  # (pnj, persona) -> {1,0,-1}
    for k, (np_, fp) in enumerate(pnjs.items()):  # cada PNJ
        for m, (nq, fq) in enumerate(personas.items()):  # cada persona
            pol_pnj, pol_per = fp(), fq()  # políticas nuevas
            dados = Dados(semilla + 10 * k + m)  # semilla distinta por pareja
            cont = {1: 0, 0: 0, -1: 0}  # resultados
            for _ in range(n):  # n partidas
                cont[jugar_partida(juego, pol_per, pol_pnj, dados)[0]] += 1  # contar
            tabla[(np_, nq)] = cont  # guardar
    return tabla  # victorias/empates/derrotas desde el PNJ
