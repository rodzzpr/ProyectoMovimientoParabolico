"""
Módulo de visualización gráfica.
Contiene el Canvas de simulación 2D (utilizando QPainter de PySide6)
y el widget de gráficos en tiempo real integrado con Matplotlib.
"""

import numpy as np
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPolygonF

# Integración de Matplotlib con PySide6
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from constants import COLORS

class SimulationCanvas(QWidget):
    """
    Lienzo de dibujo 2D para la simulación animada.
    Representa el cañón, el árbol, el mono, el proyectil, la trayectoria prevista
    y los vectores de velocidad y aceleración. Se auto-escala para encajar en el tamaño actual.
    """
    
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        
        # Habilitar actualizaciones automáticas al cambiar tamaño
        self.setMinimumSize(400, 300)
        
        # Conectar señal de actualización del controlador
        self.controller.updated.connect(self.update)
        
    def paintEvent(self, event):
        """Dibuja todos los componentes de la escena física."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fondo oscuro del lienzo
        painter.fillRect(self.rect(), QColor(COLORS["background"]))
        
        if not self.controller.projectile or not self.controller.monkey:
            # Dibujar un mensaje de bienvenida si no hay simulación cargada
            painter.setPen(QColor(COLORS["text"]))
            painter.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Presione 'Disparar' o configure parámetros.")
            return
            
        # 1. Determinar escala física a píxeles de forma isométrica (manteniendo relación de aspecto)
        # Espacio físico visible máximo (con un margen de seguridad del 15% + 10m)
        max_x = max(self.controller.distance, self.controller.projectile.max_range()) * 1.15 + 10.0
        max_y = max(self.controller.height, self.controller.projectile.max_height()) * 1.15 + 10.0
        
        padding = 50.0  # Margen en píxeles
        canvas_w = float(self.width()) - 2 * padding
        canvas_h = float(self.height()) - 2 * padding
        
        # Factor de escala (píxeles por metro)
        scale = min(canvas_w / max_x, canvas_h / max_y)
        
        # Función auxiliar para convertir coordenadas físicas (X, Y) a coordenadas de pantalla (píxeles)
        def to_screen(x_phys, y_phys):
            screen_x = padding + x_phys * scale
            screen_y = self.height() - padding - y_phys * scale
            return QPointF(screen_x, screen_y)
            
        # 2. Dibujar Suelo (Línea de referencia física)
        pen_ground = QPen(QColor(COLORS["panel"]), 4, Qt.PenStyle.SolidLine)
        painter.setPen(pen_ground)
        p_ground_left = to_screen(0.0, 0.0)
        p_ground_right = to_screen(max_x, 0.0)
        painter.drawLine(p_ground_left, p_ground_right)
        
        # 3. Dibujar Trayectoria Prevista (Línea punteada)
        t_expected, x_expected, y_expected = self.controller.projectile.generate_trajectory_data(dt=0.02)
        pen_dotted = QPen(QColor(COLORS["expected_traj"]), 2, Qt.PenStyle.DashLine)
        painter.setPen(pen_dotted)
        for i in range(len(x_expected) - 1):
            p1 = to_screen(x_expected[i], y_expected[i])
            p2 = to_screen(x_expected[i+1], y_expected[i+1])
            # No dibujar si cae bajo el suelo
            if y_expected[i] >= 0:
                painter.drawLine(p1, p2)
                
        # 4. Dibujar Línea de Apuntado Directo (Línea de visión del cazador al mono)
        # Esto ayuda a visualizar el problema físico
        pen_aim = QPen(QColor(COLORS["text_muted"]), 1, Qt.PenStyle.DotLine)
        painter.setPen(pen_aim)
        painter.drawLine(to_screen(0.0, 0.0), to_screen(self.controller.distance, self.controller.height))

        # 5. Dibujar Árbol
        tree_base = to_screen(self.controller.distance, 0.0)
        tree_top = to_screen(self.controller.distance, self.controller.height)
        
        # Tronco
        pen_trunk = QPen(QColor("#8B5A2B"), max(2, int(6 * scale / 10)), Qt.PenStyle.SolidLine)
        painter.setPen(pen_trunk)
        painter.drawLine(tree_base, tree_top)
        
        # Copa del Árbol (Hojas)
        brush_leaves = QBrush(QColor("#2E8B57"))
        painter.setBrush(brush_leaves)
        painter.setPen(Qt.PenStyle.NoPen)
        crown_radius = max(10.0, 15.0 * scale / 10.0)
        painter.drawEllipse(tree_top, crown_radius, crown_radius)
        
        # 6. Dibujar Mono (En caída libre o colgado del árbol)
        # Obtener posición física actual del mono
        m_x = self.controller.distance
        m_y = self.controller.sim_y_monkey[-1]
        
        if m_y >= 0:
            m_pos = to_screen(m_x, m_y)
            mono_color = QColor(COLORS["monkey"])
            
            # Dibujar Mono simplificado
            painter.setBrush(QBrush(mono_color))
            painter.setPen(QPen(mono_color.darker(150), 1))
            
            # Cabeza del mono
            head_r = max(6.0, 8.0 * scale / 10.0)
            painter.drawEllipse(m_pos, head_r, head_r)
            
            # Orejas
            ear_r = head_r * 0.4
            painter.drawEllipse(m_pos + QPointF(-head_r, -head_r*0.2), ear_r, ear_r)
            painter.drawEllipse(m_pos + QPointF(head_r, -head_r*0.2), ear_r, ear_r)
            
            # Si hay impacto, dibujar una cruz de impacto en el mono
            if self.controller.state == "COLLISION":
                painter.setPen(QPen(QColor(COLORS["danger"]), 3))
                cross_size = head_r * 1.5
                painter.drawLine(m_pos + QPointF(-cross_size, -cross_size), m_pos + QPointF(cross_size, cross_size))
                painter.drawLine(m_pos + QPointF(cross_size, -cross_size), m_pos + QPointF(-cross_size, cross_size))
                
        # 7. Dibujar Proyectil y su Trayectoria Recorrida
        # Trayectoria real recorrida
        pen_real_path = QPen(QColor(COLORS["trajectory"]), 3, Qt.PenStyle.SolidLine)
        painter.setPen(pen_real_path)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(len(self.controller.sim_x_proj) - 1):
            p1 = to_screen(self.controller.sim_x_proj[i], self.controller.sim_y_proj[i])
            p2 = to_screen(self.controller.sim_x_proj[i+1], self.controller.sim_y_proj[i+1])
            painter.drawLine(p1, p2)
            
        # Proyectil actual
        p_x = self.controller.sim_x_proj[-1]
        p_y = self.controller.sim_y_proj[-1]
        
        if p_y >= 0:
            p_pos = to_screen(p_x, p_y)
            proj_color = QColor(COLORS["projectile"])
            painter.setBrush(QBrush(proj_color))
            painter.setPen(QPen(proj_color.darker(150), 1))
            
            proj_r = max(4.0, 6.0 * scale / 10.0)
            painter.drawEllipse(p_pos, proj_r, proj_r)
            
            # Dibujar Vectores si la simulación está en curso (no colisionada/finalizada)
            if self.controller.state in ["RUNNING", "PAUSED"]:
                p_vx = self.controller.sim_vx_proj[-1]
                p_vy = self.controller.sim_vy_proj[-1]
                
                # Vector Velocidad (Azul)
                vel_scale = 0.5  # Escala para que no sea gigante
                p_vel_end = to_screen(p_x + p_vx * vel_scale, p_y + p_vy * vel_scale)
                self._draw_arrow(painter, p_pos, p_vel_end, QColor(COLORS["button"]), 2)
                
                # Vector Aceleración (Gravedad hacia abajo - Rojo)
                acc_scale = 2.0
                p_acc_end = to_screen(p_x, p_y - self.controller.gravity * acc_scale)
                self._draw_arrow(painter, p_pos, p_acc_end, QColor(COLORS["danger"]), 2)

        # 8. Dibujar Cañón del Cazador
        painter.save()
        c_pos = to_screen(0.0, 0.0)
        cannon_angle = self.controller.angle
        
        # Dibujar base del cañón
        painter.setBrush(QBrush(QColor(COLORS["panel"])))
        painter.setPen(QPen(QColor(COLORS["text"]), 2))
        painter.drawEllipse(c_pos, 15, 15)
        
        # Tubo del cañón apuntando en la dirección del ángulo
        painter.translate(c_pos)
        painter.rotate(-cannon_angle)  # Negativo porque Y de pantalla va hacia abajo
        
        painter.setBrush(QBrush(QColor(COLORS["text_muted"])))
        painter.setPen(QPen(QColor(COLORS["text"]), 1.5))
        painter.drawRect(0, -6, 35, 12)
        painter.restore()

        # 9. Superposición de Datos en Pantalla
        painter.setPen(QColor(COLORS["text"]))
        painter.setFont(QFont("Segoe UI", 10))
        
        text_lines = [
            f"Tiempo: {self.controller.t:.3f} s",
            f"Proyectil X: {p_x:.2f} m",
            f"Proyectil Y: {p_y:.2f} m",
            f"Mono Y: {m_y:.2f} m"
        ]
        
        y_offset = 25
        for line in text_lines:
            painter.drawText(20, y_offset, line)
            y_offset += 20
            
    def _draw_arrow(self, painter, start: QPointF, end: QPointF, color: QColor, width: float = 2.0):
        """Dibuja un vector con punta de flecha desde start hasta end."""
        painter.save()
        pen = QPen(color, width)
        painter.setPen(pen)
        painter.drawLine(start, end)
        
        # Ángulo de la línea
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        angle = np.arctan2(dy, dx)
        
        # Punta de la flecha
        arrow_size = 8.0
        p1 = end - QPointF(arrow_size * np.cos(angle - np.pi/6), arrow_size * np.sin(angle - np.pi/6))
        p2 = end - QPointF(arrow_size * np.cos(angle + np.pi/6), arrow_size * np.sin(angle + np.pi/6))
        
        polygon = QPolygonF([end, p1, p2])
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(polygon)
        painter.restore()


class PlotCanvas(QWidget):
    """
    Contenedor de las gráficas de Matplotlib para la simulación.
    Muestra: Trayectoria (X-Y), Altura vs Tiempo, y Velocidad vs Tiempo.
    Se actualiza dinámicamente durante el bucle de simulación.
    """
    
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        
        # Crear layout vertical
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Configurar Estilo Matplotlib para encajar con el tema oscuro
        plt.style.use('dark_background')
        
        # Crear Figura y Canvas
        self.fig = Figure(figsize=(10, 4), dpi=100, facecolor=COLORS["background"])
        self.canvas = FigureCanvas(self.fig)
        
        # Agregar Barra de herramientas de navegación para Zoom/Guardar/Inspección
        self.toolbar = NavigationToolbar(self.canvas, self)
        self.toolbar.setStyleSheet("background-color: %s; color: white;" % COLORS["panel"])
        
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)
        
        # Crear los subplots
        self.ax_traj = self.fig.add_subplot(131)
        self.ax_height = self.fig.add_subplot(132)
        self.ax_vel = self.fig.add_subplot(133)
        
        # Configurar apariencia inicial de subplots
        for ax in [self.ax_traj, self.ax_height, self.ax_vel]:
            ax.set_facecolor(COLORS["panel"])
            ax.grid(True, linestyle='--', color='#44445c', alpha=0.5)
            ax.tick_params(colors=COLORS["text_muted"], labelsize=8)
            ax.xaxis.label.set_color(COLORS["text_muted"])
            ax.yaxis.label.set_color(COLORS["text_muted"])
            ax.title.set_color(COLORS["text"])
            
        self.ax_traj.set_title("Trayectoria X-Y", fontsize=10, fontweight='bold')
        self.ax_traj.set_xlabel("Distancia X (m)", fontsize=8)
        self.ax_traj.set_ylabel("Altura Y (m)", fontsize=8)
        
        self.ax_height.set_title("Altura vs Tiempo", fontsize=10, fontweight='bold')
        self.ax_height.set_xlabel("Tiempo t (s)", fontsize=8)
        self.ax_height.set_ylabel("Altura Y (m)", fontsize=8)
        
        self.ax_vel.set_title("Velocidad vs Tiempo", fontsize=10, fontweight='bold')
        self.ax_vel.set_xlabel("Tiempo t (s)", fontsize=8)
        self.ax_vel.set_ylabel("Velocidad V (m/s)", fontsize=8)
        
        self.fig.tight_layout()
        
        # Referencias a las líneas de datos para actualización rápida
        self.line_proj_traj, = self.ax_traj.plot([], [], color=COLORS["trajectory"], label="Proyectil")
        self.line_monkey_traj, = self.ax_traj.plot([], [], color=COLORS["monkey"], linestyle=':', marker='o', label="Mono")
        self.line_aim_line, = self.ax_traj.plot([], [], color=COLORS["expected_traj"], linestyle='--', alpha=0.7, label="Puntería")
        self.ax_traj.legend(fontsize=7, loc='upper right', facecolor=COLORS["panel"], labelcolor='white')
        
        self.line_proj_h, = self.ax_height.plot([], [], color=COLORS["trajectory"], label="Proyectil")
        self.line_monkey_h, = self.ax_height.plot([], [], color=COLORS["monkey"], label="Mono")
        self.ax_height.legend(fontsize=7, loc='upper right', facecolor=COLORS["panel"], labelcolor='white')
        
        self.line_v_tot, = self.ax_vel.plot([], [], color=COLORS["accent"], label="V total")
        self.line_v_x, = self.ax_vel.plot([], [], color=COLORS["button"], linestyle='--', label="Vx")
        self.line_v_y, = self.ax_vel.plot([], [], color=COLORS["danger"], linestyle='--', label="Vy")
        self.ax_vel.legend(fontsize=7, loc='upper right', facecolor=COLORS["panel"], labelcolor='white')
        
        # Conectar actualizaciones
        self.controller.updated.connect(self.update_plots)

    def update_plots(self):
        """Actualiza el contenido de los subplots en tiempo real."""
        if not self.controller.projectile:
            return
            
        times = self.controller.sim_time_data
        x_proj = self.controller.sim_x_proj
        y_proj = self.controller.sim_y_proj
        y_monkey = self.controller.sim_y_monkey
        
        vx_proj = self.controller.sim_vx_proj
        vy_proj = self.controller.sim_vy_proj
        
        # Calcular velocidad total instantánea
        v_total = np.sqrt(np.array(vx_proj)**2 + np.array(vy_proj)**2)
        
        # 1. Actualizar gráfico Trayectoria X-Y
        self.line_proj_traj.set_data(x_proj, y_proj)
        self.line_monkey_traj.set_data([self.controller.distance, self.controller.distance], [self.controller.height, y_monkey[-1]])
        self.line_aim_line.set_data([0.0, self.controller.distance], [0.0, self.controller.height])
        
        # Autoescala límites X-Y
        max_x = max(self.controller.distance, self.controller.projectile.max_range()) * 1.1
        max_y = max(self.controller.height, self.controller.projectile.max_height()) * 1.1
        self.ax_traj.set_xlim(-5, max_x)
        self.ax_traj.set_ylim(-5, max_y)
        
        # 2. Actualizar gráfico Altura vs Tiempo
        self.line_proj_h.set_data(times, y_proj)
        self.line_monkey_h.set_data(times, y_monkey)
        
        max_t = max(0.5, self.controller.t * 1.1)
        self.ax_height.set_xlim(0, max_t)
        self.ax_height.set_ylim(-5, max_y)
        
        # 3. Actualizar gráfico Velocidad vs Tiempo
        self.line_v_tot.set_data(times, v_total)
        self.line_v_x.set_data(times, vx_proj)
        self.line_v_y.set_data(times, vy_proj)
        
        self.ax_vel.set_xlim(0, max_t)
        max_v = max(self.controller.v0, np.max(v_total)) * 1.1
        min_v = min(0.0, np.min(vy_proj)) * 1.1
        self.ax_vel.set_ylim(min_v, max_v)
        
        # Dibujar
        self.canvas.draw_idle()

    def reset_plots(self):
        """Reinicia el zoom y escala de las gráficas a su estado predeterminado."""
        self.toolbar.home()
