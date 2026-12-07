# 🎣 Pesca en el Pacífico — Minimax con decisiones aleatorias

Proyecto de *Introducción a la Inteligencia Artificial* (Univ. del Valle). Una persona juega contra un PNJ que
decide con **minimax con nodos de azar** (expectiminimax), buscando **hasta el final de la partida** (6 turnos),
sin corte por profundidad ni función de evaluación y con **probabilidades exactas** (`fractions.Fraction`).

Incluye el **juego base** y **las dos variantes** (A: carnada, B: mal tiempo), interfaz **Tkinter**,
arquitectura **Modelo-Vista-Controlador**, experimentos 1-4 y pruebas unitarias. Solo usa la biblioteca estándar.

---

## 1. Cómo ejecutarlo

Requiere Python 3.8+ con Tkinter (en Windows/macOS ya viene; en Ubuntu/Debian: `sudo apt install python3-tk`).

```bash
python main.py                       # juego con interfaz gráfica
python run_experimentos.py           # experimentos 1-4 (≈10 s) → resultados/resultados.md
python run_experimentos.py --partidas2 20000 --partidas3 2000 --semilla 7 --variantes base A
python run_arbol.py --variante B --semilla 5   # árbol de los 2 últimos turnos de una partida real
python -m unittest discover -s tests -t .      # pruebas (ejemplo 4.1 del enunciado, tablas, tormenta...)
```

**En la ventana:** elige juego (base / A / B), semilla (repite la partida) y si usar caché; pulsa *Nueva partida*.
Escoge una acción (navegar + pescar es **una** decisión; doble clic o *Jugar acción*). *Pista* te muestra el
valor minimax de cada una de tus acciones (tú quieres el **menor** valor, porque el valor se mide desde el PNJ).
En cada turno del PNJ el panel derecho muestra: valor de cada acción, la elegida, nodos recorridos por tipo,
reutilizaciones de caché, tamaño del árbol completo equivalente y tiempo.

---

## 2. Arquitectura (MVC + IA desacoplada)

```
                 ┌──────────────┐   clics / config   ┌─────────────────┐
   usuario ────▶ │    VISTA     │ ─────────────────▶ │   CONTROLADOR   │
                 │ vista_tk.py  │ ◀───────────────── │ controlador.py  │
                 │ textos.py    │   dibuja / textos  └───┬─────────┬───┘
                 └──────────────┘                        │         │
                                         reglas y dados  ▼         ▼  decidir(estado)
                                                  ┌──────────┐  ┌───────────┐
                                                  │  MODELO  │  │    IA     │
                                                  │ Juego    │◀─│ Minimax   │  (la IA solo usa la
                                                  │ Estado.. │  │ Políticas │   interfaz del juego)
                                                  └──────────┘  └───────────┘
```

| Capa | Archivos | Responsabilidad | NO sabe nada de |
|---|---|---|---|
| **Modelo** | `pesca/modelo/` | Reglas, estado inmutable, dados con semilla | IA, vista, controlador |
| **IA** | `pesca/ia/` | Minimax MAX/MIN/AZAR, políticas voraz y azar | Tkinter, detalles de las reglas |
| **Vista** | `pesca/vista/` | Dibujar mapa, listas y textos; avisar clics | Reglas e IA |
| **Controlador** | `pesca/controlador/` | Orquesta turnos, hilo del PNJ, fin de partida | Cómo se dibuja (solo usa métodos públicos de la vista) |
| **Experimentos** | `pesca/experimentos/` | Simulador, experimentos 1-4, reporte, árbol | Tkinter |

```
pesca_pacifico/
├── main.py                  # arranca la GUI
├── run_experimentos.py      # experimentos 1-4
├── run_arbol.py             # árbol de los 2 últimos turnos
├── tests/test_juego.py      # pruebas unitarias
├── resultados/              # reporte generado y árbol de ejemplo
└── pesca/
    ├── modelo/   constantes.py · estado.py · dados.py · juego.py
    ├── ia/       minimax.py · politicas.py
    ├── vista/    vista_tk.py · textos.py
    ├── controlador/ controlador.py
    └── experimentos/ simulador.py · experimentos.py · reporte.py · arbol.py
```

### Ideas clave (para la sustentación)

1. **Estado** (`Estado`, tupla nombrada inmutable y *hashable*): `turno, pos, peces, puntos, red, carnada`.
   Los pares van indexados por jugador (0 = persona, 1 = PNJ). Turno par → juega la persona (nodo **MIN**);
   impar → juega el PNJ (nodo **MAX**). Al ser hashable sirve de clave de la caché.
2. **Acción** = `(destino, forma)`; forma ∈ `sin pesca | anzuelo | anzuelo con carnada | red`.
   Navegar + pescar es una decisión. Si hay peces en el destino pescar es obligatorio; en el puerto o sin peces solo se navega.
3. **Una única regla para partida y árbol:** `Juego.resolver(estado, acción, dado, dado_tormenta)` es determinista.
   - `ejecutar` la llama con **dados reales** (`Dados(semilla)`) → partida de verdad.
   - `resultados` la llama con **todas las caras** y agrupa resultados que dejan el mismo estado,
     devolviendo `[(probabilidad exacta, estado)]` → **nodo de azar** de la IA.
   Así el juego y el árbol de búsqueda no pueden contradecirse, y la IA nunca lanza dados.
