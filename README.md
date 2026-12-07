# 🎣 Pesca en el Pacífico — Minimax con decisiones aleatorias

Persona vs PNJ. El PNJ usa **minimax con nodos de azar** hasta el final de la partida (6 turnos), sin corte por
profundidad ni función de evaluación, con probabilidades exactas (`fractions.Fraction`).
Implementa el **juego base** y la **variante B (mal tiempo)**. Solo usa la biblioteca estándar de Python.

## Ejecutar
Requiere Python 3.8+ con Tkinter (Ubuntu/Debian: `sudo apt install python3-tk`).

```bash
python main.py                                  # juego con interfaz gráfica
python run_experimentos.py                      # experimentos 1-4 → resultados/resultados.md
python run_arbol.py --variante B --semilla 3    # árbol de los 2 últimos turnos de una partida
python -m unittest discover -s tests            # pruebas
```
En la ventana: elige juego, semilla (repite la partida) y *Nueva partida*. Escoge una acción (navegar + pescar es
una decisión) y pulsa *Jugar acción*. *Pista* muestra el valor minimax de tus acciones (tú quieres el menor).
En cada turno del PNJ se ven: valor de cada acción, la elegida, nodos recorridos, tiempo y desempate.

## Estructura (MVC + IA aparte)
```
main.py · run_experimentos.py · run_arbol.py · tests/test_juego.py
pesca/
├── modelo/        constantes.py  estado.py  juego.py      ← reglas, estado, dados (no conoce IA ni vista)
├── ia/            minimax.py  politicas.py                ← algoritmo y PNJ voraz/azar
├── vista/         vista_tk.py  textos.py                  ← Tkinter pasivo
├── controlador/   controlador.py                          ← une todo y maneja los turnos
└── experimentos/  experimentos.py  reporte.py             ← simulador, experimentos 1-4, tablas
```

## Lo que hay que entender (≈ 250 líneas)
1. **`Estado`** (clase con `__eq__` y `__hash__` por contenido): `turno, pos, peces, puntos, red`. Dos estados con los mismos datos son iguales y comparten hash, por eso la caché reconoce repetidos. Turno par = persona (MIN), impar = PNJ (MAX).
2. **`Accion`** (misma idea: `__eq__` y `__hash__`) = `(destino, forma)` con forma `sin pesca | anzuelo | red`. Pescar es obligatorio si hay peces.
3. **`Juego.resolver(estado, acción, dado, dado_tormenta)`**: UNA regla determinista usada por:
   - `ejecutar` → con dados reales (partida de verdad);
   - `resultados` → con todas las caras → `[(probabilidad exacta, estado)]` = **nodo de azar**.
4. **`Minimax._evaluar`**: terminal → +1/0/−1; MAX toma el mayor, MIN el menor; cada acción vale `Σ P(r)·V(s')`.
5. **Variante B:** al pescar en Arrecife o Mar abierto se lanza un d4 extra; con 1: se suma lo capturado, se resta 1 punto
   (mínimo 0) y la lancha vuelve al puerto.
6. **Caché exacta** (`estado → valor`): no aproxima nada, solo evita recalcular; se puede apagar en la ventana.
7. **Desempate:** entre acciones de igual valor, la de más puntos esperados en el turno; luego la primera de la lista.

## Resultados (semilla 2026; detalle en `resultados/resultados.md`)
| Juego | Valor inicial | Mejor 1.ª jugada | PNJ en Arrecife+Mar por partida | Árbol completo |
|---|---|---|---|---|
| Base | −17/144 ≈ −0.118 | Bahía + anzuelo | 1.78 | 0.66 M nodos |
| B | −4999/55296 ≈ −0.090 | Bahía + anzuelo | 0.99 | 1.76 M nodos |

Ventaja de la persona en ambos (mueve primero). En B el PNJ visita Arrecife y Mar abierto casi la mitad que en el juego base.

## Para el informe
Árbol a mano: `resultados/arbol_ultimos_2_turnos_B.txt` (ejemplo) o genera otro con `run_arbol.py`.
El ejemplo 4.1 del enunciado está como prueba automática (valores 5/6, 0 y 1/2).
