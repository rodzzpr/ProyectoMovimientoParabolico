"""
Módulo de exportación de datos y reportes.
Permite exportar simulaciones a CSV y generar reportes profesionales en formato PDF
utilizando ReportLab.
"""

import csv
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def export_trajectory_to_csv(times, x_p, y_p, vx_p, vy_p, y_m, vy_m, filepath: str):
    """
    Exporta los datos punto a punto de la simulación actual a un archivo CSV.
    Incluye tiempo, posición, velocidades y aceleraciones de proyectil y mono.
    """
    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "Tiempo (s)", 
            "Proyectil X (m)", "Proyectil Y (m)", 
            "Proyectil Vx (m/s)", "Proyectil Vy (m/s)", 
            "Mono X (m)", "Mono Y (m)", 
            "Mono Vy (m/s)"
        ])
        for i in range(len(times)):
            writer.writerow([
                f"{times[i]:.4f}",
                f"{x_p[i]:.4f}", f"{y_p[i]:.4f}",
                f"{vx_p[i]:.4f}", f"{vy_p[i]:.4f}",
                f"{x_p[0] + x_p[-1] * 0.0 if i == 0 else x_p[-1]:.4f}",  # Mono X constante (D)
                f"{y_m[i]:.4f}", f"{vy_m[i]:.4f}"
            ])

def export_history_to_csv(history_list: list[dict], filepath: str):
    """
    Exporta el historial de simulaciones realizadas durante la sesión a un archivo CSV.
    """
    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "ID", "Fecha/Hora", "Velocidad Inicial (m/s)", "Ángulo (°)", 
            "Distancia Mono (m)", "Altura Mono (m)", "Gravedad (m/s²)", 
            "Alcance Máx (m)", "Altura Máx (m)", "Tiempo Vuelo (s)", "Resultado"
        ])
        for item in history_list:
            writer.writerow([
                item.get("id", ""),
                item.get("timestamp", ""),
                f"{item.get('v0', 0.0):.2f}",
                f"{item.get('angle', 0.0):.2f}",
                f"{item.get('distance', 0.0):.2f}",
                f"{item.get('height', 0.0):.2f}",
                f"{item.get('gravity', 0.0):.2f}",
                f"{item.get('max_range', 0.0):.2f}",
                f"{item.get('max_height', 0.0):.2f}",
                f"{item.get('flight_time', 0.0):.2f}",
                item.get("result", "")
            ])

