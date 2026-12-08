# recomendador.py
"""
Módulo de recomendación de productos de Skincare (K-Beauty)
Certificados 100% Cruelty-Free y dermatológicamente probados.
"""

CATALOGO_PRODUCTOS = {
    "Económico ($)": [
        {
            "producto": "COSRX Low pH Good Morning Gel Cleanser",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Limpiador suave con BHA natural y aceite de árbol de té para equilibrar el sebo sin deshidratar.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatológicamente Probado"
        },
        {
            "producto": "Beauty of Joseon Relief Sun: Rice + Probiotics SPF50+",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Enrojecimiento",
            "descripcion": "Protector solar químico ligero rico en extractos fermentados de arroz para calmar la piel.",
            "frecuencia": "Diario (Mañana)",
            "certificacion": "Cruelty-Free & Dermatológicamente Probado"
        },
        {
            "producto": "SKIN1004 Madagascar Centella Ampoule",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Enrojecimiento",
            "descripcion": "100% Extracto de Centella Asiática pura para calmar la irritación y reparar la barrera cutánea.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Vegan"
        },
        {
            "producto": "Isntree Hyaluronic Acid Aqua Gel Cream",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Gel hidratante con 5 tipos de ácido hialurónico de rápida absorción sin dejar acabado graso.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Hypoallergenic"
        },
        {
            "producto": "Pyunkang Yul Essence Toner",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Tónico denso a base de raíz de astrágalo con alta concentración de antioxidantes.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Zero Irritation Certified"
        },
        {
            "producto": "Haruharu Wonder Black Rice Hyaluronic Toner Unscented",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Fórmula antienvejecimiento con arroz negro fermentado y ácido hialurónico libre de fragancias.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Vegan"
        },
        {
            "producto": "Purito Centella Unscented Serum",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Enrojecimiento",
            "descripcion": "Sérum con 49% de Centella, Niacinamida y Péptidos para barreras cutáneas comprometidas.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "COSRX Oil-Free Ultra-Moisturizing Lotion",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Loción fluida con 70% de savia de abedul para calmar la piel con congestión o brotes.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "BENTON Aloe BHA Skin Toner",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Tónico con Aloe Vera y Ácido Salicílico al 0.5% para exfoliación química suave diaria.",
            "frecuencia": "3-4 veces por semana (Noche)",
            "certificacion": "Cruelty-Free Certified"
        },
        {
            "producto": "Torriden DIVE-IN Low Molecular Hyaluronic Acid Soothing Gel",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Enrojecimiento",
            "descripcion": "Gel refrescante con complejo hialurónico molecular y alantoína para calmar el ardor.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Vegan"
        }
    ],
    "Gama Media ($$)": [
        {
            "producto": "Dear, Klairs Freshly Juiced Vitamin Drop",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Arrugas",
            "descripcion": "Sérum iluminador con Vitamina C pura (5%) que estimula la síntesis de colágeno.",
            "frecuencia": "Diario (Mañana con fotoprotección)",
            "certificacion": "Cruelty-Free & Hypoallergenic"
        },
        {
            "producto": "Round Lab Birch Juice Moisturizing Cream",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Enrojecimiento",
            "descripcion": "Crema rica en linfa de abedul y ácido hialurónico para hidratación prolongada de la barrera cutánea.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "COSRX Advanced Snail 96 Mucin Power Essence",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Arrugas",
            "descripcion": "Esencia regeneradora con 96% de mucina de caracol para reparar textura y densidad.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free (Zero Harm) & Derm Tested"
        },
        {
            "producto": "Beauty of Joseon Revive Serum: Ginseng + Snail Mucin",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Sérum antiedad formulado con agua de raíz de Ginseng al 63% para mejorar la elasticidad.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatológicamente Probado"
        },
        {
            "producto": "Dr. Ceuracle Vegan Kombucha Tea Essence",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Enrojecimiento",
            "descripcion": "Esencia bifásica desintoxicante cargada de probióticos de Té Kombucha.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Certified Vegan"
        },
        {
            "producto": "I'm From Honey Mask",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Mascarilla intensiva con 38.7% de miel natural de Jirisan para nutrir pieles deshidratadas.",
            "frecuencia": "2 veces por semana",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "Anua Heartleaf 77% Soothing Toner",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Tónico con 77% de extracto de Houttuynia Cordata para regular la producción sebácea.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Hypoallergenic"
        },
        {
            "producto": "Dear, Klairs Supple Preparation Unscented Toner",
            "tipo_piel": ["Seca", "Mixta", "Grasa"],
            "problema": "Enrojecimiento",
            "descripcion": "Tónico hidratante sin aceites esenciales que calma al instante pieles reactivas.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Vegan"
        },
        {
            "producto": "SKIN1004 Centella Poremizing Fresh Ampoule",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Sérum con sal rosa del Himalaya y péptidos para minimizar la apariencia de poros dilatados.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "AXIS-Y Dark Spot Correcting Glow Serum",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Arrugas",
            "descripcion": "Sérum con 5% Niacinamida y Escualano vegetal para unificar el tono cutáneo.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Certified Vegan"
        }
    ],
    "Alta Gama ($$$)": [
        {
            "producto": "Sulwhasoo First Care Activating Serum VI",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Sérum insignia de lujo impulsado por Ginseng fermentado para renovar la firmeza cutánea.",
            "frecuencia": "Diario (Primer paso tras la limpieza)",
            "certificacion": "Cruelty-Free & Clinical Derm Approved"
        },
        {
            "producto": "Sulwhasoo Concentrated Ginseng Renewing Cream Classic",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Crema antiedad rica en Ginsenomics™ concentrado para restaurar la densidad de la piel.",
            "frecuencia": "Diario (Noche)",
            "certificacion": "Cruelty-Free & Clinical Derm Approved"
        },
        {
            "producto": "Then I Met You Living Cleansing Balm",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Poros",
            "descripcion": "Bálsamo limpiador con aceite de espino amarillo para disolver grasa e impurezas profundas.",
            "frecuencia": "Diario (Noche - Primer Limpiador)",
            "certificacion": "Cruelty-Free & Dermatologist Tested"
        },
        {
            "producto": "Amorepacific Vintage Single Extract Essence",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Esencia antioxidante a base de té verde de Jeju fermentado naturalmente durante 100 días.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologist Tested"
        },
        {
            "producto": "Dr. Jart+ Ceramidin Skin-Barrier Serum Toner",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Enrojecimiento",
            "descripcion": "Sérum-tónico rico en 5 ceramidas esenciales y pantenol para reconstruir barreras dañadas.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "Laneige Cream Skin Cerapeptide Refiner",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Enrojecimiento",
            "descripcion": "Híbrido de tónico y crema formulado con péptidos y ceramidas para nutrición profunda.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Hypoallergenic Approved"
        },
        {
            "producto": "Hera Youth Radiance Cell Essence",
            "tipo_piel": ["Grasa", "Mixta", "Seca"],
            "problema": "Arrugas",
            "descripcion": "Esencia celular biológica diseñada para prevenir signos prematuros de envejecimiento.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologist Tested"
        },
        {
            "producto": "O HUI Age Recovery Skin Softener",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Tónico antiedad con Baby Collagen™ para reponer la pérdida de colágeno y elasticidad.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Clinical Tested"
        },
        {
            "producto": "IOPE Bio Conditioning Essence",
            "tipo_piel": ["Grasa", "Mixta"],
            "problema": "Poros",
            "descripcion": "Esencia biotecnológica con Bio-redox™ para refinar la textura y controlar los poros dilatados.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        },
        {
            "producto": "Donginbi 1899 Single Essence",
            "tipo_piel": ["Seca", "Mixta"],
            "problema": "Arrugas",
            "descripcion": "Esencia con 100% extracto de Ginseng Rojo para una regeneración celular intensiva.",
            "frecuencia": "Diario (Mañana y Noche)",
            "certificacion": "Cruelty-Free & Dermatologically Tested"
        }
    ]
}


import os

# ---------------------------------------------------------------
# Origen del catálogo: DynamoDB (nube) con respaldo local.
# Para usar DynamoDB, defina la variable de entorno USAR_DYNAMODB=1
# (en AWS, el rol LabRole da el permiso de lectura sin contraseñas).
# Si no está activada o algo falla, se usa CATALOGO_PRODUCTOS local.
# ---------------------------------------------------------------
_CACHE = {"catalogo": None, "fuente": "Local (diccionario Python)"}


def _leer_dynamodb():
    import boto3
    from botocore.config import Config

    cfg = Config(connect_timeout=3, read_timeout=5, retries={"max_attempts": 1})
    tabla = boto3.resource(
        "dynamodb",
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
        config=cfg,
    ).Table(os.environ.get("TABLA_PRODUCTOS", "productos"))

    items = []
    respuesta = tabla.scan()
    items.extend(respuesta.get("Items", []))
    while "LastEvaluatedKey" in respuesta:
        respuesta = tabla.scan(ExclusiveStartKey=respuesta["LastEvaluatedKey"])
        items.extend(respuesta.get("Items", []))
    if not items:
        raise ValueError("La tabla de productos está vacía")

    catalogo = {}
    for item in items:
        catalogo.setdefault(item["presupuesto"], []).append(item)
    return catalogo


def obtener_catalogo() -> dict:
    """Devuelve el catálogo agrupado por presupuesto (DynamoDB o local)."""
    if _CACHE["catalogo"] is not None:
        return _CACHE["catalogo"]
    if os.environ.get("USAR_DYNAMODB", "0") == "1":
        try:
            _CACHE["catalogo"] = _leer_dynamodb()
            _CACHE["fuente"] = "Amazon DynamoDB (nube)"
            return _CACHE["catalogo"]
        except Exception as e:
            print(f"DynamoDB no disponible, se usa el catálogo local: {e}")
    return CATALOGO_PRODUCTOS


def fuente_catalogo() -> str:
    obtener_catalogo()
    return _CACHE["fuente"]


def obtener_recomendaciones(texto_problemas: str, presupuesto: str, tipo_piel: str) -> dict:
    """
    Filtra la base de datos de productos basándose en el tipo de piel seleccionado/diagnostica,
    la gama de precios y los problemas identificados por la visión artificial.

    Args:
        texto_problemas (str): Cadena formateada con afecciones (ej: "Poros, Enrojecimiento").
        presupuesto (str): Opción seleccionada ("Económico ($)", "Gama Media ($$)", "Alta Gama ($$$)").
        tipo_piel (str): Tipo de piel determinado ("Grasa", "Mixta", "Seca").

    Returns:
        dict: Diccionario mapeado por problema detectado con la lista de productos recomendados.
    """
    cat_presupuesto = obtener_catalogo().get(presupuesto, [])
    
    # Extraer afecciones detectadas de la cadena de texto
    problemas_detectados = [p.strip() for p in texto_problemas.split(",") if p.strip() and p.strip() != "Ninguno detectado"]

    # Si no hay problemas clínicos severos detectados, se asigna 'Enrojecimiento' como cuidado de barrera
    if not problemas_detectados:
        problemas_detectados = ["Enrojecimiento"]

    resultados = {}

    for prob in problemas_detectados:
        coincidencias = []
        
        # 1. Búsqueda exacta (Coincide Tipo de Piel Y Problema)
        for prod in cat_presupuesto:
            if tipo_piel in prod["tipo_piel"] and prod["problema"] == prob:
                coincidencias.append(prod)
        
        # 2. Fallback: Si no hay coincidencia exacta para ese problema, buscar por Tipo de Piel
        if not coincidencias:
            for prod in cat_presupuesto:
                if tipo_piel in prod["tipo_piel"]:
                    coincidencias.append(prod)
                    if len(coincidencias) >= 2:
                        break

        resultados[prob] = coincidencias

    return resultados