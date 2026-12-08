# calidad.py
# Control de calidad de la foto ANTES de analizarla: nitidez, iluminación y tamaño del rostro.
# Los umbrales están arriba para poder ajustarlos con fotos reales.
import cv2
import numpy as np

ANCHO_REF = 400            # el rostro se normaliza a este ancho antes de medir

NITIDEZ_BLOQUEO = 35       # varianza del Laplaciano: menos = muy borrosa
NITIDEZ_AVISO = 80
BRILLO_BLOQUEO_BAJO = 45   # media de gris (0-255): menos = muy oscura
BRILLO_AVISO_BAJO = 75
BRILLO_AVISO_ALTO = 205
BRILLO_BLOQUEO_ALTO = 230  # más = sobreexpuesta
SATURADOS_AVISO = 0.12     # fracción de píxeles quemados (>= 250)
DESIGUAL_AVISO = 40        # diferencia de brillo entre mitad izquierda y derecha
ROSTRO_MIN_PX = 120        # ancho mínimo del rostro en la foto original
ROSTRO_MIN_FRACCION = 0.08 # área del rostro / área de la foto


def evaluar_calidad(img_bgr, rostro_bgr):
    """
    Devuelve {'puntaje': 0-100, 'bloqueos': [...], 'avisos': [...], 'metricas': {...}}.
    'bloqueos' = problemas serios (la app sugiere repetir la foto); 'avisos' = mejorables.
    """
    bloqueos, avisos = [], []

    h, w = rostro_bgr.shape[:2]
    cara = cv2.resize(rostro_bgr, (ANCHO_REF, max(1, int(h * ANCHO_REF / w))), interpolation=cv2.INTER_AREA)
    gris = cv2.cvtColor(cara, cv2.COLOR_BGR2GRAY)

    nitidez = float(cv2.Laplacian(gris, cv2.CV_64F).var())
    brillo = float(np.mean(gris))
    saturados = float(np.mean(gris >= 250))
    mitad = gris.shape[1] // 2
    desigualdad = abs(float(np.mean(gris[:, :mitad])) - float(np.mean(gris[:, mitad:])))
    fraccion = (w * h) / float(img_bgr.shape[0] * img_bgr.shape[1])

    # Si la foto está muy oscura o quemada, la nitidez no se puede juzgar (falta o sobra contraste)
    luz_extrema = brillo < BRILLO_BLOQUEO_BAJO or brillo > BRILLO_BLOQUEO_ALTO
    if not luz_extrema:
        if nitidez < NITIDEZ_BLOQUEO:
            bloqueos.append("La foto está muy borrosa. Sostén firme el dispositivo y enfoca el rostro.")
        elif nitidez < NITIDEZ_AVISO:
            avisos.append("La foto está algo borrosa; el análisis puede perder precisión.")

    if brillo < BRILLO_BLOQUEO_BAJO:
        bloqueos.append("La foto está muy oscura. Ponte frente a una ventana o una luz clara.")
    elif brillo < BRILLO_AVISO_BAJO:
        avisos.append("Falta iluminación; busca luz natural de frente.")
    elif brillo > BRILLO_BLOQUEO_ALTO:
        bloqueos.append("La foto está sobreexpuesta (demasiada luz). Aléjate del foco directo.")
    elif brillo > BRILLO_AVISO_ALTO:
        avisos.append("Hay mucha luz; evita reflejos directos sobre el rostro.")

    if saturados > SATURADOS_AVISO:
        avisos.append("Hay zonas del rostro con brillo quemado (reflejos).")
    if desigualdad > DESIGUAL_AVISO:
        avisos.append("La luz es desigual (un lado más oscuro); colócate de frente a la fuente de luz.")
    if w < ROSTRO_MIN_PX or fraccion < ROSTRO_MIN_FRACCION:
        avisos.append("El rostro se ve pequeño o lejano; acércate para que ocupe más de la foto.")

    # Puntaje 0-100: nitidez y brillo pesan más; cada aviso o bloqueo resta puntos
    s_nitidez = min(nitidez / 150.0, 1.0)
    s_brillo = max(0.0, 1.0 - abs(brillo - 135) / 135.0)
    puntaje = int(round(100 * (0.5 * s_nitidez + 0.5 * s_brillo) - 8 * len(avisos) - 15 * len(bloqueos)))
    puntaje = max(0, min(100, puntaje))

    return {
        "puntaje": puntaje,
        "bloqueos": bloqueos,
        "avisos": avisos,
        "metricas": {
            "nitidez": round(nitidez, 1),
            "brillo": round(brillo, 1),
            "reflejos": round(saturados * 100, 1),
            "luz_desigual": round(desigualdad, 1),
            "ancho_rostro_px": int(w),
        },
    }
