# reporte.py
# Genera el reporte PDF descargable. Todo se arma en memoria y se entrega al navegador de la
# persona: el servidor no guarda el PDF.
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

import cv2
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ACENTO = colors.HexColor("#8D6E63")


def _t(texto):
    """Texto seguro para Helvetica (Latin-1) y para el parser de Paragraph."""
    s = str(texto).encode("cp1252", "replace").decode("cp1252")
    return escape(s)


def generar_reporte_pdf(metricas_barras, cat_clinicas, texto_problemas, tipo_piel,
                        presupuesto, recomendaciones, zonas, img_mapa_bgr):
    estilos = {
        "titulo": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=ACENTO, spaceAfter=4),
        "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=9, leading=12, textColor=colors.grey, spaceAfter=10),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=17, spaceBefore=12, spaceAfter=5),
        "p": ParagraphStyle("p", fontName="Helvetica", fontSize=9.5, leading=13.5, spaceAfter=4),
        "chico": ParagraphStyle("c", fontName="Helvetica-Oblique", fontSize=8, leading=11, textColor=colors.grey),
    }

    def tabla(filas, anchos):
        t = Table(filas, colWidths=anchos)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ACENTO),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5EFEA")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDDDDD")),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return t

    s = []
    s.append(Paragraph("K-Beauty Tech: tu reporte de piel", estilos["titulo"]))
    s.append(Paragraph(f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilos["sub"]))

    s.append(Paragraph(f"<b>Tipo de piel:</b> {_t(tipo_piel)} &nbsp;&nbsp; <b>Presupuesto:</b> {_t(presupuesto)}", estilos["p"]))
    s.append(Paragraph(f"<b>Características identificadas:</b> {_t(texto_problemas)}", estilos["p"]))

    if img_mapa_bgr is not None:
        s.append(Paragraph("Mapa de calor por zonas", estilos["h2"]))
        ok, buf = cv2.imencode(".png", img_mapa_bgr)
        if ok:
            h, w = img_mapa_bgr.shape[:2]
            ancho = 3.2 * inch
            s.append(Image(BytesIO(buf.tobytes()), width=ancho, height=ancho * h / w))
        s.append(Paragraph("Colores relativos entre las zonas de tu propio rostro: rojo = la zona que más destaca, azul = la que menos.", estilos["chico"]))

    if zonas:
        filas = [["Zona", "Textura", "Enrojecimiento", "Atención global"]]
        for nombre, z in zonas.items():
            filas.append([_t(nombre), z["Textura"], z["Enrojecimiento"], z["Atención global"]])
        s.append(Spacer(1, 6))
        s.append(tabla(filas, [1.9 * inch, 1.4 * inch, 1.6 * inch, 1.6 * inch]))

    s.append(Paragraph("Métricas de tu piel", estilos["h2"]))
    filas = [["Métrica", "Valor"]] + [[_t(t), f"{v}%"] for t, v in metricas_barras]
    s.append(tabla(filas, [3.5 * inch, 3 * inch]))

    s.append(Paragraph("Informe por categorías", estilos["h2"]))
    for titulo, metrica, explicacion in cat_clinicas:
        s.append(Paragraph(f"<b>{_t(titulo)}</b>: {_t(metrica)} <font color='grey'>{_t(explicacion)}</font>", estilos["p"]))

    s.append(Paragraph("Tu rutina recomendada", estilos["h2"]))
    for problema, lista in (recomendaciones or {}).items():
        s.append(Paragraph(f"<b>Enfoque: {_t(problema)}</b>", estilos["p"]))
        for i, prod in enumerate(lista, 1):
            s.append(Paragraph(
                f"{i}. <b>{_t(prod['producto'])}</b> - {_t(prod['descripcion'])} "
                f"<i>Frecuencia: {_t(prod['frecuencia'])}. Certificación: {_t(prod['certificacion'])}.</i>",
                estilos["p"]))

    s.append(Spacer(1, 10))
    s.append(Paragraph(
        "Este reporte es orientativo y no sustituye la valoración de un dermatólogo. "
        "K-Beauty Tech no vende productos: las recomendaciones son una guía.", estilos["chico"]))

    buf = BytesIO()
    SimpleDocTemplate(buf, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                      topMargin=0.8 * inch, bottomMargin=0.8 * inch,
                      title="Reporte K-Beauty Tech").build(s)
    return buf.getvalue()
