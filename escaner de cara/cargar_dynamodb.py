# cargar_dynamodb.py
# Crea la tabla 'productos' en Amazon DynamoDB y carga los 30 productos de productos.json.
# Se ejecuta en AWS CloudShell (ya trae boto3 y las credenciales de tu sesión).
#   1) Sube productos.json y este archivo con Actions > Upload file
#   2) python3 cargar_dynamodb.py
import json
import boto3
from botocore.exceptions import ClientError

REGION = "us-east-1"          # N. Virginia (la región de tu consola)
TABLA = "productos"

dynamodb = boto3.resource("dynamodb", region_name=REGION)

try:
    tabla = dynamodb.create_table(
        TableName=TABLA,
        KeySchema=[{"AttributeName": "_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",   # pago por uso, sin capacidad fija
    )
    print("Creando tabla...")
    tabla.wait_until_exists()
except ClientError as e:
    if e.response["Error"]["Code"] == "ResourceInUseException":
        tabla = dynamodb.Table(TABLA)
        print("La tabla ya existe; se reutiliza.")
    else:
        raise

with open("productos.json", encoding="utf-8") as f:
    productos = json.load(f)

with tabla.batch_writer() as lote:
    for p in productos:
        lote.put_item(Item=p)

print(f"Cargados {len(productos)} productos en la tabla '{TABLA}' ({REGION}).")
