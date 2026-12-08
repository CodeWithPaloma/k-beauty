# chat.py
import os
import re
import streamlit as st
from recomendador import obtener_catalogo

_PALABRAS_VACIAS = {"de", "la", "el", "y", "con", "for", "the", "and", "in", "by"}


def _buscar_producto(prompt_low: str):
    """Devuelve el producto del catálogo cuyo nombre aparece (casi completo) en la pregunta."""
    palabras_prompt = set(re.findall(r"\w+", prompt_low))
    mejor, mejor_puntaje = None, 0.0
    for lista in obtener_catalogo().values():
        for prod in lista:
            claves = [
                w
                for w in re.findall(r"\w+", prod["producto"].lower())
                if w not in _PALABRAS_VACIAS
            ]
            if not claves:
                continue
            puntaje = sum(w in palabras_prompt for w in claves) / len(claves)
            if puntaje > mejor_puntaje:
                mejor, mejor_puntaje = prod, puntaje
    return mejor if mejor_puntaje >= 0.6 else None


def _resumen_catalogo(max_productos: int = 30) -> str:
    """Resume los productos del catálogo para dar contexto al modelo de IA."""
    lineas = []
    contador = 0
    for presupuesto, lista in obtener_catalogo().items():
        for prod in lista:
            if contador >= max_productos:
                break
            lineas.append(
                f"- [{presupuesto}] {prod['producto']} | Piel: {', '.join(prod['tipo_piel'])} "
                f"| Problema: {prod['problema']} | Uso: {prod['frecuencia']} "
                f"| Cert: {prod['certificacion']} | Info: {prod['descripcion']}"
            )
            contador += 1
    return "\n".join(lineas)


def _instrucciones_sistema(
    tipo_piel: str = None,
    texto_problemas: str = None,
    metricas_barras=None,
) -> str:
    partes = []
    if tipo_piel:
        partes.append(f"Tipo de piel: {tipo_piel}.")
    if texto_problemas:
        partes.append(f"Características detectadas: {texto_problemas}.")
    if metricas_barras:
        metricas_str = ", ".join(f"{nombre}: {valor}%" for nombre, valor in metricas_barras)
        partes.append(f"Métricas: {metricas_str}.")

    contexto_usuario = " ".join(partes) if partes else "Sin diagnóstico previo cargado."
    catalogo_txt = _resumen_catalogo()

    return (
        "Eres el Asistente Virtual de K-Beauty Tech, especializado en cuidado facial y rutina coreana. "
        "Responde siempre en español, de forma clara, cercana y práctica. Si el usuario escribe con "
        "errores de dedo (por ejemplo 'enrojecimiento'), interpreta su intención sin corregirlo de forma brusca.\n"
        "Lineamientos:\n"
        "1. Prioriza los productos del catálogo cuando recomiendes opciones o respondas sobre ellos.\n"
        "2. Incluye recordatorios básicos de seguridad (ej. usar protector solar de día, introducir "
        "activos como retinol o ácidos de forma gradual y realizar prueba de parche).\n"
        "3. Aclara brevemente que es orientación cosmética y no reemplaza a un dermatólogo.\n\n"
        f"Contexto del usuario: {contexto_usuario}\n\n"
        f"Catálogo disponible:\n{catalogo_txt}"
    )


def _es_enrojecimiento(texto_low: str) -> bool:
    return any(
        k in texto_low
        for k in ("enrojec", "rojez", "enroc", "roja", "rojas", "irritaci", "ardor")
    )


def _es_seguimiento_negativo(prompt_low: str) -> bool:
    return any(
        k in prompt_low
        for k in (
            "no se puede",
            "no hacer",
            "no usar",
            "no aplicar",
            "evitar",
            "prohibido",
            "que no",
            "qué no",
        )
    )


def _ultimo_mensaje_usuario(historial: list) -> str:
    if not historial:
        return ""
    # El último elemento suele ser el mensaje actual del usuario; buscamos el anterior si existe
    usuarios = [m.get("content", "") for m in historial if m.get("role") == "user"]
    if len(usuarios) >= 2:
        return usuarios[-2].lower()
    return ""