def generate_pdf_report(params: dict, results: dict, canvas_img_path: str, graph_img_path: str, filepath: str):
    """
    Genera un reporte PDF formal del experimento con ReportLab.
    Incluye parámetros, resultados, captura de la simulación, gráficos y conclusiones.
    """
    doc = SimpleDocTemplate(filepath, pagesize=letter,
                            rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Crear estilos personalizados para evitar conflictos
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1E1E2E'),
        alignment=1, # Centro
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'DocH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#3B82F6'),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#2A2A3C'),
        spaceAfter=8
    )

    header_cell_style = ParagraphStyle(
        'HeaderCell',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white
    )

    body_cell_style = ParagraphStyle(
        'BodyCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#2A2A3C')
    )

    # Encabezado del Documento
    story.append(Paragraph("Reporte Físico: Simulación del Mono y el Cazador", title_style))
    story.append(Paragraph(f"<b>Fecha de Generación:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(Spacer(1, 10))
    
    # Introducción
    intro_text = (
        "Este reporte resume el análisis físico y los resultados computacionales del experimento "
        "del Mono y el Cazador. El propósito del experimento es demostrar la independencia de los movimientos "
        "horizontal y vertical bajo la acción de la aceleración gravitatoria constante. Al soltarse el mono "
        "en caída libre al mismo instante del disparo, el proyectil colisiona con él independientemente de su velocidad inicial, "
        "dado que la gravedad desvía a ambos de su trayectoria ideal en la misma medida."
    )
    story.append(Paragraph(intro_text, body_style))
    story.append(Spacer(1, 10))
    
    # Tabla de Parámetros y Resultados
    story.append(Paragraph("Parámetros y Resultados Teóricos", h1_style))
    
    table_data = [
        [Paragraph("Parámetro de Entrada", header_cell_style), Paragraph("Valor", header_cell_style),
         Paragraph("Resultado Teórico", header_cell_style), Paragraph("Valor", header_cell_style)]
    ]
    
    param_keys = [
        ("Velocidad Inicial (v₀)", f"{params.get('v0', 0.0):.2f} m/s", "Tiempo de Vuelo", f"{results.get('flight_time', 0.0):.4f} s"),
        ("Ángulo de Disparo (θ)", f"{params.get('angle', 0.0):.2f}°", "Altura Máxima Proyectil", f"{results.get('max_height', 0.0):.2f} m"),
        ("Distancia al Árbol (D)", f"{params.get('distance', 0.0):.2f} m", "Alcance Máximo Teórico", f"{results.get('max_range', 0.0):.2f} m"),
        ("Altura Inicial Mono (H)", f"{params.get('height', 0.0):.2f} m", "Ángulo de Apunte Directo", f"{params.get('angle_expected', 0.0):.2f}°"),
        ("Aceleración Gravedad (g)", f"{params.get('gravity', 0.0):.2f} m/s²", "Impacto Confirmado", f"{results.get('collision', 'N/D')}")
    ]
    
    for pk in param_keys:
        table_data.append([
            Paragraph(pk[0], body_cell_style), Paragraph(pk[1], body_cell_style),
            Paragraph(pk[2], body_cell_style), Paragraph(pk[3], body_cell_style)
        ])
        
    t = Table(table_data, colWidths=[150, 100, 150, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E1E2E')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#F3F4F6'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D1D5DB'))
    ]))
    story.append(t)
    story.append(Spacer(1, 15))
    
    # Agregar Imágenes en KeepTogether para evitar saltos de página huérfanos
    img_elements = []
    img_elements.append(Paragraph("Evidencias Gráficas del Simulador", h1_style))
    
    # Verificar si existen los archivos de imagen antes de cargarlos
    if canvas_img_path and os.path.exists(canvas_img_path):
        img_elements.append(Paragraph("<b>Captura de la Simulación Visual:</b>", body_style))
        img_elements.append(Image(canvas_img_path, width=450, height=220))
        img_elements.append(Spacer(1, 10))
        
    if graph_img_path and os.path.exists(graph_img_path):
        img_elements.append(Paragraph("<b>Gráficas Físicas del Recorrido:</b>", body_style))
        img_elements.append(Image(graph_img_path, width=450, height=220))
        img_elements.append(Spacer(1, 10))
        
    story.append(KeepTogether(img_elements))
    story.append(Spacer(1, 10))
    
    # Fórmulas e Conclusiones
    conclusion_elements = []
    conclusion_elements.append(Paragraph("Fórmulas de Movimiento Utilizadas", h1_style))
    formula_text = (
        "• Posición horizontal: x(t) = v₀·cos(θ)·t <br/>"
        "• Posición vertical proyectil: y(t) = v₀·sin(θ)·t - ½g·t² <br/>"
        "• Caída libre del mono: y_mono(t) = H - ½g·t² <br/>"
        "• Condición de colisión en t_cruce = D / (v₀·cos(θ)): y(t_cruce) = y_mono(t_cruce) = H - ½g·t_cruce²"
    )
    conclusion_elements.append(Paragraph(formula_text, body_style))
    conclusion_elements.append(Spacer(1, 10))
    
    conclusion_elements.append(Paragraph("Conclusión del Experimento", h1_style))
    conclusion_text = (
        "Los resultados obtenidos confirman de manera rigurosa la teoría física clásica. "
        "Debido a la naturaleza aditiva de la aceleración constante, el movimiento parabólico de un proyectil "
        "se puede considerar como la superposición de un avance horizontal uniforme y una caída libre vertical. "
        "Dado que el mono cae libremente y el proyectil 'cae' respecto a su línea de puntería recta original "
        "en exactamente la misma proporción temporal (½g·t²), el impacto ocurre de forma inevitable si el proyectil "
        "cuenta con la suficiente energía de disparo para cruzar la distancia X antes de tocar el suelo."
    )
    conclusion_elements.append(Paragraph(conclusion_text, body_style))
    
    story.append(KeepTogether(conclusion_elements))
    
    # Compilar el PDF
    doc.build(story)
