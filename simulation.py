"""
Módulo de control de la simulación.
Maneja el bucle de simulación a 60 FPS, controla el avance del tiempo físico,
y se comunica con la interfaz de usuario mediante señales de PySide6.
"""

from PySide6.QtCore import QObject, Signal, QTimer
import numpy as np
from datetime import datetime
from physics import Projectile, Monkey, check_collision
from constants import FPS, DT, GRAVEDAD_DEFAULT

class SimulationController(QObject):
    """
    Controlador central de la simulación.
    Utiliza un QTimer a 60 FPS para avanzar el tiempo de la simulación física
    y emite señales de actualización a la interfaz.
    """
    
    # Señales para comunicar con la UI
    updated = Signal()             # Se emite cada tick para actualizar gráficos y textos
    status_changed = Signal(str)   # Cambios de estado (Ej: "Corriendo", "Pausado", etc.)
    finished = Signal()            # Cuando la simulación termina (proyectil al suelo)
    collision_occurred = Signal()  # Cuando se produce el impacto proyectil-mono
    
    def __init__(self):
        super().__init__()
        
        # Parámetros físicos actuales
        self.v0 = 50.0
        self.angle = 45.0
        self.distance = 100.0
        self.height = 100.0
        self.gravity = GRAVEDAD_DEFAULT
        
        # Estado de simulación
        self.t = 0.0
        self.speed_factor = 1.0  # Multiplicador de velocidad de reproducción (1x, 2x, etc.)
        self.state = "IDLE"      # IDLE, RUNNING, PAUSED, COLLISION, FINISHED
        self.collision_time = None
        
        # Instancias de física
        self.projectile = None
        self.monkey = None
        
        # Historial de simulación actual (punto a punto para exportar y graficar)
        self.sim_time_data = []
        self.sim_x_proj = []
        self.sim_y_proj = []
        self.sim_vx_proj = []
        self.sim_vy_proj = []
        self.sim_y_monkey = []
        self.sim_vy_monkey = []
        
        # Historial general de corridas de la sesión
        self.run_history = []
        self.run_counter = 0

        # Timer de PySide
        self.timer = QTimer(self)
        self.timer.setInterval(int(1000 / FPS))  # Aproximadamente 16.67 ms (60 FPS)
        self.timer.timeout.connect(self._tick)

    def setup_simulation(self, v0: float, angle: float, distance: float, height: float, gravity: float):
        """
        Inicializa las instancias físicas antes de disparar.
        """
        self.v0 = v0
        self.angle = angle
        self.distance = distance
        self.height = height
        self.gravity = gravity
        
        self.t = 0.0
        self.collision_time = None
        self.state = "IDLE"
        
        # Crear objetos físicos
        self.projectile = Projectile(v0, angle, gravity)
        self.monkey = Monkey(distance, height, gravity)
        
        # Reiniciar listas de datos en tiempo real
        self.sim_time_data = [0.0]
        self.sim_x_proj = [0.0]
        self.sim_y_proj = [0.0]
        self.sim_vx_proj = [self.projectile.vx]
        self.sim_vy_proj = [self.projectile.vy]
        self.sim_y_monkey = [height]
        self.sim_vy_monkey = [0.0]
        
        self.status_changed.emit("Listo para Disparar")
        self.updated.emit()

    def start(self):
        """Inicia o reanuda la simulación."""
        if self.state in ["IDLE", "PAUSED"]:
            if self.state == "IDLE" and self.monkey:
                self.monkey.release()  # Suelta el mono en t=0 al disparar
            self.state = "RUNNING"
            self.timer.start()
            self.status_changed.emit("Ejecutando")
            
    def pause(self):
        """Pausa la simulación."""
        if self.state == "RUNNING":
            self.state = "PAUSED"
            self.timer.stop()
            self.status_changed.emit("Pausado")
            
    def reset(self):
        """Reinicia la simulación al estado inicial."""
        self.timer.stop()
        self.setup_simulation(self.v0, self.angle, self.distance, self.height, self.gravity)

    def set_speed_factor(self, factor: float):
        """Cambia el factor de velocidad de reproducción."""
        self.speed_factor = factor

    def _tick(self):
        """Avanza la física en un intervalo DT * speed_factor."""
        if self.state != "RUNNING":
            return
            
        # Avanzar el tiempo físico
        self.t += DT * self.speed_factor
        
        # Obtener posiciones y velocidades en el instante t
        px, py = self.projectile.get_position_at_time(self.t)
        pvx, pvy = self.projectile.get_velocity_at_time(self.t)
        
        mx, my = self.monkey.get_position_at_time(self.t)
        _, mvy = self.monkey.get_velocity_at_time(self.t)
        
        # Guardar en los datos en tiempo real
        self.sim_time_data.append(self.t)
        self.sim_x_proj.append(px)
        self.sim_y_proj.append(py)
        self.sim_vx_proj.append(pvx)
        self.sim_vy_proj.append(pvy)
        self.sim_y_monkey.append(my)
        self.sim_vy_monkey.append(mvy)
        
        # Verificar impacto proyectil - mono (radio de colisión de 2.0 m)
        if self.collision_time is None and check_collision(self.projectile, self.monkey, self.t, collision_radius=2.0):
            self.collision_time = self.t
            self.state = "COLLISION"
            self.collision_occurred.emit()
            self.status_changed.emit("¡IMPACTO CONFIRMADO!")
            self._save_to_history(result="Impacto exitoso")
            
        # Verificar condiciones de parada (proyectil o mono tocan el suelo y < 0)
        # Si ya hubo colisión, la dejamos correr un poco o paramos de inmediato.
        # Paramos cuando el proyectil toca el suelo o el mono toca el suelo.
        if py < 0 or my < 0:
            self.timer.stop()
            if self.state != "COLLISION":
                self.state = "FINISHED"
                self.status_changed.emit("Finalizado (Sin Impacto)")
                self._save_to_history(result="Sin Impacto (Cae al suelo)")
            self.finished.emit()
            
        self.updated.emit()

    def _save_to_history(self, result: str):
        """Guarda la corrida actual en el historial global."""
        self.run_counter += 1
        record = {
            "id": self.run_counter,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "v0": self.v0,
            "angle": self.angle,
            "distance": self.distance,
            "height": self.height,
            "gravity": self.gravity,
            "max_range": self.projectile.max_range(),
            "max_height": self.projectile.max_height(),
            "flight_time": self.t,
            "result": result
        }
        self.run_history.append(record)