def _respuesta_respaldo(
    prompt: str, tipo_piel: str = None, historial: list = None
) -> str:
    """Respuesta local cuando no hay API key configurada o ocurre un error de conexión."""
    prompt_low = prompt.lower()
    prev_low = _ultimo_mensaje_usuario(historial or [])

    producto = _buscar_producto(prompt_low)
    if producto:
        return (
            f"**{producto['producto']}**: {producto['descripcion']} "
            f"Frecuencia de uso: {producto['frecuencia']}. "
            f"Certificación indicada en el catálogo: {producto['certificacion']}."
        )

    # Seguimiento de qué NO hacer según el turno anterior
    if _es_seguimiento_negativo(prompt_low) and _es_enrojecimiento(prev_low):
        return (
            "Para piel con **enrojecimiento**, conviene evitar:\n"
            "- Agua muy caliente al lavar el rostro.\n"
            "- Exfoliantes físicos agresivos (scrubs con gránulos) o frotar con fuerza la toalla.\n"
            "- Introducir varios activos fuertes a la vez (como ácidos exfoliantes o retinol) mientras la barrera esté sensible.\n"
            "- Productos con fragancias irritantes o alcohol secante en exceso.\n"
            "- Saltarte el protector solar de día (la radiación solar empeora el enrojecimiento)."
        )

    if _es_enrojecimiento(prompt_low):
        piel_txt = f" en piel **{tipo_piel}**" if tipo_piel else ""
        return (
            f"Para calmar el **enrojecimiento**{piel_txt}, enfócate en cuidar la barrera cutánea:\n"
            "- Usa un limpiador suave y sin resecar, y aplica ingredientes calmantes como **centella asiática**, pantenol o ceramidas.\n"
            "- Mantén una hidratación constante y usa **protector solar** todas las mañanas.\n"
            "- Si el enrojecimiento es persistente, doloroso o viene con brotes intensos, consúltalo con un dermatólogo."
        )

    if "poro" in prompt_low or "sebo" in prompt_low or "grasa" in prompt_low:
        return (
            "Para controlar el exceso de sebo y la apariencia de **poros**:\n"
            "- Limpia el rostro con suavidad sin caer en limpiezas agresivas que resequen y generen efecto rebote.\n"
            "- Ingredientes como **niacinamida** o exfoliantes suaves (como BHA en baja concentración, de forma gradual) suelen ayudar.\n"
            "- No olvides hidratar con texturas ligeras (gel o loción) y usar protector solar."
        )

    if "arruga" in prompt_low or "linea" in prompt_low or "línea" in prompt_low or "edad" in prompt_low:
        return (
            "Para líneas de expresión y cuidado antiedad:\n"
            "- El **protector solar** diario es la base para prevenir el fotoenvejecimiento.\n"
            "- Activos como **retinol** (de noche, poco a poco), **vitamina C** (de mañana) o péptidos/hidratantes ayudan a mejorar textura y elasticidad.\n"
            "- Introduce cualquier activo nuevo de forma gradual y haz prueba de parche."
        )

    if "retinol" in prompt_low:
        return (
            "El retinol es excelente para renovar la piel, pero introduce el producto "
            "progresivamente (1-2 veces por semana) y solo de noche. "
            "¡Nunca olvides tu protector solar de mañana!"
        )
    if "orden" in prompt_low or "rutina" in prompt_low:
        return (
            f"El orden coreano básico para piel {tipo_piel or 'general'} es: "
            "1. Limpiador -> 2. Tónico -> 3. Sérum/Ampoule -> 4. Crema hidratante -> "
            "5. Protector solar (solo de mañana)."
        )
    if "protector" in prompt_low or "spf" in prompt_low:
        return (
            "El protector solar es el paso más importante para prevenir manchas y envejecimiento. "
            "Úsalo todas las mañanas, como último paso, y reaplícalo si estás al sol varias horas."
        )
    if "vitamina c" in prompt_low:
        return (
            "La vitamina C ayuda a iluminar y a proteger del daño oxidativo. Úsala por la mañana, "
            "antes del protector solar, e introdúcela poco a poco si tu piel es sensible."
        )
    if "centella" in prompt_low or "cica" in prompt_low:
        return (
            "La centella asiática calma la piel irritada y ayuda a reparar la barrera cutánea. "
            "Es una buena opción si tu piel tiene enrojecimiento."
        )
    if "niacinamida" in prompt_low:
        return (
            "La Niacinamida ayuda a controlar el sebo, minimizar poros y unificar el tono. "
            "Es compatible con casi todos los ingredientes activos."
        )
    if "acido hialuronico" in prompt_low or "ácido hialurónico" in prompt_low:
        return (
            "El Ácido Hialurónico retiene la humedad. Aplícalo con la piel ligeramente húmeda "
            "tras el tónico para potenciar su hidratación."
        )

    info_piel = f" para tu tipo de piel **{tipo_piel}**" if tipo_piel else ""
    return (
        f"¡Entendido! Sobre '{prompt}'{info_piel}: te recomiendo priorizar fórmulas suaves, "
        "libres de fragancias sintéticas y siempre probar el producto en el cuello antes de "
        "usarlo en el rostro."
    )


