"""
Módulo de constantes del proyecto.
Contiene la paleta de colores del tema oscuro, parámetros físicos por defecto
y otras configuraciones globales de la aplicación.
"""

# Configuración de la Simulación
FPS = 60
DT = 1.0 / FPS  # Delta de tiempo por frame

# Constantes Físicas por defecto
GRAVEDAD_DEFAULT = 9.81  # m/s^2

# Valores iniciales de la simulación
VELOCIDAD_INICIAL_DEFAULT = 50.0  # m/s
ANGULO_DEFAULT = 45.0             # grados
DISTANCIA_MONO_DEFAULT = 100.0    # m
ALTURA_MONO_DEFAULT = 100.0       # m

# Paleta de Colores (Modo Oscuro Moderno)
COLORS = {
    "background": "#1E1E2E",      # Fondo principal
    "panel": "#2A2A3C",           # Paneles y fondo de gráficas
    "button": "#3B82F6",          # Botones principales
    "button_hover": "#2563EB",    # Botones al pasar el mouse
    "text": "#FFFFFF",            # Texto principal
    "text_muted": "#A6ADC8",      # Texto secundario/deshabilitado
    "success": "#10B981",         # Éxito (verde)
    "warning": "#F59E0B",         # Advertencias (amarillo)
    "danger": "#EF4444",          # Errores (rojo)
    "accent": "#CBA6F7",          # Color de acento (violeta suave)
    "trajectory": "#89B4FA",      # Línea de trayectoria (azul claro)
    "expected_traj": "#6C7086",   # Trayectoria esperada (gris)
    "monkey": "#A6E3A1",          # Mono (verde pastel)
    "projectile": "#FAB387"       # Proyectil (naranja pastel)
}
