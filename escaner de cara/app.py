# app.py
import streamlit as st
import cv2
import numpy as np
from analisis import procesar_analisis_completo, detectar_rostro
from recomendador import obtener_recomendaciones, fuente_catalogo
from chat import renderizar_chatbot
from almacen import guardar_diagnostico, actualizar_tipo_piel
from calidad import evaluar_calidad
from zonas import analizar_zonas, dibujar_mapa_calor, CAPAS
from reporte import generar_reporte_pdf
from estadisticas import registrar_analisis, registrar_tipo_piel, leer_estadisticas
import hashlib
from estilo import aplicar_estilo, encabezado

st.set_page_config(page_title="K-Beauty Tech", page_icon="✨", layout="wide")

aplicar_estilo()
encabezado()

# --- 1. CAPTURA DE IMAGEN ---
st.markdown("---")

# Menú de selección de origen de imagen
st.sidebar.header("📷 Fuente de Video / Cámara")
opcion_img = st.sidebar.radio(
    "Elige método de entrada:",
    ["Subir foto existente", "Cámara Web (Navegador)", "IP Webcam (Celular Wi-Fi)"]
)

imagen_procesada = None

if opcion_img == "Subir foto existente":
    archivo = st.file_uploader("Sube una foto frontal de tu rostro", type=["jpg", "jpeg", "png"])
    if archivo:
        np_arr = np.frombuffer(archivo.read(), np.uint8)
        imagen_procesada = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

elif opcion_img == "Cámara Web (Navegador)":
    foto = st.camera_input("Toma tu fotografía de frente")
    if foto:
        np_arr = np.frombuffer(foto.getvalue(), np.uint8)
        imagen_procesada = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

elif opcion_img == "IP Webcam (Celular Wi-Fi)":
    st.subheader("📱 Conexión a IP Webcam (Celular)")
    st.info("Modo local: asegúrate de que tu celular y laptop estén conectados a la misma red Wi-Fi.")

    ip_input = st.text_input("Ingresa la dirección IP dada por la app:", value="http://192.168.1.15:8080")

    if st.button("📸 Capturar Foto desde Celular"):
        url_stream = ip_input if ip_input.endswith("/video") else f"{ip_input.rstrip('/')}/video"
        with st.spinner("Conectando con la cámara del celular..."):
            cap = cv2.VideoCapture(url_stream)
            ret, frame = cap.read()
            cap.release()

            if ret and frame is not None:
                imagen_procesada = frame
                st.success("¡Imagen capturada con éxito desde el celular!")
            else:
                st.error("No se pudo obtener imagen desde la IP. Verifica la URL y que la app IP Webcam esté activa.")

