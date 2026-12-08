# zonas.py
# Mapa de calor por zonas del rostro (frente, nariz, mejillas, barbilla).
# Para cada zona se miden con visión por computadora:
#   - Textura:        varianza del Laplaciano (convolución) dentro de la zona
#   - Enrojecimiento: diferencia R-G de la zona respecto al promedio de TODO el rostro
# Los colores del mapa son RELATIVOS entre zonas de la misma persona: muestran qué zonas
# destacan más, no un diagnóstico médico.
import cv2
import numpy as np

ANCHO = 400

# (y0, y1, x0, x1) como fracción del recorte del rostro
ZONAS = {
    "Frente":      (0.02, 0.28, 0.20, 0.80),
    "Nariz":       (0.36, 0.66, 0.40, 0.60),
    "Mejilla izq": (0.42, 0.76, 0.06, 0.38),
    "Mejilla der": (0.42, 0.76, 0.62, 0.94),
    "Barbilla":    (0.80, 0.99, 0.30, 0.70),
}
CAPAS = ["Atención global", "Textura", "Enrojecimiento"]


def _normalizar(rostro_bgr):
    h, w = rostro_bgr.shape[:2]
    if w == ANCHO:
        return rostro_bgr
    interp = cv2.INTER_AREA if w > ANCHO else cv2.INTER_CUBIC
    return cv2.resize(rostro_bgr, (ANCHO, max(1, int(h * ANCHO / w))), interpolation=interp)


def _caja(nombre, h, w):
    y0, y1, x0, x1 = ZONAS[nombre]
    return int(h * y0), int(h * y1), int(w * x0), int(w * x1)


def analizar_zonas(rostro_bgr):
    """Devuelve ({zona: {capa: 0-100}}, rostro normalizado a 400 px de ancho)."""
    cara = _normalizar(rostro_bgr)
    h, w = cara.shape[:2]
    gris = cv2.cvtColor(cara, cv2.COLOR_BGR2GRAY)
    laplaciano = cv2.Laplacian(gris, cv2.CV_64F)
    f = cara.astype(np.float32)
    rojez_px = f[:, :, 2] - f[:, :, 1]            # R - G por píxel
    rojez_cara = float(np.mean(rojez_px))

    resultados = {}
    for nombre in ZONAS:
        ys, ye, xs, xe = _caja(nombre, h, w)
        textura = float(np.clip(laplaciano[ys:ye, xs:xe].var() / 4, 0, 100))
        delta = float(np.mean(rojez_px[ys:ye, xs:xe]) - rojez_cara)
        rojez = float(np.clip(50 + delta * 4, 0, 100))
        resultados[nombre] = {
            "Textura": round(textura),
            "Enrojecimiento": round(rojez),
            "Atención global": round(0.5 * textura + 0.5 * rojez),
        }
    return resultados, cara


def dibujar_mapa_calor(cara_bgr, zonas, capa="Atención global"):
    """Superpone el mapa de calor de la capa elegida sobre el rostro y devuelve la imagen BGR."""
    h, w = cara_bgr.shape[:2]
    valores = {n: z[capa] for n, z in zonas.items()}
    lo, hi = min(valores.values()), max(valores.values())
    hi = max(hi, lo + 20)                          # evita exagerar diferencias diminutas

    mapa = np.zeros((h, w), np.float32)
    mascara = np.zeros((h, w), np.float32)
    for nombre in ZONAS:
        ys, ye, xs, xe = _caja(nombre, h, w)
        mapa[ys:ye, xs:xe] = (valores[nombre] - lo) / (hi - lo)
        mascara[ys:ye, xs:xe] = 1.0

    k = max(3, (w // 10) | 1)                      # kernel gaussiano impar: bordes suaves
    mapa = cv2.GaussianBlur(mapa, (k, k), 0)
    mascara = cv2.GaussianBlur(mascara, (k, k), 0)
    norm = np.where(mascara > 1e-3, mapa / np.maximum(mascara, 1e-3), 0)

    color = cv2.applyColorMap((np.clip(norm, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_JET)
    alpha = (0.55 * np.clip(mascara, 0, 1))[..., None]
    salida = (cara_bgr.astype(np.float32) * (1 - alpha) + color.astype(np.float32) * alpha).astype(np.uint8)

    for nombre in ZONAS:
        ys, ye, xs, xe = _caja(nombre, h, w)
        cv2.rectangle(salida, (xs, ys), (xe - 1, ye - 1), (255, 255, 255), 1)
        texto = f"{nombre} {valores[nombre]}"
        pos = (xs + 4, ys + 16)
        cv2.putText(salida, texto, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(salida, texto, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
    return salida
