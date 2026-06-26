"""
Punto de entrada principal de la aplicación.
Inicializa la aplicación de Qt (PySide6), instancia el controlador físico
y muestra la ventana principal de la interfaz de usuario.
"""

import sys
from PySide6.QtWidgets import QApplication
from simulation import SimulationController
from ui import PhysicsMainWindow

def main():
    """Inicializa y ejecuta la simulación del Mono y el Cazador."""
    # Configurar Qt para renderizado adecuado en pantallas de alta densidad (DPI)
    app = QApplication(sys.argv)
    app.setApplicationName("Simulador de Movimiento Parabólico (Mono y Cazador)")
    app.setApplicationDisplayName("Mono y Cazador - Simulador de Física")
    
    # Instanciar el controlador central
    controller = SimulationController()
    
    # Instanciar la interfaz de usuario principal vinculada al controlador
    window = PhysicsMainWindow(controller)
    window.show()
    
    # Bucle de eventos principal
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
