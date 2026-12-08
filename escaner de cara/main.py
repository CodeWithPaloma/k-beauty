#Controlará la ejecución principal, la selección de la cámara, la lógica de autocaptura y la interfaz gráfica de OpenCV.
import cv2
import os
import urllib.request
from analisis import procesar_analisis_completo

# --- 1. DESCARGA AUTOMÁTICA DEL MODELO DE DETECCIÓN ---
archivo_xml = 'haarcascade_frontalface_default.xml'
if not os.path.exists(archivo_xml):
    print("Descargando clasificador HaarCascade...")
    url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
    urllib.request.urlretrieve(url, archivo_xml)

face_cascade = cv2.CascadeClassifier(archivo_xml)

# --- 2. SELECCIÓN DE CÁMARA ---
print("==========================================================")
print("  K-BEAUTY TECH | DIAGNÓSTICO INTEGRAL (MODULAR)          ")
print("==========================================================")
print("[1] Cámara integrada (0)")
print("[2] Webcam USB Externa (1)")
print("[3] Celular (IP Webcam)")

opcion = input("Ingresa tu opción (1, 2 o 3): ").strip()
cap = None

if opcion == '1':
    cap = cv2.VideoCapture(0)
elif opcion == '2':
    cap = cv2.VideoCapture(1)
elif opcion == '3':
    ip_usuario = input("\nIngresa la IP del celular (ej. 192.168.1.74:8080): ").strip()
    if not ip_usuario.startswith("http://"):
        ip_usuario = "http://" + ip_usuario
    cap = cv2.VideoCapture(f"{ip_usuario}/video")
    if not cap.isOpened():
        cap = cv2.VideoCapture(f"{ip_usuario}/videofeed")
else:
    cap = cv2.VideoCapture(0)

if not cap or not cap.isOpened():
    print("\n❌ ERROR: No se pudo conectar a la cámara.")
    exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# --- 3. BUCLE PRINCIPAL DE CAPTURA Y RENDERIZADO ---
analisis_congelado = False
cat_clinicas = []
metricas_barras = []
texto_problemas = ""
frames_centrados = 0 

COLOR_CYAN = (200, 220, 40) 
COLOR_AMARILLO = (0, 255, 255)

print("\n--- ESCÁNER LISTO ---")
while cap.isOpened():
    exito, imagen = cap.read()
    if not exito: break

    if opcion == '3': imagen = cv2.rotate(imagen, cv2.ROTATE_90_COUNTERCLOCKWISE)
    imagen = cv2.flip(imagen, 1)
    gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
    alto, ancho, _ = imagen.shape

    if not analisis_congelado:
        rostros = face_cascade.detectMultiScale(gris, scaleFactor=1.1, minNeighbors=4, minSize=(150, 150))
        rostro_valido = False

        if len(rostros) == 0:
            cv2.putText(imagen, "Buscando rostro...", (40, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
            frames_centrados = 0 

        for (x, y, w, h) in rostros:
            centro_x, centro_y = x + w // 2, y + h // 2
            es_centrado = abs(centro_x - ancho // 2) < 200 and abs(centro_y - alto // 2) < 200
            es_buen_tamano = w > 280 

            if es_centrado and es_buen_tamano:
                color, texto = (0, 255, 0), "¡Perfecto! Quedate quieta..."
                rostro_valido, face_roi = True, imagen[y:y+h, x:x+w]
            else:
                color, texto = (0, 255, 255), "Acercate y centra tu rostro en la pantalla"
                frames_centrados = 0 

            cv2.rectangle(imagen, (x, y), (x + w, y + h), color, 2)
            cv2.putText(imagen, texto, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        if rostro_valido:
            frames_centrados += 1
            if frames_centrados > 15:
                cat_clinicas, metricas_barras, texto_problemas = procesar_analisis_completo(face_roi)
                analisis_congelado = True
                frames_centrados = 0 

        cv2.putText(imagen, "K-BEAUTY TECH | SKIN DIAGNOSTIC SUITE", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_CYAN, 2)
        cv2.putText(imagen, "Autocaptura Activada", (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    else:
        # Fondo semitransparente para mejor legibilidad
        overlay = imagen.copy()
        cv2.rectangle(overlay, (0, 0), (ancho, alto), (0, 0, 0), -1)
        imagen = cv2.addWeighted(overlay, 0.5, imagen, 0.5, 0)

        # ---------------- COLUMNA IZQUIERDA (5 Categorías Clínicas) ----------------
        cv2.putText(imagen, "INFORME MULTI-CATEGORIA DE PIEL", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_AMARILLO, 2)
        y_izq = 100
        for titulo, metrica, explicacion in cat_clinicas:
            cv2.putText(imagen, f"> {titulo}", (30, y_izq), cv2.FONT_HERSHEY_SIMPLEX, 0.55, COLOR_AMARILLO, 2)
            cv2.putText(imagen, metrica, (30, y_izq + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(imagen, explicacion, (30, y_izq + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 220, 255), 1)
            y_izq += 75

        # ---------------- COLUMNA DERECHA (Reporte Fit y Barras) ----------------
        x_der = 620 
        cv2.putText(imagen, "--- REPORTE DE PIEL 100% FIT ---", (x_der, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_CYAN, 2)
        
        y_der = 100
        for titulo, valor_numerico in metricas_barras:
            cv2.putText(imagen, f"{titulo}: {valor_numerico}%", (x_der, y_der), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (230, 230, 230), 2)
            largo_barra = valor_numerico * 3 
            cv2.rectangle(imagen, (x_der + 210, y_der - 18), (x_der + 210 + largo_barra, y_der + 2), COLOR_CYAN, -1)
            y_der += 60

        cv2.putText(imagen, f"Problemas detectados: {texto_problemas}", (x_der, y_der + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

        # Instrucción inferior central
        cv2.putText(imagen, "Presiona [R] para reiniciar el escaneo", (ancho//2 - 150, alto - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow('K-Beauty Tech - Diagnostic Suite', imagen)

    tecla = cv2.waitKey(5) & 0xFF
    if tecla == 27: break
    elif tecla == ord('r') or tecla == ord('R'):
        analisis_congelado = False
        frames_centrados = 0

cap.release()
cv2.destroyAllWindows()