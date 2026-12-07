"""Controlador: orquesta la partida entre Juego (modelo), Minimax (IA) y VistaTk (vista)."""
import threading  # el PNJ piensa en un hilo para no congelar la ventana

from ..modelo import Juego, Dados, PERSONA, PNJ, VARIANTES, nombre_accion  # modelo
from ..ia import Minimax  # algoritmo del PNJ


class Controlador:
    def __init__(self, vista):
        self.vista = vista  # la vista (solo se usan sus métodos públicos)
        vista.conectar(self)  # la vista nos avisa de los clics
        self.juego = self.mm = self.dados = self.estado = None  # se crean en nueva_partida()
        self.acciones = []  # acciones legales mostradas a la persona
        self.turno_persona = False  # ¿se espera una jugada de la persona?
        self.id_partida = 0  # descarta cálculos de partidas anteriores

    # ------------------------------------------------------------------ ciclo de la partida
    def nueva_partida(self):
        clave, semilla_txt, usar_cache = self.vista.leer_configuracion()  # lee la configuración
        try:
            semilla = int(semilla_txt) if semilla_txt else None  # semilla numérica o aleatoria
        except ValueError:  # texto no numérico
            self.vista.mensaje("Semilla inválida", "Escribe un número entero (o déjala vacía).")  # aviso
            return  # no se inicia
        self.id_partida += 1  # invalida hilos antiguos
        self.juego = Juego(clave)  # reglas elegidas
        self.mm = Minimax(self.juego, usar_cache)  # IA para este juego
        self.dados = Dados(semilla)  # dados con semilla
        self.estado = self.juego.estado_inicial()  # empieza la partida
        self.turno_persona = False  # aún no
        self.vista.limpiar()  # pantalla en blanco
        self.vista.log(f"{VARIANTES[clave]} · semilla = {semilla if semilla is not None else 'aleatoria'}")  # cabecera
        self.vista.mostrar_estado(self.estado, clave)  # dibuja el mapa
        self._siguiente()  # empieza el primer turno

    def _siguiente(self):
        if self.juego.es_terminal(self.estado):  # ¿terminó?
            self._fin()  # cerrar partida
        elif self.juego.jugador(self.estado) == PERSONA:  # le toca a la persona
            self._turno_persona()  # pedir jugada
        else:  # le toca al PNJ
            self._turno_pnj()  # que piense

    def _fin(self):
        self.vista.habilitar_acciones(False)  # nada más que jugar
        self.vista.mostrar_acciones([])  # lista vacía
        u = self.juego.utilidad(self.estado)  # +1 PNJ, -1 persona, 0 empate
        p, n = self.estado.puntos[PERSONA], self.estado.puntos[PNJ]  # puntajes finales
        res = "¡Ganó el PNJ!" if u > 0 else "¡Ganaste tú!" if u < 0 else "Empate."  # resultado
        self.vista.log(f"\nFIN: Persona {p} - PNJ {n}. {res}")  # registro
        self.vista.estado_barra(f"Fin de la partida: {res}")  # barra
        self.vista.mensaje("Fin de la partida", f"Persona {p} - PNJ {n}\n{res}")  # ventana

    # ------------------------------------------------------------------ turno de la persona
    def _turno_persona(self):
        self.acciones = self.juego.acciones(self.estado)  # acciones legales
        textos = [f"{nombre_accion(a):<34} E[pts]={float(self.juego.puntos_esperados(self.estado, a)):.2f}"
                  for a in self.acciones]  # texto con puntos esperados
        self.vista.mostrar_acciones(textos)  # llenar la lista
        self.vista.habilitar_acciones(True)  # permitir jugar
        self.turno_persona = True  # esperamos su clic
        self.vista.estado_barra("Tu turno: elige una acción (navegar + pescar) y pulsa «Jugar acción».")  # ayuda

    def jugar_indice(self, i):
        if not self.turno_persona or i >= len(self.acciones):  # ignorar clics fuera de turno
            return  # nada
        self.turno_persona = False  # ya jugó
        self.vista.habilitar_acciones(False)  # bloquear mientras se resuelve
        self._aplicar(self.acciones[i])  # ejecutar la acción elegida

    def _aplicar(self, accion):
        self.estado, evento = self.juego.ejecutar(self.estado, accion, self.dados)  # dados reales
        self.vista.mostrar_evento(evento)  # describe el turno
        self.vista.mostrar_estado(self.estado, self.juego.variante)  # redibuja
        self._siguiente()  # siguiente turno

    # ------------------------------------------------------------------ turno del PNJ y pistas
    def _pensar(self, estado, al_terminar):
        """Ejecuta minimax en un hilo y llama a `al_terminar(decision)` en el hilo de la ventana."""
        partida, mm, caja = self.id_partida, self.mm, {}  # contexto del cálculo

        def trabajo():
            caja["d"] = mm.decidir(estado, limpiar_cache=True)  # búsqueda completa desde cero

        hilo = threading.Thread(target=trabajo, daemon=True)  # hilo de trabajo
        hilo.start()  # arranca

        def esperar():
            if partida != self.id_partida:  # se empezó otra partida: descartar
                return  # nada
            if "d" in caja:  # ya terminó
                al_terminar(caja["d"])  # usar el resultado
            else:  # sigue calculando
                self.vista.despues(80, esperar)  # volver a mirar luego

        self.vista.despues(80, esperar)  # primera revisión

    def _turno_pnj(self):
        self.vista.habilitar_acciones(False)  # la persona espera
        self.vista.estado_barra("El PNJ está calculando minimax hasta el final de la partida…")  # aviso
        self._pensar(self.estado, self._pnj_decidio)  # a pensar

    def _pnj_decidio(self, decision):
        self.vista.mostrar_decision(decision, f"Turno {self.estado.turno + 1} — decisión del PNJ")  # muestra análisis
        self._aplicar(decision.accion)  # juega la acción elegida

    def pedir_pista(self):
        if not self.turno_persona:  # solo en el turno de la persona
            return  # nada
        self.turno_persona = False  # evita jugar mientras se calcula
        self.vista.habilitar_acciones(False)  # bloquear
        self.vista.estado_barra("Calculando la pista (minimax)…")  # aviso

        def mostrar(decision):
            self.vista.mostrar_decision(decision, "PISTA para ti (tú minimizas el valor del PNJ)")  # análisis
            self._turno_persona()  # devolver el control

        self._pensar(self.estado, mostrar)  # calcular
