# Contendrá únicamente la lógica matemática y de procesamiento de imagen para extraer las métricas y categorías de la piel.
import os
import cv2
import numpy as np

def detectar_rostro(img_bgr):
    """
    Detecta el rostro más grande con el clasificador en cascada Haar de OpenCV
    y devuelve el recorte (con un pequeño margen), o None si no hay rostro.
    """
    if not hasattr(cv2, "CascadeClassifier"):
        return img_bgr   # OpenCV sin cascadas (5.x): se analiza la imagen completa
    ruta = os.path.join(getattr(cv2, "data", None) and cv2.data.haarcascades or "",
                        "haarcascade_frontalface_default.xml")
    if not os.path.exists(ruta):
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "haarcascade_frontalface_default.xml")
    cascada = cv2.CascadeClassifier(ruta)
    if cascada.empty() or img_bgr is None or img_bgr.size == 0:
        return None

    gris = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    lado_min = max(60, min(gris.shape[:2]) // 6)
    rostros = cascada.detectMultiScale(gris, scaleFactor=1.1, minNeighbors=5,
                                       minSize=(lado_min, lado_min))
    if len(rostros) == 0:
        return None

    x, y, w, h = max(rostros, key=lambda r: r[2] * r[3])
    m = int(0.10 * w)
    H, W = img_bgr.shape[:2]
    return img_bgr[max(0, y - m):min(H, y + h + m), max(0, x - m):min(W, x + w + m)]


def normalizar_tamano(face_img, ancho=400):
    """Lleva el rostro a un ancho fijo para que las métricas no dependan de la resolución."""
    h, w = face_img.shape[:2]
    if w == ancho:
        return face_img
    interp = cv2.INTER_AREA if w > ancho else cv2.INTER_CUBIC
    return cv2.resize(face_img, (ancho, max(1, int(h * ancho / w))), interpolation=interp)


def mejorar_y_alinear_rostro(face_img, angulo_inclinacion=0.0):
    """
    Aplica operaciones matriciales para mejorar la resolución/nitidez (reducir pixelado)
    y alineación mediante transformación afín con validación de determinante.
    """
    h, w = face_img.shape[:2]

    # 1. INTERPOLACIÓN BICÚBICA MATRICIAL (Remuestreo para corregir pixelado)
    if h < 500 or w < 500:
        factor = 1.5
        face_img = cv2.resize(face_img, (0, 0), fx=factor, fy=factor, interpolation=cv2.INTER_CUBIC)
        h, w = face_img.shape[:2]

    # 2. CONVOLUCIÓN CON MATRIZ KERNEL 3x3 (Aumento de nitidez/enfoque de la piel)
    kernel_sharpen = np.array([
        [ 0, -1,  0],
        [-1,  5, -1],
        [ 0, -1,  0]
    ], dtype=np.float32)
    
    # Producto de convolución: multiplicación y suma de submatrices locales
    face_img = cv2.filter2D(face_img, -1, kernel_sharpen)

    # 3. TRANSFORMACIÓN AFÍN Y CÁLCULO DEL DETERMINANTE DE LA SUBMATRIZ 2x2
    centro = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(centro, angulo_inclinacion, 1.0)  # Matriz afín 2x3 [A | t]

    A_2x2 = M[:, :2]             # Submatriz lineal de transformación 2x2
    det_A = np.linalg.det(A_2x2)  # Determinante: det(A) = a11*a22 - a12*a21

    # VALIDACIÓN MATEMÁTICA: Si det(A) != 0, la matriz es no singular (invertible)
    if abs(det_A) > 1e-5:
        face_img = cv2.warpAffine(face_img, M, (w, h))

    return face_img


def procesar_analisis_completo(face_img):
    # --- TAMAÑO FIJO: las métricas no deben depender de la resolución de la foto ---
    face_img = normalizar_tamano(face_img)
    # La rugosidad se mide ANTES del filtro de nitidez, que inflaría el Laplaciano
    gris_base = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)

    # --- PASO PREVIO MATRICIAL: MEJORA DE RESOLUCIÓN Y ALINEACIÓN ---
    face_img = mejorar_y_alinear_rostro(face_img, angulo_inclinacion=0.0)

    h, w, _ = face_img.shape
    
    zona_t = face_img[0:int(h*0.45), int(w*0.25):int(w*0.75)]
    mejilla_izq = face_img[int(h*0.35):int(h*0.75), 0:int(w*0.35)]
    ojos = face_img[int(h*0.20):int(h*0.45), int(w*0.15):int(w*0.85)]
    mandibula = face_img[int(h*0.70):h, int(w*0.1):int(w*0.9)]

    # Cálculos base de visión artificial
    gray_t = cv2.cvtColor(zona_t, cv2.COLOR_BGR2GRAY) if zona_t.size > 0 else cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
    sebo = int(np.clip(np.mean(gray_t) * 0.6, 20, 95))
    
    gray_ojos = cv2.cvtColor(ojos, cv2.COLOR_BGR2GRAY) if ojos.size > 0 else gray_t
    ojeras = 100 - int(np.clip(np.mean(gray_ojos) * 0.65, 10, 90))
    
    laplacian = cv2.Laplacian(gris_base, cv2.CV_64F).var()
    rugosidad = int(np.clip(laplacian / 4, 15, 90))
    
    color_medio = cv2.mean(mejilla_izq if mejilla_izq.size > 0 else face_img)
    b, r = color_medio[0], color_medio[2]
    eritema = int(np.clip((r - b) * 2.5, 10, 90))
    
    edges = cv2.Canny(cv2.cvtColor(mandibula if mandibula.size > 0 else face_img, cv2.COLOR_BGR2GRAY), 50, 150)
    lineas = int(np.clip(np.mean(edges) * 3, 10, 85))

    # A) Las 5 Categorías Clínicas Detalladas
    cat_clinicas = [
        ("1. BROTES Y SEBO", f"Sebo/Poros en Zona T: {sebo}%", "(Acne, comedones y exceso de grasa)"),
        ("2. PIGMENTACION", f"Ojeras / Hiperpigmentacion: {ojeras}%", "(Manchas, melasma y tono desigual)"),
        ("3. TEXTURA / SECUELAS", f"Relieve Irregular: {rugosidad}%", "(Cicatrices de acne y descamacion)"),
        ("4. VASCULARIZACION", f"Eritema / Rojez: {eritema}%", "(Sensibilidad, rosacea y cuperosis)"),
        ("5. ENVEJECIMIENTO", f"Lineas / Flacidez: {lineas}%", "(Lozania, firmeza y arrugas)")
    ]

    # B) Las 4 Métricas Fit para Barras Visuales
    hidratacion = int(np.clip(100 - (rugosidad * 0.5 + sebo * 0.5), 10, 95))
    elasticidad = int(np.clip(100 - lineas, 10, 95))
    tez = int(np.clip(100 - ojeras, 10, 95))
    textura = int(np.clip(100 - rugosidad, 10, 95))

    metricas_barras = [
        ("Hidratacion", hidratacion),
        ("Elasticidad", elasticidad),
        ("Tez", tez),
        ("Textura", textura)
    ]

    # C) Detección Dinámica de Problemas
    problemas = []
    if lineas > 45: problemas.append("Arrugas")
    if sebo > 55: problemas.append("Poros")
    if eritema > 45: problemas.append("Enrojecimiento")
    texto_problemas = "Ninguno detectado" if not problemas else ", ".join(problemas)

    return cat_clinicas, metricas_barras, texto_problemas