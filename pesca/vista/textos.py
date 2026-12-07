"""Funciones puras que convierten eventos y decisiones en texto (fáciles de probar sin ventana)."""
from ..modelo import NOMBRES, NOMBRES_JUGADOR, NINGUNA, RED, nombre_accion  # nombres legibles


def texto_evento(e):
    """Describe lo que pasó en un turno: acción, dado, umbral, captura y tormenta."""
    quien = NOMBRES_JUGADOR[e.jugador]  # 'Persona' o 'PNJ'
    txt = f"{quien}: {nombre_accion(e.accion)}"  # acción elegida
    if e.accion.forma == NINGUNA:  # no hubo pesca
        return txt + "  → no pesca este turno."  # fin
    if e.accion.forma == RED:  # pesca con red
        txt += f"\n    d4 = {e.dado} → d4-2" + (" -1 (estorbo)" if e.estorbo else "")  # fórmula de la red
    else:  # anzuelo
        txt += f"\n    d6 = {e.dado} (necesita {e.umbral if e.umbral <= 6 else 'imposible'}"  # umbral
        txt += (", estorbo" if e.estorbo else "") + ")"  # nota de estorbo
    txt += f" → captura {e.capturados} pez(es) (+{e.ganados} pts)"  # resultado
    if e.dado_tormenta:  # variante B: se lanzó el d4 de tormenta
        txt += f"\n    d4 tormenta = {e.dado_tormenta}" + (" → ¡TORMENTA! -1 punto y vuelve al puerto" if e.tormenta else " → sin tormenta")  # tormenta
    return txt  # texto final


def texto_decision(d):
    """Análisis completo de una decisión de minimax (valores, elegida, nodos, tiempo)."""
    modo = "MAX: elige el mayor" if d.es_max else "MIN: elige el menor"  # tipo de nodo
    lineas = [f"Valor de cada acción (desde el PNJ; {modo}):"]  # encabezado
    for a, q in d.valores:  # una línea por acción
        marca = "★" if a == d.accion else " "  # marca la elegida
        lineas.append(f"  {marca} {nombre_accion(a):<34} {str(q):>10}  ≈ {float(q):+.4f}")  # valor exacto y decimal
    lineas.append(f"Elegida: {nombre_accion(d.accion)}  (valor {d.valor} ≈ {float(d.valor):+.4f})")  # elegida
    if len(d.empatadas) > 1:  # hubo empate
        lineas.append(f"Empate entre {len(d.empatadas)} acciones → desempate: más puntos esperados en el turno, luego orden de la lista.")  # explicación
    n = d.nodos  # contadores
    lineas.append(f"Nodos recorridos: MAX {n['MAX']:,} · MIN {n['MIN']:,} · AZAR {n['AZAR']:,} · hojas {n['TERMINAL']:,} = {d.nodos_total:,}")  # nodos
    lineas.append(f"Reutilizados desde caché: {d.aciertos_cache:,} · árbol completo equivalente: {d.tam_arbol:,} nodos")  # caché
    lineas.append(f"Tiempo de búsqueda: {d.tiempo:.3f} s")  # tiempo
    return "\n".join(lineas)  # texto final