def _llamar_gemini(historial: list, system_instruction: str):
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        contents = []
        for msg in historial[-10:]:
            rol = "model" if msg["role"] == "assistant" else "user"
            contents.append(
                types.Content(
                    role=rol,
                    parts=[types.Part.from_text(text=msg["content"])],
                )
            )

        resp = client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.6,
            ),
        )
        return resp.text.strip() if resp.text else None
    except Exception as e:
        print(f"[chat.py] Error con Gemini API: {e}")
        return None


def _llamar_openai(historial: list, system_instruction: str):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        mensajes = [{"role": "system", "content": system_instruction}]
        for msg in historial[-10:]:
            mensajes.append({"role": msg["role"], "content": msg["content"]})

        resp = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=mensajes,
            temperature=0.6,
        )
        content = resp.choices[0].message.content
        return content.strip() if content else None
    except Exception as e:
        print(f"[chat.py] Error con OpenAI API: {e}")
        return None


def responder_asistente(
    prompt: str,
    tipo_piel: str = None,
    texto_problemas: str = None,
    metricas_barras=None,
    historial: list = None,
) -> str:
    """
    Genera la respuesta del chatbot usando Gemini u OpenAI si hay API key configurada;
    si no, utiliza las reglas locales de respaldo.
    """
    conversacion = list(historial) if historial else [{"role": "user", "content": prompt}]
    if not conversacion or conversacion[-1].get("content") != prompt:
        conversacion.append({"role": "user", "content": prompt})

    system_instruction = _instrucciones_sistema(
        tipo_piel=tipo_piel,
        texto_problemas=texto_problemas,
        metricas_barras=metricas_barras,
    )

    proveedor = os.environ.get("CHAT_PROVIDER", "auto").lower()
    if proveedor == "gemini":
        respuesta = _llamar_gemini(conversacion, system_instruction) or _llamar_openai(
            conversacion, system_instruction
        )
    elif proveedor == "openai":
        respuesta = _llamar_openai(conversacion, system_instruction) or _llamar_gemini(
            conversacion, system_instruction
        )
    else:
        respuesta = _llamar_gemini(conversacion, system_instruction) or _llamar_openai(
            conversacion, system_instruction
        )

    return respuesta or _respuesta_respaldo(
        prompt, tipo_piel=tipo_piel, historial=conversacion
    )


def renderizar_chatbot(
    tipo_piel: str = None,
    texto_problemas: str = None,
    metricas_barras=None,
):
    """
    Renderiza la interfaz del chat dentro de Streamlit manteniendo el historial en sesión.
    """
    st.markdown("---")
    st.subheader("💬 Asistente Virtual K-Beauty")
    st.caption("Haz preguntas sobre tu rutina, orden de aplicación o ingredientes activos.")

    if "mensajes_chat" not in st.session_state:
        st.session_state.mensajes_chat = [
            {
                "role": "assistant",
                "content": "¡Hola! Soy tu consultor de skincare. ¿En qué puedo ayudarte hoy?",
            }
        ]

    for msg in st.session_state.mensajes_chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if user_input := st.chat_input("Escribe tu duda aquí (ej. ¿Cómo aplico el tónico?)..."):
        st.session_state.mensajes_chat.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)

        with st.spinner("Pensando..."):
            respuesta = responder_asistente(
                prompt=user_input,
                tipo_piel=tipo_piel,
                texto_problemas=texto_problemas,
                metricas_barras=metricas_barras,
                historial=st.session_state.mensajes_chat,
            )

        st.session_state.mensajes_chat.append({"role": "assistant", "content": respuesta})
        with st.chat_message("assistant"):
            st.write(respuesta)