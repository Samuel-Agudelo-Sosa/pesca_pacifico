"""Convierte los datos de los experimentos en tablas Markdown (para consola e informe)."""
from ..modelo import NOMBRES, ARRECIFE, MAR, PERSONA, PNJ, nombre_accion  # nombres legibles


def frac(q):
    """Fracción exacta con su valor decimal."""
    return f"{q} ≈ {float(q):.4f}"  # p. ej. '-17/144 ≈ -0.1181'


def tabla(encabezados, filas):
    """Tabla Markdown simple."""
    out = ["| " + " | ".join(encabezados) + " |", "|" + "|".join("---" for _ in encabezados) + "|"]  # cabecera
    out += ["| " + " | ".join(str(c) for c in f) + " |" for f in filas]  # filas
    return "\n".join(out)  # texto final


def seccion_exp1(dec):
    """Experimento 1: valor inicial y primera acción de la persona."""
    filas = [(nombre_accion(a) + (" ←" if a == dec.accion else ""), frac(q)) for a, q in dec.valores]  # una por acción
    ventaja = "PNJ" if dec.valor > 0 else "Persona" if dec.valor < 0 else "nadie (empate)"  # quién gana en promedio
    return (f"**Valor del estado inicial V = {frac(dec.valor)}** → ventaja: **{ventaja}**.\n\n"
            + tabla(["Primera acción de la persona", "Valor (desde el PNJ)"], filas)
            + f"\n\nLa persona minimiza: le conviene **{nombre_accion(dec.accion)}** (←). "
            f"Árbol completo: {dec.tam_arbol:,} nodos; búsqueda con caché: {dec.nodos_total:,} nodos en {dec.tiempo:.2f} s.")


def seccion_exp2(d, v0):
    """Experimento 2: promedio de minimax vs minimax contra el valor inicial."""
    c, n = d["cont"], d["n"]  # conteos y partidas
    z = (d["media"] - float(v0)) / d["ee"] if d["ee"] else 0.0  # desviación en errores estándar
    return (f"{n:,} partidas: PNJ gana {c[1]}, empates {c[0]}, persona gana {c[-1]}.\n\n"
            f"Promedio = **{d['media']:.4f}** ± {d['ee']:.4f} (error estándar); valor teórico V = {float(v0):.4f}; "
            f"diferencia = {z:+.2f} errores estándar → {'✔ consistente' if abs(z) < 3 else '✘ revisar'}.")


def seccion_exp3(t, n):
    """Experimento 3: PNJ minimax / voraz / azar contra personas simuladas."""
    filas = []  # una fila por pareja
    for (pnj, per), c in t.items():  # recorrer parejas
        filas.append((pnj, per, c[1], c[0], c[-1], f"{(c[1] - c[-1]) / n:+.3f}"))  # V / E / D y promedio
    return tabla(["PNJ", "Persona simulada", "Victorias PNJ", "Empates", "Derrotas PNJ", "Promedio"], filas) \
        + f"\n\n({n:,} partidas por combinación; victorias/derrotas vistas desde el PNJ.)"


def seccion_uso(variante, d2):
    """Experimento 4 (parte por variante): uso de carnada o visitas a zonas arriesgadas por el PNJ."""
    uso, n = d2["uso"], d2["n"]  # estadísticas acumuladas
    vis = uso["visitas"][PNJ]  # visitas del PNJ por zona
    lineas = [f"Visitas del PNJ por partida: " + ", ".join(f"{NOMBRES[z]} {vis[z] / n:.3f}" for z in range(1, 5))
              + f". **Arrecife + Mar abierto: {(vis[ARRECIFE] + vis[MAR]) / n:.3f}**."]  # visitas medias
    if variante == "A":  # uso de carnada
        total = sum(uso["carnada"][PNJ].values()) / n  # carnadas usadas por partida
        filas = sorted(uso["carnada"][PNJ].items(), key=lambda kv: -kv[1])  # más frecuentes primero
        lineas.append(f"Carnada usada por el PNJ: {total:.3f} por partida (máx. 1). Dónde y cuándo:")  # resumen
        lineas.append(tabla(["Zona", "Turno propio (1-3)", "% de partidas"],
                            [(NOMBRES[z], t, f"{100 * c / n:.1f}%") for (z, t), c in filas]))  # tabla
    if variante == "B":  # tormentas
        lineas.append(f"Tormentas por partida: PNJ {uso['tormentas'][PNJ] / n:.3f}, persona {uso['tormentas'][PERSONA] / n:.3f}.")  # tormentas
    return "\n\n".join(lineas)  # texto final


def seccion_comparacion(datos):
    """Experimento 4: compara base, A y B (valor inicial, mejor primera jugada, visitas)."""
    filas = []  # una fila por juego
    for v, (dec, d2) in datos.items():  # recorrer variantes
        vis, n = d2["uso"]["visitas"][PNJ], d2["n"]  # visitas PNJ
        filas.append((v, frac(dec.valor), nombre_accion(dec.accion), f"{(vis[ARRECIFE] + vis[MAR]) / n:.3f}"))  # datos clave
    return tabla(["Juego", "Valor inicial", "Mejor 1.ª jugada de la persona", "Visitas PNJ a Arrecife+Mar por partida"], filas)