4. **Minimax** (`ia/minimax.py`): `V(s)` = utilidad (+1/0/−1 desde el PNJ) si terminó; MAX toma el mayor valor de sus
   acciones; MIN el menor; el valor de cada acción es `Σ P(r)·V(s')` (nodo AZAR). Es el **mismo código** para base, A y B:
   solo cambian las reglas del `Juego`.
5. **Variantes** (solo cambian `Juego`): A añade `carnada_inicial = 1` y la acción `anzuelo con carnada`
   (umbral −1, se gasta siempre); B añade el segundo dado d4 de tormenta en Arrecife/Mar abierto (suma antes de restar,
   mínimo 0, arrastra al puerto). Las tablas del enunciado están verificadas en `tests/`.
6. **Caché (tabla de transposición):** guarda `estado → valor`. Es **exacta** (no recorta ni aproxima nada); solo evita
   recalcular estados repetidos. Se puede desactivar en la GUI para ver el árbol completo sin reutilizar. Con ella el
   árbol de ~0.7 M (base), ~4.4 M (A) y ~1.8 M (B) nodos se resuelve en 0.4–2 s.
7. **Desempate documentado:** entre acciones de igual valor exacto, el PNJ elige la de **más puntos esperados en ese
   turno**; si aún empatan, la primera de la lista (orden: quedarse, vecinos; anzuelo, carnada, red).
   Los empates son frecuentes al final de la partida (p. ej. cuando todo vale +1).
8. **Hilo de trabajo:** el PNJ piensa en un `threading.Thread` y el controlador revisa el resultado con `after()`,
   así la ventana no se congela (en la variante A sin caché el primer cálculo toma unos segundos).

### Cumplimiento de requisitos

| Requisito | Dónde |
|---|---|
| Partida persona vs PNJ, solo acciones legales, elegir juego | `controlador.py`, `Juego.acciones` |
| Mostrar estado, acción y dado en cada turno | `vista_tk.py`, `textos.texto_evento` |
| Valor de cada acción, elegida, nodos, tiempo, desempate | `textos.texto_decision`, `Decision` |
| Semilla configurable | campo *Semilla* → `Dados(semilla)` |
| Sin librerías de juegos; probabilidades exactas; sin corte ni evaluación | `ia/minimax.py` (`Fraction`) |
| Lógica / IA / interfaz separadas; mismo minimax para todos | paquetes `modelo`, `ia`, `vista` |
| Experimentos 1-4 en juego base y variantes | `run_experimentos.py` |
| Árbol de 2 últimos turnos de una partida real | `run_arbol.py` |

> El enunciado dice a la vez «una de las dos variantes» y «(implementar las dos)»; aquí están **ambas** implementadas.

---

## 3. Experimentos

`python run_experimentos.py` genera `resultados/resultados.md` con todo (semilla 2026, 10 000 partidas en el exp. 2 y
1 000 por combinación en el exp. 3). Resumen de esa corrida:

| Juego | Valor inicial V | Mejor 1.ª jugada de la persona | Visitas PNJ a Arrecife + Mar / partida |
|---|---|---|---|
| Base | −17/144 ≈ −0.1181 | Bahía + anzuelo | 1.776 |
| A: carnada | −61/576 ≈ −0.1059 | Bahía + anzuelo | 1.802 |
| B: mal tiempo | −4999/55296 ≈ −0.0904 | Bahía + anzuelo | 0.994 |

- **Exp. 1:** en los tres juegos V < 0 ⇒ ventaja para la **persona** (mueve primero). Quedarse en el puerto es la peor primera jugada (valor ≈ +0.59 en base).
- **Exp. 2:** promedio minimax vs minimax = −0.1317 ± 0.0099 (base), −0.0945 (A), −0.0977 (B); todos a menos de 1.4 errores estándar del valor teórico.
- **Exp. 3** (promedio del PNJ, base): minimax +0.516 vs azar y +0.053 vs voraz; voraz +0.389 / −0.209; azar −0.077 / −0.551.
  Minimax es el mejor PNJ en todas las parejas; contra la persona voraz su ventaja es pequeña porque minimax asume un
  rival óptimo y parte desfavorecido por jugar segundo.
- **Exp. 4:** en A el PNJ usa la carnada en ≈ 0.81 partidas, sobre todo en el **Arrecife en su 2.º turno** (62.6 %); en B visita
  el Arrecife y Mar abierto casi la mitad que en base (0.99 vs 1.78) y prefiere la Bahía (sin tormenta).

*(Los números exactos de cada ejecución están en `resultados/resultados.md`; con la misma semilla se reproducen idénticos.)*

## 4. Para el informe y la sustentación

- **Árbol a mano de los dos últimos turnos:** `python run_arbol.py --variante base --semilla 3` imprime cada nodo
  MIN/MAX/AZAR con probabilidades y valores exactos (ejemplo en `resultados/`). Elige un subárbol pequeño y verifícalo a mano.
- **Ejemplo 4.1 del enunciado** está como prueba automática (`test_ejemplo_4_1_del_enunciado`): valores 5/6, 0 y 1/2.
- **Explicar una decisión del PNJ:** en la GUI, copia el panel «Análisis del PNJ» y razona por qué la acción de mayor
  *probabilidad de ganar* puede no ser la de más puntos esperados (idea central de minimax del ejemplo 4.1).
