# almacen.py
# Guarda cada análisis facial en la tabla 'resultados_diagnosticos' de DynamoDB
# con un temporizador de 24 horas (TTL): DynamoDB borra el registro solo.
#
# Variables de entorno (las mismas que ya usa recomendador.py):
#   USAR_DYNAMODB=1                  -> activa el guardado (si no, no hace nada)
#   AWS_REGION=us-east-1
#   TABLA_DIAGNOSTICOS=resultados_diagnosticos
import json
import os
import time
import uuid
from decimal import Decimal

import cv2

HORAS_VIGENCIA = 24
ANCHO_GUARDADO = 400      # la foto se reduce para caber de sobra en el límite de 400 KB por registro
CALIDAD_JPEG = 80


def _tabla():
    import boto3
    from botocore.config import Config

    cfg = Config(connect_timeout=3, read_timeout=5, retries={"max_attempts": 1})
    return boto3.resource(
        "dynamodb",
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
        config=cfg,
    ).Table(os.environ.get("TABLA_DIAGNOSTICOS", "resultados_diagnosticos"))


def _activo():
    return os.environ.get("USAR_DYNAMODB", "0") == "1"


def _codificar_jpeg(rostro_bgr):
    h, w = rostro_bgr.shape[:2]
    if w > ANCHO_GUARDADO:
        rostro_bgr = cv2.resize(rostro_bgr, (ANCHO_GUARDADO, max(1, int(h * ANCHO_GUARDADO / w))),
                                interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", rostro_bgr, [cv2.IMWRITE_JPEG_QUALITY, CALIDAD_JPEG])
    if not ok:
        raise ValueError("No se pudo codificar la imagen")
    return buf.tobytes()


def guardar_diagnostico(rostro_bgr, metricas_barras, texto_problemas):
    """
    Guarda foto (JPEG reducido) + métricas con expiración a las 24 h.
    Devuelve el id_imagen, o None si el guardado está apagado o falla
    (la app sigue funcionando aunque DynamoDB no responda).
    """
    if not _activo():
        return None
    try:
        ahora = int(time.time())
        id_imagen = uuid.uuid4().hex
        # boto3 no acepta float: se pasa por JSON a Decimal
        metricas = json.loads(json.dumps({t: v for t, v in metricas_barras}), parse_float=Decimal)
        _tabla().put_item(Item={
            "id_imagen": id_imagen,
            "creado_en": ahora,
            "expira_en": ahora + HORAS_VIGENCIA * 3600,   # atributo TTL (segundos Unix)
            "imagen": _codificar_jpeg(rostro_bgr),
            "metricas": metricas,
            "problemas": str(texto_problemas),
        })
        return id_imagen
    except Exception as e:
        print(f"No se pudo guardar el diagnóstico en DynamoDB: {e}")
        return None


def actualizar_tipo_piel(id_imagen, tipo_piel):
    """Agrega el tipo de piel al registro ya guardado (conserva su expiración)."""
    if not _activo() or not id_imagen:
        return
    try:
        _tabla().update_item(
            Key={"id_imagen": id_imagen},
            UpdateExpression="SET tipo_piel = :t",
            ConditionExpression="attribute_exists(id_imagen)",
            ExpressionAttributeValues={":t": tipo_piel},
        )
    except Exception as e:
        print(f"No se pudo actualizar el tipo de piel: {e}")


def leer_diagnostico(id_imagen):
    """
    Lee un registro. DynamoDB puede tardar hasta ~48 h en borrar un registro
    vencido, así que aquí se descarta por fecha: pasadas las 24 h ya no existe para la app.
    """
    if not _activo():
        return None
    item = _tabla().get_item(Key={"id_imagen": id_imagen}).get("Item")
    if not item or int(item["expira_en"]) <= int(time.time()):
        return None
    return item
