"""
Módulo de interfaz de usuario.
Crea la ventana principal de PySide6, el diseño responsivo, barras de herramientas,
paneles de parámetros, resultados en tiempo real e historial, y gestiona las validaciones.
"""

import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QFrame, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QPushButton, QSlider, QLineEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QTextBrowser, QStatusBar, QToolBar, QMessageBox, QFileDialog,
    QProgressBar, QSplitter, QStyle, QAbstractItemView, QHeaderView
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QDoubleValidator, QKeySequence, QPixmap

from constants import COLORS, VELOCIDAD_INICIAL_DEFAULT, ANGULO_DEFAULT, DISTANCIA_MONO_DEFAULT, ALTURA_MONO_DEFAULT, GRAVEDAD_DEFAULT
from graphics import SimulationCanvas, PlotCanvas
from theory import THEORY_HTML
from export import export_trajectory_to_csv, export_history_to_csv, generate_pdf_report
import numpy as np

class PhysicsMainWindow(QMainWindow):
    """
    Ventana principal del software de simulación.
    Implementa menús, barra de herramientas, atajos de teclado, validaciones de datos
    y orquesta la conexión entre el controlador, el canvas de dibujo y las gráficas.
    """
    
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        
        self.setWindowTitle("Simulador de Movimiento Parabólico - El Mono y el Cazador")
        self.resize(1280, 800)
        self.setMinimumSize(1024, 720)
        
        # Aplicar QSS global para el Modo Oscuro
        self._apply_dark_theme()
        
        # Inicializar UI
        self._init_menu_bar()
        self._init_tool_bar()
        self._init_status_bar()
        self._init_central_widgets()
        
        # Conectar señales físicas del controlador
        self.controller.status_changed.connect(self.status_bar.showMessage)
        self.controller.status_changed.connect(self._on_status_changed)
        self.controller.updated.connect(self._update_real_time_results)
        self.controller.collision_occurred.connect(self._on_collision)
        self.controller.finished.connect(self._on_simulation_finished)
        
        # Configurar estado físico inicial en el controlador
        self._sync_inputs_to_physics()

    def _apply_dark_theme(self):
        """Aplica la hoja de estilos personalizada (QSS) para el modo oscuro."""
        style_sheet = f"""
            QMainWindow {{
                background-color: {COLORS["background"]};
            }}
            QWidget {{
                background-color: {COLORS["background"]};
                color: {COLORS["text"]};
                font-family: "Segoe UI", sans-serif;
            }}
            QFrame#panel_frame {{
                background-color: {COLORS["panel"]};
                border-radius: 6px;
                border: 1px solid #3E3E56;
            }}
            QLabel {{
                background-color: transparent;
                font-size: 13px;
            }}
            QLabel#title_label {{
                font-weight: bold;
                font-size: 15px;
                color: {COLORS["accent"]};
            }}
            QPushButton {{
                background-color: {COLORS["button"]};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {COLORS["button_hover"]};
            }}
            QPushButton:pressed {{
                background-color: #1D4ED8;
            }}
            QPushButton:disabled {{
                background-color: #4B5563;
                color: {COLORS["text_muted"]};
            }}
            QPushButton#btn_shoot {{
                background-color: {COLORS["success"]};
            }}
            QPushButton#btn_shoot:hover {{
                background-color: #059669;
            }}
            QPushButton#btn_reset {{
                background-color: {COLORS["danger"]};
            }}
            QPushButton#btn_reset:hover {{
                background-color: #DC2626;
            }}
            QLineEdit {{
                background-color: #1E1E2E;
                border: 1px solid #4B5563;
                border-radius: 4px;
                padding: 4px;
                color: white;
                font-family: monospace;
            }}
            QLineEdit:focus {{
                border: 1.5px solid {COLORS["button"]};
            }}
            QSlider::groove:horizontal {{
                border: 1px solid #4B5563;
                height: 6px;
                background: #1E1E2E;
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {COLORS["button"]};
                border: 1px solid {COLORS["button_hover"]};
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }}
            QSlider::handle:horizontal:hover {{
                background: {COLORS["button_hover"]};
            }}
            QTableWidget {{
                background-color: {COLORS["panel"]};
                border: 1px solid #3E3E56;
                gridline-color: #4B5563;
                color: white;
                font-size: 12px;
            }}
            QHeaderView::section {{
                background-color: #1E1E2E;
                color: {COLORS["text"]};
                padding: 4px;
                border: 1px solid #3E3E56;
                font-weight: bold;
            }}
            QTabWidget::pane {{
                border: 1px solid #3E3E56;
                background-color: {COLORS["background"]};
            }}
            QTabBar::tab {{
                background: {COLORS["panel"]};
                color: {COLORS["text_muted"]};
                padding: 8px 16px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                border: 1px solid #3E3E56;
                border-bottom: none;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background: {COLORS["button"]};
                color: white;
                font-weight: bold;
            }}
            QMenuBar {{
                background-color: {COLORS["panel"]};
                border-bottom: 1px solid #3E3E56;
            }}
            QMenuBar::item:selected {{
                background-color: {COLORS["button"]};
            }}
            QMenu {{
                background-color: {COLORS["panel"]};
                border: 1px solid #3E3E56;
            }}
            QMenu::item:selected {{
                background-color: {COLORS["button"]};
            }}
            QToolBar {{
                background-color: {COLORS["panel"]};
                border-bottom: 1px solid #3E3E56;
                spacing: 8px;
                padding: 4px;
            }}
            QStatusBar {{
                background-color: {COLORS["panel"]};
                border-top: 1px solid #3E3E56;
                color: {COLORS["text_muted"]};
                font-size: 12px;
            }}
            QProgressBar {{
                border: 1px solid #4B5563;
                border-radius: 4px;
                text-align: center;
                background-color: #1E1E2E;
                color: white;
                font-weight: bold;
            }}
            QProgressBar::chunk {{
                background-color: {COLORS["success"]};
            }}
        """
        self.setStyleSheet(style_sheet)

    def _init_menu_bar(self):
        """Inicializa la barra de menús principal."""
        menubar = self.menuBar()
        
        # Menú Archivo
        menu_archivo = menubar.addMenu("Archivo")
        
        self.act_export_traj = QAction("Exportar Trayectoria (CSV)", self)
        self.act_export_traj.setShortcut(QKeySequence("Ctrl+E"))
        self.act_export_traj.triggered.connect(self._export_trajectory)
        menu_archivo.addAction(self.act_export_traj)
        
        self.act_export_hist = QAction("Exportar Historial (CSV)", self)
        self.act_export_hist.setShortcut(QKeySequence("Ctrl+H"))
        self.act_export_hist.triggered.connect(self._export_history)
        menu_archivo.addAction(self.act_export_hist)
        
        self.act_pdf = QAction("Generar Reporte PDF", self)
        self.act_pdf.setShortcut(QKeySequence("Ctrl+G"))
        self.act_pdf.triggered.connect(self._export_pdf)
        menu_archivo.addAction(self.act_pdf)
        
        self.act_capture = QAction("Capturar Simulación (Imagen)", self)
        self.act_capture.setShortcut(QKeySequence("Ctrl+I"))
        self.act_capture.triggered.connect(self._capture_simulation)
        menu_archivo.addAction(self.act_capture)
        
        menu_archivo.addSeparator()
        
        act_salir = QAction("Salir", self)
        act_salir.setShortcut(QKeySequence("Ctrl+Q"))
        act_salir.triggered.connect(self.close)
        menu_archivo.addAction(act_salir)
        
        # Menú Simulación
        menu_sim = menubar.addMenu("Simulación")
        
        self.act_shoot = QAction("Disparar", self)
        self.act_shoot.setShortcut(QKeySequence("Ctrl+Space"))
        self.act_shoot.triggered.connect(self._shoot_simulation)
        menu_sim.addAction(self.act_shoot)
        
        self.act_pause = QAction("Pausar", self)
        self.act_pause.setShortcut(QKeySequence("Ctrl+P"))
        self.act_pause.triggered.connect(self._pause_simulation)
        menu_sim.addAction(self.act_pause)
        
        self.act_reset = QAction("Reiniciar", self)
        self.act_reset.setShortcut(QKeySequence("Ctrl+R"))
        self.act_reset.triggered.connect(self._reset_simulation)
        menu_sim.addAction(self.act_reset)
        
        # Menú Ver
        menu_ver = menubar.addMenu("Ver")
        
        act_zoom_reset = QAction("Restaurar Zoom Gráficas", self)
        act_zoom_reset.setShortcut(QKeySequence("Ctrl+Z"))
        act_zoom_reset.triggered.connect(self._reset_plots_zoom)
        menu_ver.addAction(act_zoom_reset)
        
        # Menú Ayuda
        menu_ayuda = menubar.addMenu("Ayuda")
        
        act_about = QAction("Acerca de...", self)
        act_about.triggered.connect(self._show_about_dialog)
        menu_ayuda.addAction(act_about)

    def _init_tool_bar(self):
        """Inicializa la barra de herramientas superior con botones de acción directa e iconos."""
        toolbar = QToolBar("Barra de Herramientas de Simulación")
        toolbar.setIconSize(QSize(18, 18))
        self.addToolBar(toolbar)
        
        # Acciones en Toolbar
        # Disparar
        btn_shoot_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay), "Disparar")
        btn_shoot_action.triggered.connect(self._shoot_simulation)
        btn_shoot_action.setToolTip("Dispara el proyectil y libera el mono al mismo tiempo. (Ctrl+Espacio)")
        
        # Pausar
        btn_pause_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause), "Pausar")
        btn_pause_action.triggered.connect(self._pause_simulation)
        btn_pause_action.setToolTip("Pausa la animación. (Ctrl+P)")
        
        # Reiniciar
        btn_reset_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop), "Reiniciar")
        btn_reset_action.triggered.connect(self._reset_simulation)
        btn_reset_action.setToolTip("Reinicia la simulación a las condiciones iniciales. (Ctrl+R)")
        
        toolbar.addSeparator()
        
        # Exportar CSV
        btn_csv_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton), "Exportar CSV")
        btn_csv_action.triggered.connect(self._export_trajectory)
        btn_csv_action.setToolTip("Exporta los datos físicos punto a punto de la simulación. (Ctrl+E)")
        
        # Reporte PDF
        btn_pdf_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView), "Reporte PDF")
        btn_pdf_action.triggered.connect(self._export_pdf)
        btn_pdf_action.setToolTip("Genera un reporte PDF con imágenes, parámetros e informe de la física. (Ctrl+G)")
        
        # Captura de pantalla
        btn_cap_action = toolbar.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogYesButton), "Capturar Imagen")
        btn_cap_action.triggered.connect(self._capture_simulation)
        btn_cap_action.setToolTip("Guarda la simulación visual como una imagen PNG. (Ctrl+I)")

    def _init_status_bar(self):
        """Inicializa la barra de estado e incluye la barra de progreso."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Barra de progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximumWidth(200)
        self.progress_bar.setToolTip("Progreso de simulación o generación del reporte.")
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        self.status_bar.showMessage("Listo")

    def _init_central_widgets(self):
        """Inicializa el diseño central responsivo de la interfaz utilizando Splitters."""
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(6, 6, 6, 6)
        
        # Splitter principal: divide [Panel Izquierdo] y [Zona Central/Derecha]
        splitter_main = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter_main)
        
        # 1. PANEL IZQUIERDO: Entrada de parámetros
        panel_left = self._create_parameters_panel()
        splitter_main.addWidget(panel_left)
        
        # Splitter secundario: divide [Lienzo + Gráficas] del [Panel Derecho de Resultados]
        splitter_center_right = QSplitter(Qt.Orientation.Horizontal)
        splitter_main.addWidget(splitter_center_right)
        
        # Zona Central (Lienzo, Gráficas y Historial en vertical)
        widget_center = QWidget()
        layout_center = QVBoxLayout(widget_center)
        layout_center.setContentsMargins(0, 0, 0, 0)
        
        # Tabs de simulación y de teoría
        self.tabs = QTabWidget()
        layout_center.addWidget(self.tabs)
        
        # Pestaña 1: Simulación interactiva (Lienzo 2D + Gráficas Matplotlib en vertical)
        tab_sim_widget = QWidget()
        tab_sim_layout = QVBoxLayout(tab_sim_widget)
        tab_sim_layout.setContentsMargins(4, 4, 4, 4)
        
        # Splitter vertical dentro de simulación para [Canvas de Simulación] y [Gráficos de Matplotlib]
        splitter_visuals = QSplitter(Qt.Orientation.Vertical)
        tab_sim_layout.addWidget(splitter_visuals)
        
        self.canvas_sim = SimulationCanvas(self.controller)
        self.canvas_plot = PlotCanvas(self.controller)
        
        splitter_visuals.addWidget(self.canvas_sim)
        splitter_visuals.addWidget(self.canvas_plot)
        splitter_visuals.setSizes([350, 300]) # Altura inicial sugerida
        
        self.tabs.addTab(tab_sim_widget, "Simulación y Gráficas")
        
        # Pestaña 2: Teoría física interactiva
        self.tab_theory = QTextBrowser()
        self.tab_theory.setHtml(THEORY_HTML)
        self.tabs.addTab(self.tab_theory, "Teoría Física")
        
        # Historial de simulaciones (Panel inferior de la zona central)
        panel_bottom = self._create_history_panel()
        layout_center.addWidget(panel_bottom)
        
        splitter_center_right.addWidget(widget_center)
        
        # 2. PANEL DERECHO: Resultados en tiempo real
        panel_right = self._create_results_panel()
        splitter_center_right.addWidget(panel_right)
        
        # Ajustar tamaños del Splitter Principal
        splitter_main.setSizes([260, 1020])
        splitter_center_right.setSizes([800, 220])

    def _create_parameters_panel(self) -> QWidget:
        """Crea el panel de configuración de parámetros (Panel Izquierdo)."""
        frame = QFrame()
        frame.setObjectName("panel_frame")
        layout = QVBoxLayout(frame)
        
        lbl_title = QLabel("PARÁMETROS FÍSICOS")
        lbl_title.setObjectName("title_label")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_title)
        
        form_layout = QFormLayout()
        
        # Validadores numéricos reales
        val_positive = QDoubleValidator(0.001, 10000.0, 4, self)
        val_positive.setNotation(QDoubleValidator.Notation.StandardNotation)
        
        val_angle = QDoubleValidator(0.0, 90.0, 4, self)
        val_angle.setNotation(QDoubleValidator.Notation.StandardNotation)

        # 1. Velocidad Inicial
        self.txt_v0 = QLineEdit(str(VELOCIDAD_INICIAL_DEFAULT))
        self.txt_v0.setValidator(val_positive)
        self.txt_v0.setToolTip("Velocidad de salida del proyectil en metros por segundo (v₀ > 0).")
        self.slider_v0 = QSlider(Qt.Orientation.Horizontal)
        self.slider_v0.setRange(1, 150)
        self.slider_v0.setValue(int(VELOCIDAD_INICIAL_DEFAULT))
        
        # 2. Ángulo
        self.txt_angle = QLineEdit(str(ANGULO_DEFAULT))
        self.txt_angle.setValidator(val_angle)
        self.txt_angle.setToolTip("Ángulo de inclinación del cañón en grados (0° a 90°).")
        self.slider_angle = QSlider(Qt.Orientation.Horizontal)
        self.slider_angle.setRange(0, 90)
        self.slider_angle.setValue(int(ANGULO_DEFAULT))
        
        # 3. Distancia al Árbol
        self.txt_distance = QLineEdit(str(DISTANCIA_MONO_DEFAULT))
        self.txt_distance.setValidator(val_positive)
        self.txt_distance.setToolTip("Distancia horizontal hasta la posición del mono (metros).")
        self.slider_distance = QSlider(Qt.Orientation.Horizontal)
        self.slider_distance.setRange(10, 300)
        self.slider_distance.setValue(int(DISTANCIA_MONO_DEFAULT))
        
        # 4. Altura del Mono
        self.txt_height = QLineEdit(str(ALTURA_MONO_DEFAULT))
        self.txt_height.setValidator(val_positive)
        self.txt_height.setToolTip("Altura inicial a la que se suspende el mono (metros).")
        self.slider_height = QSlider(Qt.Orientation.Horizontal)
        self.slider_height.setRange(5, 300)
        self.slider_height.setValue(int(ALTURA_MONO_DEFAULT))
        
        # 5. Gravedad
        self.txt_gravity = QLineEdit(str(GRAVEDAD_DEFAULT))
        self.txt_gravity.setValidator(val_positive)
        self.txt_gravity.setToolTip("Aceleración debido a la gravedad terrestre o de otros astros (m/s²).")
        self.slider_gravity = QSlider(Qt.Orientation.Horizontal)
        self.slider_gravity.setRange(1, 30)
        self.slider_gravity.setValue(int(GRAVEDAD_DEFAULT))
        
        # 6. Velocidad de Reproducción (Simulación)
        self.lbl_speed_val = QLabel("1.0x")
        self.slider_speed = QSlider(Qt.Orientation.Horizontal)
        self.slider_speed.setRange(1, 50)  # Equivalente a 0.1x a 5.0x
        self.slider_speed.setValue(10)
        self.slider_speed.setToolTip("Modifica la velocidad del tiempo físico en la animación.")
        
        # Añadir controles al formulario
        form_layout.addRow("Vel. Inicial v₀ (m/s):", self.txt_v0)
        form_layout.addRow("", self.slider_v0)
        form_layout.addRow("Ángulo θ (°):", self.txt_angle)
        form_layout.addRow("", self.slider_angle)
        form_layout.addRow("Distancia Mono D (m):", self.txt_distance)
        form_layout.addRow("", self.slider_distance)
        form_layout.addRow("Altura Mono H (m):", self.txt_height)
        form_layout.addRow("", self.slider_height)
        form_layout.addRow("Gravedad g (m/s²):", self.txt_gravity)
        form_layout.addRow("", self.slider_gravity)
        form_layout.addRow("Vel. Simulación:", self.lbl_speed_val)
        form_layout.addRow("", self.slider_speed)
        
        layout.addLayout(form_layout)
        layout.addSpacing(10)
        
        # Botón de Puntería Directa
        self.btn_aim = QPushButton("Apuntar al Mono")
        self.btn_aim.setToolTip("Calcula automáticamente el ángulo teórico exacto para apuntar directo al mono.")
        self.btn_aim.clicked.connect(self._aim_directly_at_monkey)
        layout.addWidget(self.btn_aim)
        
        layout.addStretch()
        
        # Conectar cambios de Slider -> TextBox
        self.slider_v0.valueChanged.connect(lambda v: self._update_textbox(self.txt_v0, v))
        self.slider_angle.valueChanged.connect(lambda v: self._update_textbox(self.txt_angle, v))
        self.slider_distance.valueChanged.connect(lambda v: self._update_textbox(self.txt_distance, v))
        self.slider_height.valueChanged.connect(lambda v: self._update_textbox(self.txt_height, v))
        self.slider_gravity.valueChanged.connect(lambda v: self._update_textbox(self.txt_gravity, v))
        self.slider_speed.valueChanged.connect(self._on_speed_slider_changed)
        
        # Conectar cambios de TextBox -> Slider (con validación de texto)
        self.txt_v0.editingFinished.connect(self._validate_all_inputs)
        self.txt_angle.editingFinished.connect(self._validate_all_inputs)
        self.txt_distance.editingFinished.connect(self._validate_all_inputs)
        self.txt_height.editingFinished.connect(self._validate_all_inputs)
        self.txt_gravity.editingFinished.connect(self._validate_all_inputs)
        
        return frame

    def _create_results_panel(self) -> QWidget:
        """Crea el panel de resultados en tiempo real e históricos (Panel Derecho)."""
        frame = QFrame()
        frame.setObjectName("panel_frame")
        layout = QVBoxLayout(frame)
        
        lbl_title = QLabel("RESULTADOS REAL-TIME")
        lbl_title.setObjectName("title_label")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_title)
        
        form_layout = QFormLayout()
        
        # Resultados dinámicos (Labels de visualización)
        self.res_time = QLabel("0.000 s")
        self.res_pos_x = QLabel("0.00 m")
        self.res_pos_y = QLabel("0.00 m")
        self.res_vx = QLabel("0.00 m/s")
        self.res_vy = QLabel("0.00 m/s")
        self.res_v_tot = QLabel("0.00 m/s")
        self.res_acc = QLabel("0.00 m/s²")
        self.res_max_h = QLabel("0.00 m")
        self.res_max_range = QLabel("0.00 m")
        self.res_aim_angle = QLabel("0.00°")
        self.res_status_monkey = QLabel("Suspendido")
        self.res_status_proj = QLabel("Listo")
        
        form_layout.addRow("Tiempo transcurrido:", self.res_time)
        form_layout.addRow("Posición X (Proy):", self.res_pos_x)
        form_layout.addRow("Posición Y (Proy):", self.res_pos_y)
        form_layout.addRow("Velocidad Vx:", self.res_vx)
        form_layout.addRow("Velocidad Vy:", self.res_vy)
        form_layout.addRow("Velocidad Total V:", self.res_v_tot)
        form_layout.addRow("Aceleración Ay:", self.res_acc)
        form_layout.addRow("Altura Máx (Proy):", self.res_max_h)
        form_layout.addRow("Alcance Máx (Teo):", self.res_max_range)
        form_layout.addRow("Ángulo Requerido:", self.res_aim_angle)
        form_layout.addRow("Estado del Mono:", self.res_status_monkey)
        form_layout.addRow("Estado Proyectil:", self.res_status_proj)
        
        layout.addLayout(form_layout)
        layout.addSpacing(10)
        
        # Indicador visual de alineación de colisión
        self.lbl_alignment = QLabel("Alineación Desconocida")
        self.lbl_alignment.setWordWrap(True)
        self.lbl_alignment.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alignment.setStyleSheet("font-weight: bold; padding: 6px; border-radius: 4px; background-color: #242435;")
        layout.addWidget(self.lbl_alignment)
        
        layout.addStretch()
        
        # Botones de control rápido abajo
        self.btn_shoot = QPushButton("Disparar")
        self.btn_shoot.setObjectName("btn_shoot")
        self.btn_shoot.clicked.connect(self._shoot_simulation)
        layout.addWidget(self.btn_shoot)
        
        self.btn_pause = QPushButton("Pausar")
        self.btn_pause.clicked.connect(self._pause_simulation)
        self.btn_pause.setEnabled(False)
        layout.addWidget(self.btn_pause)
        
        self.btn_reset = QPushButton("Reiniciar")
        self.btn_reset.setObjectName("btn_reset")
        self.btn_reset.clicked.connect(self._reset_simulation)
        layout.addWidget(self.btn_reset)
        
        return frame

    def _create_history_panel(self) -> QWidget:
        """Crea el panel del historial en formato tabla (Panel Inferior)."""
        frame = QFrame()
        frame.setObjectName("panel_frame")
        frame.setMaximumHeight(140)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(4, 4, 4, 4)
        
        lbl_title = QLabel("HISTORIAL DE SIMULACIONES DE LA SESIÓN")
        lbl_title.setStyleSheet("font-weight: bold; font-size: 11px; color: #CBA6F7;")
        layout.addWidget(lbl_title)
        
        self.table_history = QTableWidget()
        self.table_history.setColumnCount(10)
        self.table_history.setHorizontalHeaderLabels([
            "Corrida", "Fecha/Hora", "v₀ (m/s)", "Ángulo (°)", 
            "Distancia (m)", "Altura (m)", "Gravedad (m/s²)", 
            "Alcance Teo (m)", "Altura Máx (m)", "Resultado"
        ])
        self.table_history.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_history.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_history.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table_history)
        
        return frame

    # --- Gestión de Datos de Entrada y Sincronizaciones ---
    def _update_textbox(self, textbox: QLineEdit, value: int):
        """Actualiza el cuadro de texto a partir del movimiento de su slider."""
        textbox.blockSignals(True)
        textbox.setText(str(float(value)))
        textbox.blockSignals(False)
        self._sync_inputs_to_physics()

    def _on_speed_slider_changed(self, value: int):
        """Cambia el factor de velocidad de reproducción."""
        factor = value / 10.0
        self.lbl_speed_val.setText(f"{factor:.1f}x")
        self.controller.set_speed_factor(factor)

    def _validate_all_inputs(self):
        """Valida que los valores del cuadro de texto sean válidos y actualiza los sliders."""
        try:
            v0 = float(self.txt_v0.text())
            angle = float(self.txt_angle.text())
            dist = float(self.txt_distance.text())
            height = float(self.txt_height.text())
            g = float(self.txt_gravity.text())
            
            # Chequeo de rangos físicos y restricciones
            if v0 <= 0:
                raise ValueError("La velocidad inicial v₀ debe ser mayor a 0.")
            if not (0.0 <= angle <= 90.0):
                raise ValueError("El ángulo θ debe estar comprendido entre 0° y 90°.")
            if dist <= 0:
                raise ValueError("La distancia horizontal D debe ser positiva.")
            if height <= 0:
                raise ValueError("La altura inicial H del mono debe ser positiva.")
            if g <= 0:
                raise ValueError("La gravedad g debe ser positiva.")
                
            # Sincronizar Sliders
            self.slider_v0.blockSignals(True)
            self.slider_v0.setValue(int(v0))
            self.slider_v0.blockSignals(False)
            
            self.slider_angle.blockSignals(True)
            self.slider_angle.setValue(int(angle))
            self.slider_angle.blockSignals(False)
            
            self.slider_distance.blockSignals(True)
            self.slider_distance.setValue(int(dist))
            self.slider_distance.blockSignals(False)
            
            self.slider_height.blockSignals(True)
            self.slider_height.setValue(int(height))
            self.slider_height.blockSignals(False)
            
            self.slider_gravity.blockSignals(True)
            self.slider_gravity.setValue(int(g))
            self.slider_gravity.blockSignals(False)
            
            self._sync_inputs_to_physics()
            
        except ValueError as e:
            QMessageBox.critical(
                self, "Error de Validación de Parámetros", 
                f"Entrada inválida detectada:\n{str(e)}\n\nPor favor introduzca valores numéricos válidos en los límites.",
                QMessageBox.StandardButton.Ok
            )
            # Restaurar valores por defecto seguros
            self.txt_v0.setText(str(self.slider_v0.value()))
            self.txt_angle.setText(str(self.slider_angle.value()))
            self.txt_distance.setText(str(self.slider_distance.value()))
            self.txt_height.setText(str(self.slider_height.value()))
            self.txt_gravity.setText(str(self.slider_gravity.value()))

    def _sync_inputs_to_physics(self):
        """Transfiere los datos validados de la UI al controlador físico para previsualización."""
        v0 = float(self.txt_v0.text())
        angle = float(self.txt_angle.text())
        distance = float(self.txt_distance.text())
        height = float(self.txt_height.text())
        gravity = float(self.txt_gravity.text())
        
        self.controller.setup_simulation(v0, angle, distance, height, gravity)
        
        # Calcular ángulo teórico directo
        expected_angle = np.degrees(np.arctan2(height, distance))
        self.res_aim_angle.setText(f"{expected_angle:.2f}°")
        
        # Indicador de alineación para la colisión
        # El cazador le dará al mono siempre que esté apuntando directamente a él (ángulo real = ángulo esperado)
        if abs(angle - expected_angle) < 0.1:
            self.lbl_alignment.setText("¡DISPARO ALINEADO AL MONO!\n(Impacto Inevitable)")
            self.lbl_alignment.setStyleSheet(f"font-weight: bold; padding: 6px; border-radius: 4px; background-color: {COLORS['success']}; color: white;")
        else:
            self.lbl_alignment.setText("¡DISPARO DESALINEADO!\n(El proyectil fallará)")
            self.lbl_alignment.setStyleSheet(f"font-weight: bold; padding: 6px; border-radius: 4px; background-color: {COLORS['warning']}; color: black;")

    def _aim_directly_at_monkey(self):
        """Calcula el ángulo de apuntado directo y lo establece automáticamente."""
        distance = float(self.txt_distance.text())
        height = float(self.txt_height.text())
        expected_angle = np.degrees(np.arctan2(height, distance))
        
        self.txt_angle.setText(f"{expected_angle:.2f}")
        self._validate_all_inputs()

    # --- Controles de simulación ---
    def _shoot_simulation(self):
        """Disparar simulación."""
        self._validate_all_inputs()  # Una validación extra por seguridad
        self.controller.start()
        
    def _pause_simulation(self):
        """Pausa la animación."""
        self.controller.pause()
        
    def _reset_simulation(self):
        """Reinicia la simulación."""
        self.controller.reset()
        self.canvas_plot.reset_plots()
        self.progress_bar.setValue(0)

    def _on_status_changed(self, status: str):
        """Controla el estado de activación de controles según el estado del timer."""
        is_running = (status == "Ejecutando")
        
        # Habilitar/Deshabilitar botones
        self.btn_shoot.setEnabled(not is_running)
        self.btn_pause.setEnabled(is_running)
        self.btn_reset.setEnabled(True)
        
        # Deshabilitar parámetros mientras corre
        self.txt_v0.setEnabled(not is_running)
        self.slider_v0.setEnabled(not is_running)
        self.txt_angle.setEnabled(not is_running)
        self.slider_angle.setEnabled(not is_running)
        self.txt_distance.setEnabled(not is_running)
        self.slider_distance.setEnabled(not is_running)
        self.txt_height.setEnabled(not is_running)
        self.slider_height.setEnabled(not is_running)
        self.txt_gravity.setEnabled(not is_running)
        self.slider_gravity.setEnabled(not is_running)
        self.btn_aim.setEnabled(not is_running)

    def _on_collision(self):
        """Ejecuta rutinas cuando se confirma el impacto."""
        QMessageBox.information(
            self, "Colisión física", 
            f"¡Impacto Confirmado!\n\nEl proyectil golpeó al mono en t = {self.controller.t:.4f} s\n"
            f"en la posición X = {self.controller.sim_x_proj[-1]:.2f} m, Y = {self.controller.sim_y_proj[-1]:.2f} m.",
            QMessageBox.StandardButton.Ok
        )

    def _on_simulation_finished(self):
        """Ejecuta rutinas cuando termina la simulación física."""
        self._reload_history_table()
        # Colocar barra de progreso en 100%
        self.progress_bar.setValue(100)

    def _update_real_time_results(self):
        """Actualiza todos los valores informativos de la UI en base al frame físico actual."""
        if not self.controller.projectile:
             return
             
        t = self.controller.t
        px = self.controller.sim_x_proj[-1]
        py = self.controller.sim_y_proj[-1]
        vx = self.controller.sim_vx_proj[-1]
        vy = self.controller.sim_vy_proj[-1]
        v_tot = np.sqrt(vx**2 + vy**2)
        my = self.controller.sim_y_monkey[-1]
        
        self.res_time.setText(f"{t:.4f} s")
        self.res_pos_x.setText(f"{px:.2f} m")
        self.res_pos_y.setText(f"{py:.2f} m")
        self.res_vx.setText(f"{vx:.2f} m/s")
        self.res_vy.setText(f"{vy:.2f} m/s")
        self.res_v_tot.setText(f"{v_tot:.2f} m/s")
        self.res_acc.setText(f"-{self.controller.gravity:.2f} m/s²")
        self.res_max_h.setText(f"{self.controller.projectile.max_height():.2f} m")
        self.res_max_range.setText(f"{self.controller.projectile.max_range():.2f} m")
        
        # Actualizar barra de progreso física (respecto al tiempo de vuelo esperado)
        t_flight = self.controller.projectile.time_of_flight()
        if t_flight > 0:
            prog_val = min(100, int((t / t_flight) * 100))
            self.progress_bar.setValue(prog_val)
            
        # Estado del mono y proyectil
        if self.controller.state == "COLLISION":
            self.res_status_monkey.setText("¡IMPACTADO!")
            self.res_status_proj.setText("¡IMPACTO!")
        elif self.controller.state == "FINISHED":
            self.res_status_monkey.setText("Suelo (Salvo)")
            self.res_status_proj.setText("Suelo")
        elif self.controller.state == "RUNNING":
            self.res_status_monkey.setText("Cayendo...")
            self.res_status_proj.setText("En vuelo...")
        else:
            self.res_status_monkey.setText("Suspendido")
            self.res_status_proj.setText("Listo")

    def _reload_history_table(self):
        """Vuelve a cargar las filas del historial en la tabla."""
        self.table_history.setRowCount(0)
        for row, item in enumerate(self.controller.run_history):
            self.table_history.insertRow(row)
            self.table_history.setItem(row, 0, QTableWidgetItem(str(item["id"])))
            self.table_history.setItem(row, 1, QTableWidgetItem(item["timestamp"]))
            self.table_history.setItem(row, 2, QTableWidgetItem(f"{item['v0']:.2f}"))
            self.table_history.setItem(row, 3, QTableWidgetItem(f"{item['angle']:.2f}"))
            self.table_history.setItem(row, 4, QTableWidgetItem(f"{item['distance']:.2f}"))
            self.table_history.setItem(row, 5, QTableWidgetItem(f"{item['height']:.2f}"))
            self.table_history.setItem(row, 6, QTableWidgetItem(f"{item['gravity']:.2f}"))
            self.table_history.setItem(row, 7, QTableWidgetItem(f"{item['max_range']:.2f}"))
            self.table_history.setItem(row, 8, QTableWidgetItem(f"{item['max_height']:.2f}"))
            self.table_history.setItem(row, 9, QTableWidgetItem(item["result"]))

    # --- Exportaciones y Extras ---
    def _export_trajectory(self):
        """Exporta los datos punto a punto en formato CSV."""
        if not self.controller.sim_time_data or len(self.controller.sim_time_data) <= 1:
            QMessageBox.warning(self, "Exportar Datos", "No hay datos de simulación activa para exportar. Corra la simulación primero.")
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Datos de Trayectoria", "trayectoria_parabolica.csv", "CSV Files (*.csv)")
        if path:
            try:
                export_trajectory_to_csv(
                    self.controller.sim_time_data,
                    self.controller.sim_x_proj,
                    self.controller.sim_y_proj,
                    self.controller.sim_vx_proj,
                    self.controller.sim_vy_proj,
                    self.controller.sim_y_monkey,
                    self.controller.sim_vy_monkey,
                    path
                )
                QMessageBox.information(self, "Exportación Completa", f"Los datos de la trayectoria se han exportado correctamente a:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar", f"Ocurrió un error al guardar el archivo:\n{str(e)}")

    def _export_history(self):
        """Exporta el historial global de la sesión a CSV."""
        if not self.controller.run_history:
            QMessageBox.warning(self, "Exportar Historial", "El historial está vacío. Realice al menos una corrida física.")
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Historial de Simulaciones", "historial_simulaciones.csv", "CSV Files (*.csv)")
        if path:
            try:
                export_history_to_csv(self.controller.run_history, path)
                QMessageBox.information(self, "Exportación Completa", f"El historial de corridas se ha exportado correctamente a:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar", f"Ocurrió un error al guardar el historial:\n{str(e)}")

    def _capture_simulation(self):
        """Toma una captura de pantalla del lienzo visual de la simulación."""
        if not self.controller.projectile:
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Captura de Imagen", "captura_simulacion.png", "PNG Files (*.png)")
        if path:
            try:
                # Tomar captura del Canvas 2D
                pixmap = self.canvas_sim.grab()
                pixmap.save(path)
                QMessageBox.information(self, "Imagen Guardada", f"Lienzo guardado correctamente en:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Error de Captura", f"No se pudo guardar la imagen:\n{str(e)}")

    def _export_pdf(self):
        """Genera el reporte en formato PDF."""
        if not self.controller.projectile:
            QMessageBox.warning(self, "Generar Reporte", "Cargue o ejecute una simulación física primero.")
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Reporte Físico PDF", "reporte_mono_cazador.pdf", "PDF Files (*.pdf)")
        if path:
            self.progress_bar.setValue(20)
            self.status_bar.showMessage("Generando reporte PDF...")
            
            # Crear directorio temporal para las capturas del PDF si no existe
            temp_dir = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity", "scratch", "temp_img")
            os.makedirs(temp_dir, exist_ok=True)
            
            canvas_img = os.path.join(temp_dir, "temp_canvas.png")
            plots_img = os.path.join(temp_dir, "temp_plots.png")
            
            try:
                # 1. Guardar captura del canvas
                self.canvas_sim.grab().save(canvas_img)
                self.progress_bar.setValue(50)
                
                # 2. Guardar captura del canvas de Matplotlib
                self.canvas_plot.canvas.print_figure(plots_img, facecolor=COLORS["background"], edgecolor='none')
                self.progress_bar.setValue(70)
                
                # 3. Preparar parámetros y resultados
                expected_angle = np.degrees(np.arctan2(self.controller.height, self.controller.distance))
                params = {
                    "v0": self.controller.v0,
                    "angle": self.controller.angle,
                    "distance": self.controller.distance,
                    "height": self.controller.height,
                    "gravity": self.controller.gravity,
                    "angle_expected": expected_angle
                }
                
                res_str = "Impacto" if self.controller.state == "COLLISION" else "Sin impacto"
                results = {
                    "flight_time": self.controller.t,
                    "max_height": self.controller.projectile.max_height(),
                    "max_range": self.controller.projectile.max_range(),
                    "collision": res_str
                }
                
                # Generar el PDF
                generate_pdf_report(params, results, canvas_img, plots_img, path)
                self.progress_bar.setValue(100)
                self.status_bar.showMessage("Reporte PDF generado exitosamente.")
                
                # Limpiar temporales
                if os.path.exists(canvas_img):
                    os.remove(canvas_img)
                if os.path.exists(plots_img):
                    os.remove(plots_img)
                    
                QMessageBox.information(self, "Reporte PDF Generado", f"El reporte académico en PDF se generó con éxito en:\n{path}")
                
            except Exception as e:
                self.progress_bar.setValue(0)
                self.status_bar.showMessage("Error al generar PDF")
                QMessageBox.critical(self, "Error de Reporte", f"Ocurrió un error al compilar el reporte PDF:\n{str(e)}")

    def _reset_plots_zoom(self):
        """Restablece el zoom de los subplots de Matplotlib."""
        self.canvas_plot.reset_plots()
        self.status_bar.showMessage("Zoom de gráficos restaurado.")

    def _show_about_dialog(self):
        """Muestra el diálogo informativo 'Acerca de'."""
        QMessageBox.about(
            self, "Acerca de la Simulación",
            "Simulador de Movimiento Parabólico (Problema del Mono y el Cazador)\n\n"
            "Desarrollado con:\n"
            "- PySide6 (Interfaz Gráfica Qt)\n"
            "- Matplotlib (Representación de curvas físicas)\n"
            "- NumPy (Cálculo vectorial y matrices)\n"
            "- ReportLab (Generación de Informes en PDF)\n\n"
            "Software educativo con fines académicos y universitarios.\n"
            "Google DeepMind - Advanced Agentic Coding (2026)."
        )
