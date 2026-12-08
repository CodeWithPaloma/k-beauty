# estadisticas.py
# Estadísticas ANÓNIMAS: solo contadores agregados en la tabla 'estadisticas_anonimas'.
# No se guarda foto, ni id de imagen, ni fecha por persona: nada que identifique a alguien.
#
# Tabla: partición 'id' (S), atributo 'conteo' (N). Ejemplos de id:
#   total#analisis   problema#Poros   problema#Ninguno   piel#Grasa
#
# Variables de entorno: USAR_DYNAMODB=1, AWS_REGION, TABLA_ESTADISTICAS
import os


def _activo():
    return os.environ.get("USAR_DYNAMODB", "0") == "1"


def _tabla():
    import boto3
    from botocore.config import Config

    cfg = Config(connect_timeout=3, read_timeout=5, retries={"max_attempts": 1})
    return boto3.resource(
        "dynamodb",
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
        config=cfg,
    ).Table(os.environ.get("TABLA_ESTADISTICAS", "estadisticas_anonimas"))


def _sumar(tabla, clave):
    # ADD es atómico: dos personas a la vez no se pisan el contador
    tabla.update_item(
        Key={"id": clave},
        UpdateExpression="ADD conteo :uno",
        ExpressionAttributeValues={":uno": 1},
    )


def registrar_analisis(texto_problemas):
    """Suma 1 al total y 1 por cada problema detectado."""
    if not _activo():
        return False
    try:
        tabla = _tabla()
        _sumar(tabla, "total#analisis")
        problemas = [p.strip() for p in str(texto_problemas).split(",") if p.strip()]
        if not problemas or problemas == ["Ninguno detectado"]:
            problemas = ["Ninguno"]
        for p in problemas:
            _sumar(tabla, f"problema#{p}")
        return True
    except Exception as e:
        print(f"No se pudo registrar la estadística: {e}")
        return False


def registrar_tipo_piel(tipo_piel):
    if not _activo() or not tipo_piel:
        return False
    try:
        _sumar(_tabla(), f"piel#{tipo_piel}")
        return True
    except Exception as e:
        print(f"No se pudo registrar el tipo de piel: {e}")
        return False


def leer_estadisticas():
    """Devuelve {'total': n, 'problemas': {...}, 'pieles': {...}} o None si no está disponible."""
    if not _activo():
        return None
    try:
        tabla = _tabla()
        items = []
        resp = tabla.scan()
        items.extend(resp.get("Items", []))
        while "LastEvaluatedKey" in resp:
            resp = tabla.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
            items.extend(resp.get("Items", []))
        out = {"total": 0, "problemas": {}, "pieles": {}}
        for it in items:
            tipo, _, nombre = str(it["id"]).partition("#")
            n = int(it.get("conteo", 0))
            if tipo == "total":
                out["total"] = n
            elif tipo == "problema":
                out["problemas"][nombre] = n
            elif tipo == "piel":
                out["pieles"][nombre] = n
        return out
    except Exception as e:
        print(f"No se pudieron leer las estadísticas: {e}")
        return None
