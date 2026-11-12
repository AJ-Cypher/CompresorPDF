from .interfaz.controlador import ControladorCompresion
from .interfaz.ventana import VentanaPrincipal

def ejecutar() -> None:
    ventana = VentanaPrincipal(ControladorCompresion())
    ventana.mainloop()