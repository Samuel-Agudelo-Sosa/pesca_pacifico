"""Reglas del juego base y de las variantes A (carnada) y B (mal tiempo).

Todas las reglas dependen de UNA función determinista: `resolver(estado, accion, dados...)`.
 - `ejecutar`   la llama con dados reales (partida de verdad).
 - `resultados` la llama con TODOS los valores posibles del dado (nodos de azar de la IA).
Así la partida y el árbol de búsqueda nunca pueden contradecirse.
"""
from fractions import Fraction  # probabilidades exactas (sin errores de redondeo)
from typing import List, Tuple  # tipos para documentar

from .constantes import (PUERTO, VECINOS, PUNTOS_POR_PEZ, PECES_INICIALES, UMBRAL_ANZUELO,
                         ZONAS_TORMENTA, TURNOS_TOTALES, PERSONA, PNJ, NINGUNA, ANZUELO,
                         CARNADA, RED, VARIANTES)  # datos fijos del juego
from .estado import Estado, Accion, Evento, reemplazar  # estructuras inmutables


class Juego:
    def __init__(self, variante: str = "base"):
        if variante not in VARIANTES:  # validar la variante pedida
            raise ValueError(f"Variante desconocida: {variante}")  # error claro
        self.variante = variante  # 'base', 'A' o 'B'
        self.carnada_inicial = 1 if variante == "A" else 0  # variante A: 1 carnada por lancha
        self.mal_tiempo = variante == "B"  # variante B: hay tormentas

    # ------------------------------------------------------------------ consultas básicas
    def estado_inicial(self) -> Estado:
        c = self.carnada_inicial  # carnadas iniciales
        return Estado(0, (PUERTO, PUERTO), PECES_INICIALES, (0, 0), (1, 1), (c, c))  # ambos en el puerto

    def es_terminal(self, s: Estado) -> bool:
        return s.turno >= TURNOS_TOTALES  # la partida dura 6 turnos

    def jugador(self, s: Estado) -> int:
        return s.turno % 2  # turnos pares: persona; impares: PNJ

    def juega_max(self, s: Estado) -> bool:
        return self.jugador(s) == PNJ  # el PNJ maximiza (nodo MAX), la persona minimiza (MIN)

    def utilidad(self, s: Estado) -> int:
        dif = s.puntos[PNJ] - s.puntos[PERSONA]  # ventaja del PNJ en puntos
        return (dif > 0) - (dif < 0)  # +1 gana PNJ, -1 gana persona, 0 empate

    # ------------------------------------------------------------------ acciones legales
    def acciones(self, s: Estado) -> List[Accion]:
        j = self.jugador(s)  # quién juega
        lista = []  # acciones legales
        for destino in (s.pos[j],) + VECINOS[s.pos[j]]:  # quedarse o ir a un vecino
            if destino == PUERTO or s.peces[destino] == 0:  # sin pesca posible
                lista.append(Accion(destino, NINGUNA))  # solo navegar
                continue  # siguiente destino
            lista.append(Accion(destino, ANZUELO))  # el anzuelo siempre se puede
            if s.carnada[j] > 0:  # variante A: queda carnada
                lista.append(Accion(destino, CARNADA))  # anzuelo con carnada (decisión distinta)
            if s.red[j] > 0:  # la red solo una vez
                lista.append(Accion(destino, RED))  # pescar con red
        return lista  # pescar es obligatorio si hay peces: no hay opción "no pescar"

    # ------------------------------------------------------------------ reglas de pesca
    @staticmethod
    def umbral(zona: int, estorbo: bool, carnada: bool) -> int:
        """d6 mínimo para capturar (<=1 seguro, >6 imposible)."""
        return UMBRAL_ANZUELO[zona] + (1 if estorbo else 0) - (1 if carnada else 0)  # estorbo +1, carnada -1

    def _hay_tormenta(self, a: Accion) -> bool:
        return self.mal_tiempo and a.forma != NINGUNA and a.destino in ZONAS_TORMENTA  # variante B al pescar allí

    def resolver(self, s: Estado, a: Accion, dado: int = 0, dado_tormenta: int = 0) -> Tuple[Estado, Evento]:
        """Aplica la acción con valores de dado ya conocidos (función determinista)."""
        j, r, z = self.jugador(s), 1 - self.jugador(s), a.destino  # jugador, rival y zona
        pos, peces, puntos = reemplazar(s.pos, j, z), s.peces, s.puntos  # navegar primero
        red, carnada = s.red, s.carnada  # recursos que pueden gastarse
        capturados = ganados = umbral = 0  # resultado de la pesca
        estorbo = tormenta = False  # banderas del turno
        if a.forma != NINGUNA:  # hay pesca
            estorbo = s.pos[r] == z  # la lancha rival está en la misma zona
            if a.forma == RED:  # pesca con red
                capturados = max(dado - 2 - (1 if estorbo else 0), 0)  # d4-2, menos 1 si hay estorbo
                red = reemplazar(red, j, 0)  # la red se gasta aunque no capture
            else:  # anzuelo (con o sin carnada)
                usa_carnada = a.forma == CARNADA  # ¿gasta carnada?
                umbral = self.umbral(z, estorbo, usa_carnada)  # número necesario
                capturados = 1 if dado >= umbral else 0  # captura 1 pez si alcanza
                if usa_carnada:  # la carnada se gasta aunque falle
                    carnada = reemplazar(carnada, j, carnada[j] - 1)  # una carnada menos
            capturados = min(capturados, peces[z])  # no puede capturar más de los que quedan
            peces = reemplazar(peces, z, peces[z] - capturados)  # los peces desaparecen
            ganados = capturados * PUNTOS_POR_PEZ[z]  # puntos de la zona por pez
            puntos = reemplazar(puntos, j, puntos[j] + ganados)  # primero se suma...
            if self._hay_tormenta(a) and dado_tormenta == 1:  # d4 = 1: tormenta
                tormenta = True  # hubo tormenta
                puntos = reemplazar(puntos, j, max(puntos[j] - 1, 0))  # ...luego se resta 1 (mínimo 0)
                pos = reemplazar(pos, j, PUERTO)  # y la arrastra al puerto
        nuevo = Estado(s.turno + 1, pos, peces, puntos, red, carnada)  # estado que queda
        evento = Evento(j, a, dado, umbral, estorbo, capturados, ganados, dado_tormenta, tormenta)  # para mostrar
        return nuevo, evento  # ambos resultados

    # ------------------------------------------------------------------ dados reales (partida)
    def ejecutar(self, s: Estado, a: Accion, dados) -> Tuple[Estado, Evento]:
        """Juega la acción lanzando dados reales (los da el modelo `Dados`)."""
        dado = dados.lanzar(4 if a.forma == RED else 6) if a.forma != NINGUNA else 0  # d4 red / d6 anzuelo
        d_t = dados.lanzar(4) if self._hay_tormenta(a) else 0  # d4 de tormenta si aplica
        return self.resolver(s, a, dado, d_t)  # misma regla que usa la IA

    # ------------------------------------------------------------------ nodo de azar (IA)
    def resultados(self, s: Estado, a: Accion) -> List[Tuple[Fraction, Estado]]:
        """Nodo de AZAR: lista de (probabilidad exacta, estado). Une resultados que dejan igual estado."""
        if a.forma == NINGUNA:  # sin dado: un solo resultado seguro
            return [(Fraction(1), self.resolver(s, a)[0])]  # probabilidad 1
        caras = 4 if a.forma == RED else 6  # d4 (red) o d6 (anzuelo)
        tormenta = self._hay_tormenta(a)  # ¿hay segundo dado?
        dados_t = (1, 2, 3, 4) if tormenta else (0,)  # valores del d4 de tormenta
        conteo = {}  # estado -> cuántas combinaciones de dados lo producen
        for d in range(1, caras + 1):  # cada cara del dado de pesca
            for t in dados_t:  # cada cara del dado de tormenta
                hijo = self.resolver(s, a, d, t)[0]  # estado resultante
                conteo[hijo] = conteo.get(hijo, 0) + 1  # sumar combinación
        total = caras * len(dados_t)  # combinaciones equiprobables
        return [(Fraction(c, total), h) for h, c in conteo.items()]  # probabilidad = casos / total

    def puntos_esperados(self, s: Estado, a: Accion) -> Fraction:
        """Puntos netos esperados por quien juega en ESTE turno (los usa el PNJ voraz y el desempate)."""
        j = self.jugador(s)  # quién juega
        return sum((p * (h.puntos[j] - s.puntos[j]) for p, h in self.resultados(s, a)), Fraction(0))  # E[Δpuntos]
