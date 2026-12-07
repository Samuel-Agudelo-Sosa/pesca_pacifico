# Resultados (semilla 2026)

## Juego base

### Experimento 1: valor del estado inicial

**Valor del estado inicial V = -17/144 ≈ -0.1181** → ventaja: **Persona**.

| Primera acción de la persona | Valor (desde el PNJ) |
|---|---|
| Puerto (sin pesca) | 1021/1728 ≈ 0.5909 |
| Manglar + anzuelo | 109/2592 ≈ 0.0421 |
| Manglar + red | 205/864 ≈ 0.2373 |
| Bahía + anzuelo ← | -17/144 ≈ -0.1181 |
| Bahía + red | 41/5184 ≈ 0.0079 |

La persona minimiza: le conviene **Bahía + anzuelo** (←). Árbol completo: 662,407 nodos; búsqueda con caché: 79,387 nodos en 0.43 s.

### Experimento 2: minimax vs minimax

10,000 partidas: PNJ gana 4289, empates 105, persona gana 5606.

Promedio = **-0.1317** ± 0.0099 (error estándar); valor teórico V = -0.1181; diferencia = -1.38 errores estándar → ✔ consistente.

### Experimento 3: PNJ vs personas simuladas

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---|---|---|---|
| minimax | azar | 730 | 56 | 214 | +0.516 |
| minimax | voraz | 516 | 21 | 463 | +0.053 |
| voraz | azar | 642 | 105 | 253 | +0.389 |
| voraz | voraz | 372 | 47 | 581 | -0.209 |
| azar | azar | 378 | 167 | 455 | -0.077 |
| azar | voraz | 182 | 85 | 733 | -0.551 |

(1,000 partidas por combinación; victorias/derrotas vistas desde el PNJ.)

### Uso de zonas (minimax vs minimax)

Visitas del PNJ por partida: Manglar 0.070, Bahía 1.154, Arrecife 1.562, Mar abierto 0.214. **Arrecife + Mar abierto: 1.776**.

_Tiempo total de Juego base: 1.6 s_

## Variante A: carnada

### Experimento 1: valor del estado inicial

**Valor del estado inicial V = -61/576 ≈ -0.1059** → ventaja: **Persona**.

| Primera acción de la persona | Valor (desde el PNJ) |
|---|---|
| Puerto (sin pesca) | 2/3 ≈ 0.6667 |
| Manglar + anzuelo | 433/7776 ≈ 0.0557 |
| Manglar + anzuelo con carnada | 91/864 ≈ 0.1053 |
| Manglar + red | 1285/5184 ≈ 0.2479 |
| Bahía + anzuelo ← | -61/576 ≈ -0.1059 |
| Bahía + anzuelo con carnada | -415/5184 ≈ -0.0801 |
| Bahía + red | 19/864 ≈ 0.0220 |

La persona minimiza: le conviene **Bahía + anzuelo** (←). Árbol completo: 4,422,227 nodos; búsqueda con caché: 375,511 nodos en 2.13 s.

### Experimento 2: minimax vs minimax

10,000 partidas: PNJ gana 4425, empates 205, persona gana 5370.

Promedio = **-0.0945** ± 0.0099 (error estándar); valor teórico V = -0.1059; diferencia = +1.16 errores estándar → ✔ consistente.

### Experimento 3: PNJ vs personas simuladas

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---|---|---|---|
| minimax | azar | 728 | 42 | 230 | +0.498 |
| minimax | voraz | 444 | 17 | 539 | -0.095 |
| voraz | azar | 662 | 85 | 253 | +0.409 |
| voraz | voraz | 278 | 68 | 654 | -0.376 |
| azar | azar | 389 | 120 | 491 | -0.102 |
| azar | voraz | 176 | 77 | 747 | -0.571 |

(1,000 partidas por combinación; victorias/derrotas vistas desde el PNJ.)

### Uso de zonas (minimax vs minimax)

Visitas del PNJ por partida: Manglar 0.714, Bahía 0.483, Arrecife 1.616, Mar abierto 0.186. **Arrecife + Mar abierto: 1.802**.

Carnada usada por el PNJ: 0.808 por partida (máx. 1). Dónde y cuándo:

| Zona | Turno propio (1-3) | % de partidas |
|---|---|---|
| Arrecife | 2 | 62.6% |
| Arrecife | 3 | 10.6% |
| Bahía | 3 | 5.7% |
| Manglar | 3 | 1.9% |

_Tiempo total de Variante A: carnada: 3.7 s_

## Variante B: mal tiempo

### Experimento 1: valor del estado inicial

**Valor del estado inicial V = -4999/55296 ≈ -0.0904** → ventaja: **Persona**.

| Primera acción de la persona | Valor (desde el PNJ) |
|---|---|
| Puerto (sin pesca) | 475/1024 ≈ 0.4639 |
| Manglar + anzuelo | 2251/20736 ≈ 0.1086 |
| Manglar + red | 1963/6912 ≈ 0.2840 |
| Bahía + anzuelo ← | -4999/55296 ≈ -0.0904 |
| Bahía + red | 1097/49152 ≈ 0.0223 |

La persona minimiza: le conviene **Bahía + anzuelo** (←). Árbol completo: 1,762,443 nodos; búsqueda con caché: 204,881 nodos en 1.53 s.

### Experimento 2: minimax vs minimax

10,000 partidas: PNJ gana 4183, empates 657, persona gana 5160.

Promedio = **-0.0977** ± 0.0096 (error estándar); valor teórico V = -0.0904; diferencia = -0.76 errores estándar → ✔ consistente.

### Experimento 3: PNJ vs personas simuladas

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---|---|---|---|
| minimax | azar | 694 | 78 | 228 | +0.466 |
| minimax | voraz | 451 | 105 | 444 | +0.007 |
| voraz | azar | 643 | 110 | 247 | +0.396 |
| voraz | voraz | 383 | 99 | 518 | -0.135 |
| azar | azar | 403 | 142 | 455 | -0.052 |
| azar | voraz | 207 | 85 | 708 | -0.501 |

(1,000 partidas por combinación; victorias/derrotas vistas desde el PNJ.)

### Uso de zonas (minimax vs minimax)

Visitas del PNJ por partida: Manglar 0.068, Bahía 1.938, Arrecife 0.878, Mar abierto 0.116. **Arrecife + Mar abierto: 0.994**.

Tormentas por partida: PNJ 0.252, persona 0.347.

_Tiempo total de Variante B: mal tiempo: 3.3 s_

## Experimento 4: comparación entre juegos

| Juego | Valor inicial | Mejor 1.ª jugada de la persona | Visitas PNJ a Arrecife+Mar por partida |
|---|---|---|---|
| base | -17/144 ≈ -0.1181 | Bahía + anzuelo | 1.776 |
| A | -61/576 ≈ -0.1059 | Bahía + anzuelo | 1.802 |
| B | -4999/55296 ≈ -0.0904 | Bahía + anzuelo | 0.994 |
