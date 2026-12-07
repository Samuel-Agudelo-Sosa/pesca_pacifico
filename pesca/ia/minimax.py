"""Minimax con decisiones aleatorias (expectiminimax), resuelto HASTA EL FINAL de la partida.

Es genérico: sirve para el juego base y las variantes porque solo usa esta interfaz de `juego`:
    es_terminal(s) · utilidad(s) · juega_max(s) · acciones(s) · resultados(s, a)
No hay corte por profundidad ni función de evaluación. Las probabilidades son `Fraction` exactas.
"""
import time  # medir el tiempo de búsqueda
from fractions import Fraction  # aritmética exacta


class Decision:
    """Todo lo que la vista necesita mostrar de una decisión del PNJ."""

    def __init__(self, accion, valor, valores, empatadas, es_max, nodos, aciertos_cache, tiempo, tam_arbol):
        self.accion = accion  # acción elegida
        self.valor = valor  # valor del nodo (MAX o MIN) = valor de la acción elegida
        self.valores = valores  # lista de (acción, valor) de cada acción posible
        self.empatadas = empatadas  # acciones con el mejor valor (si hay más de una, hubo desempate)
        self.es_max = es_max  # True si el nodo era MAX (juega el PNJ)
        self.nodos = nodos  # diccionario: nodos recorridos por tipo
        self.aciertos_cache = aciertos_cache  # veces que se reutilizó un estado ya resuelto
        self.tiempo = tiempo  # segundos de búsqueda
        self.tam_arbol = tam_arbol  # nodos del árbol completo equivalente (sin caché)
        self.nodos_total = sum(nodos.values())  # MAX + MIN + AZAR + terminales


def desempate_puntos_esperados(juego, s, candidatas):
    """Desempate documentado: la acción con más puntos esperados en el turno; si siguen igual, la primera."""
    return max(candidatas, key=lambda a: juego.puntos_esperados(s, a))  # max devuelve la primera en empate


class Minimax:
    def __init__(self, juego, usar_cache=True):
        self.juego = juego  # el juego (reglas) que se resuelve
        self.usar_cache = usar_cache  # tabla de transposición: estado -> (valor, tamaño del subárbol)
        self.cache = {}  # valores ya calculados (exactos)
        self.reiniciar_estadisticas()  # contadores en cero

    def reiniciar_estadisticas(self):
        self.nodos = {"MAX": 0, "MIN": 0, "AZAR": 0, "TERMINAL": 0}  # nodos recorridos por tipo
        self.aciertos_cache = 0  # reutilizaciones de la caché

    def limpiar_cache(self):
        self.cache.clear()  # olvidar todo lo calculado

    # ------------------------------------------------------------------ recursión principal
    def _evaluar(self, s):
        """Valor del estado s (desde el PNJ) y tamaño de su subárbol completo."""
        j = self.juego  # atajo
        if j.es_terminal(s):  # fin de la partida
            self.nodos["TERMINAL"] += 1  # contar nodo hoja
            return Fraction(j.utilidad(s)), 1  # +1, 0 o -1
        if self.usar_cache and s in self.cache:  # estado ya resuelto
            self.aciertos_cache += 1  # no se vuelve a expandir
            return self.cache[s]  # valor guardado
        es_max = j.juega_max(s)  # ¿MAX (PNJ) o MIN (persona)?
        self.nodos["MAX" if es_max else "MIN"] += 1  # contar nodo
        mejor, tam = None, 1  # mejor valor y tamaño (cuenta este nodo)
        for a in j.acciones(s):  # cada acción legal es un hijo AZAR
            q, t = self._evaluar_accion(s, a)  # valor esperado de la acción
            tam += t  # sumar tamaño del subárbol
            if mejor is None or (q > mejor if es_max else q < mejor):  # MAX toma el mayor, MIN el menor
                mejor = q  # nuevo mejor valor
        if self.usar_cache:  # guardar para reutilizar
            self.cache[s] = (mejor, tam)  # memoización exacta
        return mejor, tam  # valor del nodo

    def _evaluar_accion(self, s, a):
        """Nodo de AZAR: suma de P(resultado) * V(estado hijo)."""
        resultados = self.juego.resultados(s, a)  # [(probabilidad, estado)]
        hay_azar = len(resultados) > 1  # sin dado no hay nodo de azar
        if hay_azar:  # contar el nodo de azar
            self.nodos["AZAR"] += 1  # solo si hay varios resultados
        q, tam = Fraction(0), 1 if hay_azar else 0  # acumuladores
        for p, hijo in resultados:  # cada resultado posible del dado
            v, t = self._evaluar(hijo)  # valor del hijo
            q += p * v  # esperanza: probabilidad * valor
            tam += t  # tamaño del subárbol
        return q, tam  # valor esperado de la acción

    # ------------------------------------------------------------------ API pública
    def valor(self, s):
        return self._evaluar(s)[0]  # valor del estado s para el PNJ

    def decidir(self, s, desempate=desempate_puntos_esperados, limpiar_cache=False):
        """Evalúa cada acción de s y elige la mejor (mayor si juega el PNJ, menor si juega la persona)."""
        if limpiar_cache:  # para medir la búsqueda completa desde cero
            self.limpiar_cache()  # vaciar caché
        self.reiniciar_estadisticas()  # contadores en cero
        t0 = time.perf_counter()  # inicio del cronómetro
        es_max = self.juego.juega_max(s)  # tipo del nodo raíz
        self.nodos["MAX" if es_max else "MIN"] += 1  # contar la raíz
        valores, tam = [], 1  # valores por acción y tamaño total
        for a in self.juego.acciones(s):  # cada acción posible
            q, t = self._evaluar_accion(s, a)  # su valor esperado
            valores.append((a, q))  # guardar
            tam += t  # sumar tamaño
        elegir = max if es_max else min  # MAX o MIN
        mejor = elegir(q for _, q in valores)  # mejor valor
        empatadas = [a for a, q in valores if q == mejor]  # acciones con ese valor (comparación exacta)
        accion = empatadas[0] if len(empatadas) == 1 else desempate(self.juego, s, empatadas)  # desempate
        return Decision(accion, mejor, valores, empatadas, es_max, dict(self.nodos),
                        self.aciertos_cache, time.perf_counter() - t0, tam)  # paquete completo
