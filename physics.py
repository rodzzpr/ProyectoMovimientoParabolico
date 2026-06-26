"""
Módulo de física.
Implementa las ecuaciones del movimiento parabólico utilizando NumPy.
"""

import numpy as np

class PhysicalEntity:
    """Clase base para entidades físicas en la simulación."""
    def __init__(self, x0: float, y0: float):
        self.x = x0
        self.y = y0
        self.vx = 0.0
        self.vy = 0.0
        self.ax = 0.0
        self.ay = 0.0

class Projectile(PhysicalEntity):
    """Representa el proyectil disparado por el cazador."""
    
    def __init__(self, v0: float, angle_deg: float, gravity: float):
        super().__init__(0.0, 0.0)  # Empieza en el origen
        self.v0 = v0
        self.angle_rad = np.radians(angle_deg)
        self.gravity = gravity
        self.vx = self.v0 * np.cos(self.angle_rad)
        self.vy = self.v0 * np.sin(self.angle_rad)
        self.ay = -self.gravity
    
    def get_position_at_time(self, t: float) -> tuple[float, float]:
        """Calcula la posición (x, y) en el tiempo t."""
        x = self.vx * t
        y = self.vy * t - 0.5 * self.gravity * (t ** 2)
        return x, y
    
    def get_velocity_at_time(self, t: float) -> tuple[float, float]:
        """Calcula la velocidad (vx, vy) en el tiempo t."""
        vx = self.vx
        vy = self.vy - self.gravity * t
        return vx, vy

    def time_of_flight(self) -> float:
        """Calcula el tiempo de vuelo hasta que y = 0."""
        # y = vy*t - 0.5*g*t^2 = 0 -> t(vy - 0.5*g*t) = 0 -> t = 2*vy/g
        if self.vy <= 0:
            return 0.0
        return 2 * self.vy / self.gravity
    
    def max_height(self) -> float:
        """Calcula la altura máxima alcanzada."""
        # vy = 0 -> t = vy0/g. y = vy0 * (vy0/g) - 0.5 * g * (vy0/g)^2 = 0.5 * vy0^2 / g
        return (self.vy ** 2) / (2 * self.gravity)

    def max_range(self) -> float:
        """Calcula el alcance máximo en x (cuando y=0)."""
        t = self.time_of_flight()
        return self.vx * t
        
    def generate_trajectory_data(self, dt: float = 0.05) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Genera arreglos de (tiempos, x, y) para toda la trayectoria
        esperada hasta tocar el suelo. Retorna arrays de NumPy.
        """
        t_total = self.time_of_flight()
        if t_total <= 0:
             return np.array([0]), np.array([0]), np.array([0])
             
        times = np.arange(0, t_total + dt, dt)
        if times[-1] != t_total:
            times = np.append(times, t_total)
            
        x_vals = self.vx * times
        y_vals = self.vy * times - 0.5 * self.gravity * (times ** 2)
        return times, x_vals, y_vals


class Monkey(PhysicalEntity):
    """Representa al mono suspendido que cae."""
    
    def __init__(self, start_x: float, start_y: float, gravity: float):
        super().__init__(start_x, start_y)
        self.start_x = start_x
        self.start_y = start_y
        self.gravity = gravity
        self.ay = -self.gravity
        self.is_falling = False

    def release(self):
        """Suelta al mono, permitiendo que comience a caer."""
        self.is_falling = True

    def get_position_at_time(self, t: float) -> tuple[float, float]:
        """Calcula la posición (x, y) en el tiempo t desde que fue soltado."""
        if not self.is_falling:
            return self.start_x, self.start_y
            
        x = self.start_x
        y = self.start_y - 0.5 * self.gravity * (t ** 2)
        return x, y
        
    def get_velocity_at_time(self, t: float) -> tuple[float, float]:
        """Calcula la velocidad del mono en el tiempo t."""
        if not self.is_falling:
            return 0.0, 0.0
        return 0.0, -self.gravity * t

def check_collision(proj: Projectile, monkey: Monkey, t: float, collision_radius: float = 2.0) -> bool:
    """Verifica si en el tiempo t, el proyectil colisiona con el mono."""
    px, py = proj.get_position_at_time(t)
    mx, my = monkey.get_position_at_time(t)
    distance = np.sqrt((px - mx)**2 + (py - my)**2)
    return distance <= collision_radius
