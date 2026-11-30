import json
import logging
from datetime import datetime, timezone
import boto3
from botocore.exceptions import ClientError
from config import (
    AWS_ACCESS_KEY_ID,
    AWS_DEFAULT_REGION,
    AWS_SECRET_ACCESS_KEY,
    AWS_SESSION_TOKEN,
    PREFIJO_PREDICCIONES,
    S3_BUCKET_NAME,
)

def crear_cliente_s3():
    return boto3.client("s3", 
                        region_name='us-east-1',
                        aws_access_key_id=AWS_ACCESS_KEY_ID,
                        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
                        aws_session_token=AWS_SESSION_TOKEN)


def crear_bucket(s3, bucket_name=S3_BUCKET_NAME):
    return s3.create_bucket(Bucket=bucket_name)


def subir_fichero(s3, local_path, s3_key, source, bucket_name=S3_BUCKET_NAME):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        s3.upload_file(
            Filename=local_path,
            Bucket=bucket_name,
            Key=s3_key,
            ExtraArgs={'Metadata':{"source": source, "ingestion_timestamp": ts}},
        )
        uri = f"s3://{bucket_name}/{s3_key}"
        logging.info("Subido fichero: %s", uri)
    except ValueError as e:
        print(e)
    return uri


def subir_json_memoria(s3, id_playa, payload, source, bucket_name=S3_BUCKET_NAME):
    ahora = datetime.now(timezone.utc)
    ts = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")
    particion = f"year={ahora.year}/month={ahora.month:02d}/day={ahora.day:02d}"
    nombre = f"pred_playa_{id_playa}_{ahora.strftime('%H%M%S')}.json"
    s3_key = f"{PREFIJO_PREDICCIONES}/{particion}/{nombre}"

    cuerpo = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=cuerpo,
        ContentType="application/json",
        Metadata={"source": source, "ingestion_timestamp": ts},
    )
    uri = f"s3://{bucket_name}/{s3_key}"
    logging.info("Subido JSON: %s", uri)
    return uri