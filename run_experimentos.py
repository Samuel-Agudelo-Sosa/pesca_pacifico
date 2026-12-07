"""Ejecuta los experimentos 1-4 y guarda un reporte en resultados/.

Uso:  python run_experimentos.py [--partidas2 10000] [--partidas3 1000] [--semilla 2026] [--variantes base A B]
"""
import argparse  # lectura de argumentos de consola
import os  # crear carpeta de resultados
import time  # cronometrar

from pesca.modelo import Juego, VARIANTES  # reglas y nombres de variantes
from pesca.ia import Minimax  # algoritmo
from pesca.experimentos import experimentos as ex, reporte as rp  # experimentos y formato


def main():
    ap = argparse.ArgumentParser(description="Experimentos de Pesca en el Pacífico")  # parser
    ap.add_argument("--partidas2", type=int, default=10000, help="partidas minimax vs minimax")  # exp. 2
    ap.add_argument("--partidas3", type=int, default=1000, help="partidas por combinación")  # exp. 3
    ap.add_argument("--semilla", type=int, default=2026, help="semilla de los dados")  # reproducible
    ap.add_argument("--variantes", nargs="+", default=["base", "A", "B"], choices=list(VARIANTES))  # qué juegos
    args = ap.parse_args()  # leer argumentos
    salida = []  # líneas del reporte

    def emitir(texto=""):
        print(texto)  # a pantalla
        salida.append(texto)  # y al archivo

    emitir(f"# Resultados (semilla {args.semilla})\n")  # título
    datos = {}  # para la comparación final
    for v in args.variantes:  # cada juego
        t0 = time.perf_counter()  # cronómetro
        juego = Juego(v)  # reglas
        mm = Minimax(juego)  # una caché compartida por todos los experimentos de este juego
        emitir(f"## {VARIANTES[v]}\n")  # encabezado
        dec = ex.experimento1(juego, mm)  # exp. 1
        emitir("### Experimento 1: valor del estado inicial\n\n" + rp.seccion_exp1(dec) + "\n")  # reporte 1
        d2 = ex.experimento2(juego, mm, args.partidas2, args.semilla)  # exp. 2
        emitir("### Experimento 2: minimax vs minimax\n\n" + rp.seccion_exp2(d2, dec.valor) + "\n")  # reporte 2
        t3 = ex.experimento3(juego, mm, args.partidas3, args.semilla)  # exp. 3
        emitir("### Experimento 3: PNJ vs personas simuladas\n\n" + rp.seccion_exp3(t3, args.partidas3) + "\n")  # reporte 3
        emitir("### Uso de zonas (minimax vs minimax)\n\n" + rp.seccion_uso(v, d2) + "\n")  # datos para el exp. 4
        datos[v] = (dec, d2)  # guardar para comparar
        emitir(f"_Tiempo total de {VARIANTES[v]}: {time.perf_counter() - t0:.1f} s_\n")  # tiempo
    if len(datos) > 1:  # hay con qué comparar
        emitir("## Experimento 4: comparación entre juegos\n\n" + rp.seccion_comparacion(datos) + "\n")  # tabla comparativa
    os.makedirs("resultados", exist_ok=True)  # carpeta de salida
    with open("resultados/resultados.md", "w", encoding="utf-8") as f:  # archivo de reporte
        f.write("\n".join(salida))  # guardar
    print("\nReporte guardado en resultados/resultados.md")  # aviso


if __name__ == "__main__":
    main()
