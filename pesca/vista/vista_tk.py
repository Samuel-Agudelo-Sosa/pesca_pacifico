"""Ventana Tkinter. No contiene reglas ni IA: recibe datos del controlador y los dibuja."""
import tkinter as tk  # widgets base
from tkinter import ttk, messagebox, scrolledtext  # widgets con estilo, diálogos y texto con scroll

from ..modelo import (NOMBRES, VECINOS, PUNTOS_POR_PEZ, PECES_INICIALES, PERSONA, PNJ,
                      VARIANTES, TURNOS_TOTALES, NOMBRES_JUGADOR)  # datos del mapa para dibujar
from .textos import texto_evento, texto_decision  # formato de mensajes

COLOR_PERSONA, COLOR_PNJ = "#1f77b4", "#d62728"  # azul = persona, rojo = PNJ
CENTROS = {0: (80, 175), 1: (265, 75), 2: (265, 275), 3: (455, 175), 4: (630, 175)}  # posición de cada zona
FONDOS = {0: "#d9f2d9", 1: "#dff0e0", 2: "#dbe9fb", 3: "#e3e0f7", 4: "#d6e6f5"}  # color de fondo por zona


class VistaTk(tk.Tk):
    def __init__(self):
        super().__init__()  # crea la ventana principal
        self.title("Pesca en el Pacífico — Minimax con decisiones aleatorias")  # título
        self.geometry("1020x800")  # tamaño inicial
        self.controlador = None  # se asigna con conectar()
        self._claves = list(VARIANTES)  # ['base', 'A', 'B']
        self._crear_widgets()  # construir la interfaz

    def conectar(self, controlador):
        self.controlador = controlador  # a quién avisar de los clics

    # ------------------------------------------------------------------ construcción
    def _crear_widgets(self):
        sup = ttk.Frame(self, padding=6)  # barra superior de configuración
        sup.pack(fill="x")  # ocupa todo el ancho
        ttk.Label(sup, text="Juego:").pack(side="left")  # etiqueta
        self.var_modo = tk.StringVar(value=VARIANTES["base"])  # modo elegido
        ttk.Combobox(sup, textvariable=self.var_modo, values=list(VARIANTES.values()),
                     state="readonly", width=24).pack(side="left", padx=4)  # selector de juego
        ttk.Label(sup, text="Semilla:").pack(side="left", padx=(10, 0))  # etiqueta
        self.var_semilla = tk.StringVar(value="2026")  # semilla de los dados
        ttk.Entry(sup, textvariable=self.var_semilla, width=8).pack(side="left", padx=4)  # campo de semilla
        self.var_cache = tk.BooleanVar(value=True)  # usar caché en minimax
        ttk.Checkbutton(sup, text="Caché (rápido)", variable=self.var_cache).pack(side="left", padx=10)  # casilla
        ttk.Button(sup, text="Nueva partida", command=lambda: self.controlador.nueva_partida()).pack(side="left")  # botón

        medio = ttk.Frame(self, padding=6)  # zona del mapa y las acciones
        medio.pack(fill="x")  # ancho completo
        self.canvas = tk.Canvas(medio, width=710, height=350, bg="white", highlightthickness=1,
                                highlightbackground="#999")  # mapa
        self.canvas.pack(side="left")  # a la izquierda
        der = ttk.LabelFrame(medio, text="Tus acciones", padding=6)  # panel de acciones
        der.pack(side="left", fill="both", expand=True, padx=(8, 0))  # a la derecha
        self.lista = tk.Listbox(der, height=11, exportselection=False, font=("Consolas", 10))  # acciones legales
        self.lista.pack(fill="both", expand=True)  # llena el panel
        self.lista.bind("<Double-Button-1>", lambda e: self._jugar())  # doble clic = jugar
        self.btn_jugar = ttk.Button(der, text="Jugar acción", command=self._jugar)  # confirmar
        self.btn_jugar.pack(fill="x", pady=(6, 2))  # botón jugar
        self.btn_pista = ttk.Button(der, text="Pista (valor minimax)", command=lambda: self.controlador.pedir_pista())  # ayuda
        self.btn_pista.pack(fill="x")  # botón pista

        self.var_marcador = tk.StringVar()  # texto del marcador
        ttk.Label(self, textvariable=self.var_marcador, font=("Consolas", 11, "bold"), padding=(8, 0)).pack(fill="x")  # marcador

        inf = ttk.Frame(self, padding=6)  # registro y análisis
        inf.pack(fill="both", expand=True)  # ocupa el resto
        izq = ttk.LabelFrame(inf, text="Registro de la partida", padding=4)  # marco izquierdo
        izq.pack(side="left", fill="both", expand=True)  # ocupa la mitad
        self.txt_log = scrolledtext.ScrolledText(izq, height=14, width=48, state="disabled", font=("Consolas", 9))  # texto
        self.txt_log.pack(fill="both", expand=True)  # llena
        dch = ttk.LabelFrame(inf, text="Análisis del PNJ (minimax)", padding=4)  # marco derecho
        dch.pack(side="left", fill="both", expand=True, padx=(6, 0))  # la otra mitad
        self.txt_ia = scrolledtext.ScrolledText(dch, height=14, width=62, state="disabled", font=("Consolas", 9))  # texto
        self.txt_ia.pack(fill="both", expand=True)  # llena

        self.var_barra = tk.StringVar(value="Listo.")  # barra de estado
        ttk.Label(self, textvariable=self.var_barra, relief="sunken", anchor="w", padding=3).pack(fill="x", side="bottom")  # barra

    def _jugar(self):
        sel = self.lista.curselection()  # fila elegida
        if sel:  # hay selección
            self.controlador.jugar_indice(sel[0])  # avisar al controlador

    # ------------------------------------------------------------------ API que usa el controlador
    def leer_configuracion(self):
        clave = self._claves[list(VARIANTES.values()).index(self.var_modo.get())]  # 'base', 'A' o 'B'
        return clave, self.var_semilla.get().strip(), self.var_cache.get()  # variante, semilla (texto), caché

    def despues(self, ms, funcion):
        self.after(ms, funcion)  # ejecutar en el hilo de Tk dentro de `ms` milisegundos

    def estado_barra(self, texto):
        self.var_barra.set(texto)  # mensaje inferior

    def limpiar(self):
        for caja in (self.txt_log, self.txt_ia):  # ambos cuadros de texto
            caja.configure(state="normal"); caja.delete("1.0", "end"); caja.configure(state="disabled")  # vaciar
        self.lista.configure(state="normal"); self.lista.delete(0, "end")  # sin acciones (debe estar activa para editarse)

    def log(self, texto):
        self._escribir(self.txt_log, texto, borrar=False)  # añade al registro

    def mostrar_analisis(self, texto):
        self._escribir(self.txt_ia, texto, borrar=True)  # reemplaza el análisis

    def _escribir(self, caja, texto, borrar):
        caja.configure(state="normal")  # permitir escribir
        if borrar:  # reemplazar contenido
            caja.delete("1.0", "end")  # vaciar
        caja.insert("end", texto + "\n")  # añadir línea
        caja.see("end")  # bajar al final
        caja.configure(state="disabled")  # solo lectura

    def mostrar_evento(self, evento):
        self.log(texto_evento(evento))  # texto del turno

    def mostrar_decision(self, decision, titulo):
        self.mostrar_analisis(titulo + "\n" + texto_decision(decision))  # análisis con título

    def mostrar_acciones(self, textos):
        self.lista.configure(state="normal")  # un Listbox desactivado no se puede editar
        self.lista.delete(0, "end")  # limpiar
        for t in textos:  # una fila por acción
            self.lista.insert("end", t)  # añadir
        if textos:  # preseleccionar la primera
            self.lista.selection_set(0)  # selección por defecto

    def habilitar_acciones(self, activo):
        estado = "normal" if activo else "disabled"  # estado de widgets
        self.lista.configure(state=estado)  # lista
        self.btn_jugar.configure(state=estado)  # botón jugar
        self.btn_pista.configure(state=estado)  # botón pista

    def mensaje(self, titulo, texto):
        messagebox.showinfo(titulo, texto)  # ventana emergente

    def mostrar_estado(self, s, variante):
        self._dibujar_mapa(s)  # mapa
        quien = "fin" if s.turno >= TURNOS_TOTALES else NOMBRES_JUGADOR[s.turno % 2]  # a quién le toca
        txt = (f"Turno {min(s.turno + 1, TURNOS_TOTALES)}/{TURNOS_TOTALES} ({quien})  |  "
               f"Puntos: Persona {s.puntos[PERSONA]} · PNJ {s.puntos[PNJ]}  |  "
               f"Red: Persona {'sí' if s.red[PERSONA] else 'no'} · PNJ {'sí' if s.red[PNJ] else 'no'}")  # marcador base
        if variante == "A":  # solo en la variante A
            txt += f"  |  Carnada: Persona {s.carnada[PERSONA]} · PNJ {s.carnada[PNJ]}"  # carnadas
        self.var_marcador.set(txt)  # mostrar

    # ------------------------------------------------------------------ dibujo del mapa
    def _dibujar_mapa(self, s):
        c = self.canvas  # atajo
        c.delete("all")  # borrar todo
        for z, vecinos in VECINOS.items():  # aristas del grafo
            for v in vecinos:
                if z < v:  # dibujar cada arista una vez
                    c.create_line(*CENTROS[z], *CENTROS[v], fill="#888", width=2)  # línea entre zonas
        for z, (x, y) in CENTROS.items():  # una caja por zona
            agotada = z > 0 and s.peces[z] == 0  # sin peces
            c.create_rectangle(x - 68, y - 42, x + 68, y + 42, fill="#eeeeee" if agotada else FONDOS[z], outline="#333", width=2)  # caja
            c.create_text(x, y - 28, text=NOMBRES[z], font=("Arial", 10, "bold"))  # nombre
            if z == 0:  # puerto
                c.create_text(x, y - 8, text="salida · sin pesca", font=("Arial", 8))  # nota
            else:  # zona de pesca
                c.create_text(x, y - 10, text=f"{PUNTOS_POR_PEZ[z]} pto/pez", font=("Arial", 8))  # valor del pez
                c.create_text(x, y + 6, text="●" * s.peces[z] + "○" * (PECES_INICIALES[z] - s.peces[z]), font=("Arial", 10), fill="#0a5")  # peces
        for j, color in ((PERSONA, COLOR_PERSONA), (PNJ, COLOR_PNJ)):  # las dos lanchas
            x, y = CENTROS[s.pos[j]]  # su zona
            dx = -30 if j == PERSONA else 30  # separarlas si comparten zona
            c.create_oval(x + dx - 13, y + 22 - 13, x + dx + 13, y + 22 + 13, fill=color, outline="white", width=2)  # lancha
            c.create_text(x + dx, y + 22, text="P" if j == PERSONA else "N", fill="white", font=("Arial", 10, "bold"))  # inicial
        c.create_text(8, 338, anchor="w", text="● pez disponible   ○ pez capturado   P = persona (azul)   N = PNJ (rojo)", font=("Arial", 8))  # leyenda