# --- 2. ANÁLISIS FACIAL ---
if imagen_procesada is not None:
    st.markdown("---")
    rostro = detectar_rostro(imagen_procesada)
    cat_clinicas = metricas_barras = texto_problemas = None
    calidad = None
    if rostro is not None:
        # --- 2.0 CONTROL DE CALIDAD DE LA FOTO ---
        calidad = evaluar_calidad(imagen_procesada, rostro)
        st.subheader(" Control de calidad de la foto")
        st.metric("Calidad de la foto", f"{calidad['puntaje']}/100")
        for msg in calidad["bloqueos"]:
            st.error(msg)
        for msg in calidad["avisos"]:
            st.warning(msg)
        if not calidad["bloqueos"] and not calidad["avisos"]:
            st.success("La foto tiene buena nitidez e iluminación.")
        analizar = True
        if calidad["bloqueos"]:
            analizar = st.checkbox("Analizar de todos modos (los resultados pueden ser poco confiables)",
                                   key="forzar_analisis")
        if analizar:
            with st.spinner("Analyzing your picture..."):
                cat_clinicas, metricas_barras, texto_problemas = procesar_analisis_completo(rostro)

    if cat_clinicas is not None:
        # --- 2.1 GUARDADO TEMPORAL (24 h) EN DYNAMODB ---
        st.sidebar.markdown("---")
        guardar_ok = st.sidebar.checkbox(
            "Guardar mi análisis 24 horas (se borra solo)", value=True,
            help="Se guarda un recorte reducido de tu rostro y tus métricas. Pasadas 24 horas se elimina automáticamente."
        )
        if guardar_ok:
            huella = hashlib.sha256(imagen_procesada.tobytes()).hexdigest()
            if st.session_state.get("huella_guardada") != huella:
                st.session_state["id_imagen"] = guardar_diagnostico(rostro, metricas_barras, texto_problemas)
                st.session_state["huella_guardada"] = huella
            if st.session_state.get("id_imagen"):
                st.sidebar.caption(" Análisis guardado; se eliminará automáticamente en 24 horas.")

        # --- 2.2 ESTADÍSTICAS ANÓNIMAS (solo contadores: sin foto ni datos personales) ---
        sumar_stats = st.sidebar.checkbox(
            "Sumar a las estadísticas anónimas", value=True,
            help="Solo se suma +1 a contadores (por ejemplo, 'Poros'). No se guarda foto, ni nombre, ni nada que te identifique."
        )
        if sumar_stats:
            huella_est = hashlib.sha256(imagen_procesada.tobytes()).hexdigest()
            if st.session_state.get("huella_estadistica") != huella_est:
                registrar_analisis(texto_problemas)
                st.session_state["huella_estadistica"] = huella_est

        col_izq, col_der = st.columns(2)
        with col_izq:
            st.image(cv2.cvtColor(imagen_procesada, cv2.COLOR_BGR2RGB), use_container_width=True)
        with col_der:
            st.markdown("### Skin Metrics")
            for titulo, valor in metricas_barras:
                st.progress(valor / 100, text=f"**{titulo}** — {valor}%")

        with st.expander("Ver informe de las 5 categorías clínicas"):
            for titulo, metrica, explicacion in cat_clinicas:
                st.markdown(f"**{titulo}** — {metrica}")
                st.caption(explicacion)

        st.markdown("---")
        st.markdown("### You are here")
        st.info(f"**Identified characteristics:** {texto_problemas}")

        # --- 2.3 MAPA DE CALOR POR ZONAS ---
        st.markdown("---")
        st.subheader(" Mapa de calor por zonas")
        zonas, cara_norm = analizar_zonas(rostro)
        capa = st.radio("Capa del mapa:", CAPAS, horizontal=True, key="capa_mapa")
        col_mapa, col_tabla = st.columns(2)
        with col_mapa:
            st.image(cv2.cvtColor(dibujar_mapa_calor(cara_norm, zonas, capa), cv2.COLOR_BGR2RGB),
                     use_container_width=True)
        with col_tabla:
            st.dataframe(
                {"Zona": list(zonas.keys()),
                 "Textura": [z["Textura"] for z in zonas.values()],
                 "Enrojecimiento": [z["Enrojecimiento"] for z in zonas.values()],
                 "Atención global": [z["Atención global"] for z in zonas.values()]},
                hide_index=True, use_container_width=True)
        st.caption("Los colores son relativos entre las zonas de tu propio rostro (rojo = la zona que más destaca). "
                   "Es una guía visual, no un diagnóstico médico.")
        mapa_para_pdf = dibujar_mapa_calor(cara_norm, zonas, "Atención global")

        # --- 3. DIAGNÓSTICO / SELECCIÓN DE TIPO DE PIEL ---
        st.markdown("---")
        st.subheader(" Diagnóstico de Tipo de Piel")

        conoce_piel = st.radio(
            "¿Conoces tu tipo de piel?",
            ["Sí, ya sé mi tipo de piel", "No lo sé (Hacer test dermatológico)"],
            key="modo_tipo_piel"
        )

        tipo_piel_detectado = None

        if conoce_piel == "Sí, ya sé mi tipo de piel":
            tipo_piel_detectado = st.selectbox("Selecciona tu tipo de piel:", ["Grasa", "Mixta", "Seca"])
        else:
            st.warning("🔬 **Test de Diagnóstico Clínico (Método Bare-Face)**")

            with st.form("quiz_dermatologico"):
                st.markdown("**1. Transcurridos 30 minutos de lavar tu rostro sin aplicar producto, ¿qué sensación predomina?**")
                r1 = st.radio("Pregunta 1", [
                    "Tirantez o aspereza en todo el rostro.",
                    "Sensación cómoda en mejillas, pero brillo en zona T (frente/nariz).",
                    "Brillo evidente y sensación grasa en todo el rostro."
                ], key="q1", label_visibility="collapsed")

                st.markdown("**2. Al presionar papel absorbente sobre Zona T y mejillas:**")
                r2 = st.radio("Pregunta 2", [
                    "El papel sale totalmente limpio en ambas zonas.",
                    "El papel absorbe grasa en la Zona T, pero no en mejillas.",
                    "El papel absorbe grasa tanto en la Zona T como en mejillas."
                ], key="q2", label_visibility="collapsed")

                st.markdown("**3. Reacción visual de los poros bajo luz natural:**")
                r3 = st.radio("Pregunta 3", [
                    "Poros casi invisibles o superficie con descamación.",
                    "Poros visibles principalmente en nariz y frente.",
                    "Poros dilatados visibles en mejillas y zona T."
                ], key="q3", label_visibility="collapsed")

                if st.form_submit_button("Calcular Tipo de Piel"):
                    # Cada opción vale 0, 1 o 2 puntos según su posición
                    # (0 = tendencia seca, 1 = mixta, 2 = grasa).
                    opciones_q1 = ["Tirantez", "Sensación cómoda", "Brillo evidente"]
                    opciones_q2 = ["El papel sale", "El papel absorbe grasa en la Zona T", "El papel absorbe grasa tanto"]
                    opciones_q3 = ["Poros casi", "Poros visibles principalmente", "Poros dilatados"]

                    puntos = 0
                    for r, opciones in [(r1, opciones_q1), (r2, opciones_q2), (r3, opciones_q3)]:
                        for i, inicio in enumerate(opciones):
                            if r.startswith(inicio):
                                puntos += i

                    # Rango total: 0 a 6
                    if puntos <= 1:
                        st.session_state["resultado_piel"] = "Seca"
                    elif puntos <= 4:
                        st.session_state["resultado_piel"] = "Mixta"
                    else:
                        st.session_state["resultado_piel"] = "Grasa"

            if "resultado_piel" in st.session_state:
                tipo_piel_detectado = st.session_state["resultado_piel"]
                st.success(f" **Resultado Dermatológico:** Tu tipo de piel es **{tipo_piel_detectado}**")

        # --- 4. SELECCIÓN DE PRECIO Y RECOMENDACIÓN ---
        if tipo_piel_detectado:
            id_img = st.session_state.get("id_imagen")
            if id_img and st.session_state.get("tipo_guardado") != (id_img, tipo_piel_detectado):
                actualizar_tipo_piel(id_img, tipo_piel_detectado)
                st.session_state["tipo_guardado"] = (id_img, tipo_piel_detectado)
            if st.session_state.get("huella_estadistica") and \
               st.session_state.get("tipo_estadistica") != (st.session_state["huella_estadistica"], tipo_piel_detectado):
                registrar_tipo_piel(tipo_piel_detectado)
                st.session_state["tipo_estadistica"] = (st.session_state["huella_estadistica"], tipo_piel_detectado)
            st.markdown("---")
            st.subheader("💰 Selección de Presupuesto y Productos")

            presupuesto = st.select_slider(
                "Selecciona tu rango de presupuesto:",
                options=["Económico ($)", "Gama Media ($$)", "Alta Gama ($$$)"]
            )

            if st.button("Ver Productos Recomendados"):
                st.session_state["mostrar_productos"] = True

            if st.session_state.get("mostrar_productos", False):
                recomendaciones = obtener_recomendaciones(texto_problemas, presupuesto, tipo_piel_detectado)

                st.markdown(f"###  Rutina para Piel **{tipo_piel_detectado}** — **{presupuesto}**")
                st.caption(f"Fuente del catálogo: {fuente_catalogo()}")

                for problema, lista_opciones in recomendaciones.items():
                    st.markdown(f"####  Enfoque: **{problema}**")
                    for i, prod in enumerate(lista_opciones, 1):
                        with st.expander(f"{i}. {prod['producto']}"):
                            st.write(f"**Descripción:** {prod['descripcion']}")
                            st.write(f"**Frecuencia:** {prod['frecuencia']}")
                            st.caption(f" Certificación: {prod['certificacion']}")

                st.markdown("---")
                st.download_button(
                    "📄 Descargar mi reporte (PDF)",
                    data=generar_reporte_pdf(metricas_barras, cat_clinicas, texto_problemas, tipo_piel_detectado,
                                             presupuesto, recomendaciones, zonas, mapa_para_pdf),
                    file_name="reporte_k-beauty-tech.pdf",
                    mime="application/pdf",
                )

            # --- 5. CHATBOT INTEGRADO AL FINAL ---
            renderizar_chatbot(tipo_piel=tipo_piel_detectado)

    elif rostro is None:
        st.error("No se detectó un rostro claro. Usa una foto frontal, con buena iluminación y el rostro completo.")
    else:
        st.info("Mejora la foto según las recomendaciones de arriba, o marca 'Analizar de todos modos'.")

# --- ESTADÍSTICAS ANÓNIMAS DE LA COMUNIDAD ---
st.markdown("---")
with st.expander(" Estadísticas anónimas de la comunidad"):
    est = leer_estadisticas()
    if est is None:
        st.caption("Estadísticas no disponibles en este momento.")
    elif est["total"] == 0:
        st.caption("Aún no hay análisis registrados.")
    else:
        st.metric("Análisis realizados", est["total"])
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Características más frecuentes**")
            st.bar_chart(est["problemas"])
        with c2:
            st.markdown("**Tipos de piel**")
            st.bar_chart(est["pieles"])
        st.caption("Solo se cuentan totales anónimos: no se guarda ninguna foto ni dato personal.")
