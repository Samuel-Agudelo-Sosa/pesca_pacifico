"""Punto de entrada: crea la vista, le pone un controlador y arranca la ventana."""
from pesca.vista.vista_tk import VistaTk  # vista (Tkinter)
from pesca.controlador.controlador import Controlador  # controlador


def main():
    vista = VistaTk()  # ventana
    Controlador(vista).nueva_partida()  # conecta y empieza una partida
    vista.mainloop()  # bucle de eventos de Tk


if __name__ == "__main__":
    main()
