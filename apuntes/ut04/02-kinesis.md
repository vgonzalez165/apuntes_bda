```
------------- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL Y BIG DATA -------------
---------------------------------------------------------------------------------

Módulo:                     BIG DATA APLICADO
Profesor:                   Víctor J. González
Unidad de Trabajo:          UT04. INGESTA DE DATOS EN ENTORNOS DISTRIBUIDOS
Apartado:                   2.- Ingesta en streaming con Amazon Kinesis
Resultados de aprendizaje:  RA1
```

# UT04. INGESTA DE DATOS EN ENTORNOS DISTRIBUIDOS

## 2.- Ingesta en streaming con Amazon Kinesis

### 2.1. Introducción a Amazon Kinesis

Cuando hablamos de ingesta de datos hay dos enfoques diferentes que se aplican a diferentes situaciones: procesamiento batch y procesamiento streaming. En la siguiente tabla se puedem ver las características de ambos:

| Aspecto                     | Procesamiento Batch (Lotes)                                           | Procesamiento Streaming (Continuo)                                   |
| :-------------------------- | :-------------------------------------------------------------------- | :------------------------------------------------------------------- |
| **Naturaleza de los datos** | **Datos acotados:** se acumulan archivos en S3 durante horas o días.  | **Datos continuos:** flujo ininterrumpido de eventos en tiempo real. |
| **Latencia**                | **Alta:** los resultados tardan minutos u horas en estar disponibles. | **Baja:** reacción en milisegundos o pocos segundos.                 |
| **Ejemplo típico**          | Informes nocturnos de ventas o cargas periódicas en AWS Glue.         | Telemetría IoT, detección de fraude o análisis de logs en directo.   |

La **idea clave** con la que te tienes que quedar es que en *streaming* no esperamos a tener un fichero cerrado; ingerimos y actuamos conforme van llegando los eventos.


**Amazon Kinesis** es el conjunto de servicios gestionados de AWS para **recopilar, procesar y analizar datos en streaming en tiempo real**. Permite ingerir gigabytes por segundo desde miles de orígenes sin administrar servidores ni infraestructura.

```text
+-----------------------+      +-----------------------+      +-----------------------+
|      PRODUCTORES      |      |    AMAZON KINESIS     |      |     CONSUMIDORES      |
|    Envían eventos     | ───> |  Buffer en streaming  | ───> |  Procesan / Almacenan |
+-----------------------+      +-----------------------+      +-----------------------+
| • Sensores IoT        |      | • Alta disponibilidad |      | • AWS Lambda          |
| • Aplicaciones / APIs |      | • Orden en secuencia  |      | • Data Firehose → S3  |
| • AWS CLI / SDK       |      | • Escalado por Shards |      | • Redshift/OpenSearch |
+-----------------------+      +-----------------------+      +-----------------------+
```

Amazon Kinesis no es un único servicio, sino que comprende una familia de servicios:

| Servicio                             | Función principal                                                                                                   |
| :----------------------------------- | :------------------------------------------------------------------------------------------------------------------ |
| **Kinesis Data Streams**             | Flujos de eventos en tiempo real con retención configurable (24 h – 365 días) y múltiples consumidores simultáneos. |
| **Amazon Data Firehose**             | Entrega automática (*serverless*) de flujos hacia Amazon S3, Redshift u OpenSearch sin programar código consumidor. |
| **Managed Service for Apache Flink** | Análisis continuo sobre *streams* usando SQL o aplicaciones de *streaming* con ventanas temporales.                 |
| **Kinesis Video Streams**            | Ingesta y procesamiento de vídeo y audio en tiempo real (cámaras IP, visión artificial).                            |


Algunos casos de uso habituales en Big Data son:

- **Telemetría IoT:** recoger lecturas continuas de temperatura, GPS o maquinaria industrial y generar alertas inmediatas.
- **Detección de fraude:** analizar pagos o accesos sospechosos en tiempo real mediante **AWS Lambda**.
- **Ingesta de logs y métricas:** capturar registros de servidores o aplicaciones y guardarlos agrupados en **Amazon S3**.
- **Analítica web (*Clickstream*):** seguir clics y navegación de usuarios para actualizar paneles en vivo.


### 2.2. Amazon Kinesis Data Streams

Un **Data Stream** es una tubería ordenada y persistente formada por uno o varios canales paralelos llamados **Shards**.

```text
+--------------------+      +--------------------+      +--------------------+
|    Productores     |      |    Data Stream     |      |    Consumidores    |
+--------------------+ ───> +--------------------+ ───> +--------------------+
| PutRecord          |      | Shard 0 (1 MB/s in)|      | AWS Lambda         |
| PutRecords         |      | Shard 1 (1 MB/s in)|      | Data Firehose      |
| (AWS CLI / SDK)    |      | Retención 24 h+    |      | Apps propias       |
+--------------------+      +--------------------+      +--------------------+
```

> **Múltiples consumidores independientes:** a diferencia de SQS, los registros **no se borran al leerse**; AWS Lambda y Amazon Data Firehose pueden consumir el mismo *stream* a la vez sin interferirse.

Algunos conceptos esenciales que tenemos que conocer son:

- **Shard (Partición):** unidad base de capacidad de un Data Stream. Cada Shard soporta hasta **1 MB/s o 1.000 registros/s de entrada** y **2 MB/s de lectura**.
- ***Partition Key*:** cadena enviada por el productor (por ejemplo, `sensor-01`) que determina a qué Shard va el registro y garantiza el orden dentro de dicho Shard.
- ***Sequence Number*:** identificador único y secuencial asignado automáticamente por Kinesis dentro del Shard.
- **Retención (*Retention*):** los registros permanecen disponibles desde **24 horas** (por defecto) hasta **365 días**, lo que permite releer el historial en caso necesario.

Por otro lado, si hablamos de los modos de capacidad, podemos hablar de *Provisioned* y de *On-Demand*

| Característica        | Provisioned (Aprovisionado)                                      | On-Demand (Bajo demanda)                                                  |
| :-------------------- | :--------------------------------------------------------------- | :------------------------------------------------------------------------ |
| **Gestión de Shards** | **Control manual:** tú defines cuántos Shards tiene el *stream*. | **Escalado automático:** AWS ajusta los Shards sin intervención.          |
| **Modelo de costes**  | **Coste predecible:** pagas por hora cada Shard aprovisionado.   | **Pago por uso:** pagas por GB ingeridos/leídos más tarifa base por hora. |
| **Cuándo usarlo**     | Tráfico estable o prácticas en **AWS Academy**.                  | Cargas impredecibles o con picos bruscos.                                 |

> **Recomendación en AWS Academy:** elige siempre el modo **Provisioned** con **`1` Shard** y elimina el *stream* al finalizar la práctica.

### Comparativa: Kinesis Data Streams vs. Amazon SQS

| Aspecto          | Amazon Kinesis Data Streams                                  | Amazon SQS (Apartado 1)                                                       |
| :--------------- | :----------------------------------------------------------- | :---------------------------------------------------------------------------- |
| **Persistencia** | Conserva los datos de 24 h a 365 días sin borrarlos al leer. | **Cola de consumo único:** cuando un consumidor procesa el mensaje, lo borra. |
| **Lectores**     | **Múltiples lectores** simultáneos sobre el mismo historial. | **Desacoplo punto a punto** para colas de trabajo o DLQ de Lambda.            |
| **Ordenación**   | **Orden estricto** por *Partition Key* dentro de cada Shard. | No pensado para reprocesar historial por múltiples sistemas.                  |

### Equivalencia conceptual: Amazon Kinesis vs. Apache Kafka

Aunque en AWS trabajamos con **Amazon Kinesis**, el estándar *open source* más extendido en la industria es **Apache Kafka** (disponible en AWS de forma gestionada como **Amazon MSK**). Sus conceptos principales son directamente equivalentes:

| Concepto                    | Amazon Kinesis Data Streams                          | Apache Kafka (y Amazon MSK)                        |
| :-------------------------- | :--------------------------------------------------- | :------------------------------------------------- |
| **Flujo lógico**            | **Stream**                                           | **Topic**                                          |
| **Unidad de paralelismo**   | **Shard** (`1 MB/s` entrada, `2 MB/s` salida)        | **Partition**                                      |
| **Clave de ordenación**     | **Partition Key**                                    | **Key**                                            |
| **Lectores independientes** | Varios consumidores / *Enhanced Fan-Out*             | **Consumer Groups**                                |
| **Gestión**                 | Servicio 100 % gestionado sin servidores ni brókeres | Estándar *open source* (*on-premise* o Amazon MSK) |

> **Equivalencia clave:** si entiendes *Streams*, *Shards* y *Partition Keys* en Kinesis, ya dominas la base conceptual de **Apache Kafka**.

---

### Práctica guiada: Data Stream en consola y AWS CLI

#### Paso 1: Crear un Data Stream (`stream-sensores-bda`)

**Desde la consola de AWS:**
1. En el buscador superior escribe **Kinesis** y entra en **Amazon Kinesis**.
2. Ve a **Data streams → Create data stream**.
3. Introduce **Data stream name:** `stream-sensores-bda`.
4. En **Capacity mode**, selecciona **Provisioned** e indica **Provisioned shards:** `1`.
5. Pulsa **Create data stream** y espera unos segundos a que su estado pase a **Active**.

**Desde AWS CLI (CloudShell):**
```bash
# Crear el stream en modo Provisioned con 1 Shard
aws kinesis create-stream \
  --stream-name stream-sensores-bda \
  --shard-count 1 \
  --stream-mode-details StreamMode=PROVISIONED \
  --region $AWS_REGION

# Comprobar que el estado ha pasado a ACTIVE
aws kinesis describe-stream-summary \
  --stream-name stream-sensores-bda \
  --query 'StreamDescriptionSummary.{Name:StreamName,Status:StreamStatus,Shards:OpenShardCount,RetentionHours:RetentionPeriodHours}' \
  --region $AWS_REGION
```

#### Paso 2: Enviar registros JSON desde AWS CloudShell

El comando `aws kinesis put-record` envía un registro individual al *stream* indicando su `--partition-key`. Con `--cli-binary-format raw-in-base64-out` puedes pasar el JSON directamente en texto plano sin codificarlo antes en Base64:

```bash
aws kinesis put-record \
  --stream-name stream-sensores-bda \
  --partition-key sensor-01 \
  --cli-binary-format raw-in-base64-out \
  --data '{"sensor":"sensor-01","temp":24.5}' \
  --region $AWS_REGION
```

La respuesta devuelve el `ShardId` (`shardId-000000000000`) y el `SequenceNumber` asignado. Puedes enviar otro registro de prueba cambiando el valor:

```bash
aws kinesis put-record \
  --stream-name stream-sensores-bda \
  --partition-key sensor-02 \
  --cli-binary-format raw-in-base64-out \
  --data '{"sensor":"sensor-02","temp":27.8}' \
  --region $AWS_REGION
```

#### Paso 3: Inspeccionar los registros almacenados

**Desde la consola de AWS (*Data viewer*):**
1. Entra en **Amazon Kinesis → Data streams → `stream-sensores-bda`**.
2. Abre la pestaña **Data viewer**.
3. En **Shard**, selecciona `shardId-000000000000`.
4. En **Starting position**, selecciona **Trim horizon** (lee desde el registro más antiguo disponible en el Shard).
5. Pulsa **Get records** para ver en la tabla inferior el `Sequence number`, `Partition key` y el JSON en `Data`.

**Desde AWS CLI:**
```bash
# 1. Obtener un iterador de lectura desde el inicio del Shard (TRIM_HORIZON)
ITERATOR=$(aws kinesis get-shard-iterator \
  --stream-name stream-sensores-bda \
  --shard-id shardId-000000000000 \
  --shard-iterator-type TRIM_HORIZON \
  --region $AWS_REGION \
  --query 'ShardIterator' --output text)

# 2. Leer los registros (el campo Data viene codificado en Base64)
aws kinesis get-records \
  --shard-iterator "$ITERATOR" \
  --region $AWS_REGION
```

*(Para ver el texto decodificado en consola puedes filtrar el `Data` con `base64 -d`, por ejemplo: `echo "eyJzZW5zb3IiOiJzZW5zb3ItMDEiLCJ0ZW1wIjoyNC41fQ==" | base64 -d`).*

---

## 2.3. Integración con AWS Lambda

**AWS Lambda** puede conectarse a un Kinesis Data Stream mediante un ***Event Source Mapping*** para procesar los registros automáticamente en cuanto llegan:

- **Sondeo automático:** el servicio Lambda lee el *stream* de forma continua sin que tengas que programar bucles ni administrar servidores.
- **Procesamiento por lotes (*Batch size*):** agrupa varios eventos (por ejemplo, `10` o `100`) en una única invocación dentro de la lista `event['Records']`.
- **Codificación en Base64:** cada registro llega en `record['kinesis']['data']` codificado en **Base64**, por lo que debe decodificarse en Python.

### Código Python para decodificar eventos de Kinesis

```python
import base64
import json

def lambda_handler(event, context):
    for record in event['Records']:
        payload_b64 = record['kinesis']['data']
        texto = base64.b64decode(payload_b64).decode('utf-8')
        dato = json.loads(texto)
        print(f"Recibido -> Sensor: {dato['sensor']} | Temp: {dato['temp']}")
        if dato.get('temp', 0) > 30:
            print("ALERTA: Temperatura alta detectada")
    return {'statusCode': 200}
```

---

### Práctica guiada: Consumir el stream con AWS Lambda (Consola y AWS CLI)

#### Paso 1: Crear la función `lambda-kinesis-bda`

**Desde la consola de AWS:**
1. Ve a **AWS Lambda → Funciones → Crear función → Crear desde cero**.
2. Introduce **Nombre de la función:** `lambda-kinesis-bda` y selecciona **Python**.
3. En **Cambiar el rol de ejecución predeterminado**, marca **Usar otro rol** y selecciona **`LabRole`** (ya incluye permisos para leer de Kinesis y escribir en CloudWatch).
4. Pega el código Python anterior en `lambda_function.py` y pulsa **Deploy**.

**Desde AWS CLI:**
```bash
cat << 'EOF' > lambda_function.py
import base64
import json

def lambda_handler(event, context):
    for record in event['Records']:
        payload_b64 = record['kinesis']['data']
        texto = base64.b64decode(payload_b64).decode('utf-8')
        dato = json.loads(texto)
        print(f"Recibido -> Sensor: {dato['sensor']} | Temp: {dato['temp']}")
        if dato.get('temp', 0) > 30:
            print("ALERTA: Temperatura alta detectada")
    return {'statusCode': 200}
EOF

zip lambda_kinesis.zip lambda_function.py

aws lambda create-function \
  --function-name lambda-kinesis-bda \
  --runtime python3.12 \
  --role "$ROLE_ARN" \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda_kinesis.zip \
  --region $AWS_REGION
```

#### Paso 2: Agregar Kinesis como desencadenador (*Trigger*)

**Desde la consola de AWS:**
1. Dentro de `lambda-kinesis-bda`, pulsa **Agregar desencadenador** (*Add trigger*).
2. Selecciona **Kinesis**.
3. Configura:
   - **Kinesis stream:** `stream-sensores-bda`
   - **Batch size:** `10`
   - **Starting position:** `Latest` (procesa solo los registros nuevos que lleguen a partir de este momento).
4. Pulsa **Agregar** y comprueba en el diagrama general que el desencadenador aparece en estado **Enabled**.

**Desde AWS CLI:**
```bash
STREAM_ARN=$(aws kinesis describe-stream-summary \
  --stream-name stream-sensores-bda \
  --query 'StreamDescriptionSummary.StreamARN' \
  --output text --region $AWS_REGION)

ESM_UUID=$(aws lambda create-event-source-mapping \
  --function-name lambda-kinesis-bda \
  --event-source-arn "$STREAM_ARN" \
  --batch-size 10 \
  --starting-position LATEST \
  --region $AWS_REGION \
  --query 'UUID' --output text)

echo "EventSourceMapping UUID: $ESM_UUID"
```

#### Paso 3: Probar el flujo y revisar los logs en CloudWatch

Envía un nuevo registro con temperatura superior a 30 °C desde CloudShell:
```bash
aws kinesis put-record \
  --stream-name stream-sensores-bda \
  --partition-key sensor-01 \
  --cli-binary-format raw-in-base64-out \
  --data '{"sensor":"sensor-01","temp":34.2}' \
  --region $AWS_REGION
```

**Comprobar la salida:**
- **En consola:** ve a `lambda-kinesis-bda` → pestaña **Monitorear → Ver registros de CloudWatch** y abre el último flujo para ver `Recibido -> Sensor: sensor-01 | Temp: 34.2` y `ALERTA: Temperatura alta detectada`.
- **En AWS CLI:**
```bash
aws logs tail /aws/lambda/lambda-kinesis-bda --since 10m --region $AWS_REGION
```

---

## 2.4. Amazon Data Firehose

**Amazon Data Firehose** (anteriormente *Kinesis Data Firehose*) es un servicio **totalmente serverless** para entregar flujos de datos en *streaming* directamente a almacenes de destino:

- **Sin gestión de Shards:** escala automáticamente según el tráfico entrante.
- **Sin código consumidor:** no necesitas programar funciones Lambda ni aplicaciones para escribir en el destino.
- **Destinos principales:** **Amazon S3** (Data Lake), Amazon Redshift, Amazon OpenSearch y socios externos.

### Buffering, compresión y particionado por fecha

Para evitar generar miles de ficheros diminutos en Amazon S3, Firehose agrupa los registros en lotes antes de escribirlos según dos criterios (**se vuelca a S3 en cuanto se cumple el primero**):

- ***Buffer size* (`1` – `128 MiB`):** tamaño máximo acumulado en memoria antes de escribir el objeto.
- ***Buffer interval* (`60` – `900 segundos`):** tiempo máximo de espera antes de volcar los datos recibidos.
- **Compresión automática:** permite comprimir la salida en **GZIP**, **Snappy** o **ZIP** para ahorrar almacenamiento.
- **Particionado automático por fecha:** crea rutas `YYYY/MM/DD/HH/` en S3 listas para catalogar después con **AWS Glue**.

### Comparativa: Kinesis Data Streams vs. Amazon Data Firehose

| Aspecto | Kinesis Data Streams | Amazon Data Firehose |
| :--- | :--- | :--- |
| **Latencia** | Tiempo real estricto (milisegundos). | Casi tiempo real (`60–900 s` por el *Buffer interval*). |
| **Retención** | Almacena el flujo de 24 h a 365 días para releerlo. | No almacena historial; solo entrega al destino. |
| **Gestión** | Requiere definir *Shards* (en *Provisioned*) y consumidores. | Cero administración y entrega directa a S3. |

> **Patrón combinado:** usar **Kinesis Data Streams** como entrada única conectada a la vez a **AWS Lambda** (alertas en tiempo real) y a **Amazon Data Firehose** (archivado automático en Amazon S3).

---

### Práctica guiada: Entrega automática a S3 con Firehose (Consola y AWS CLI)

#### Paso 1: Crear el Firehose Stream conectado a `stream-sensores-bda`

**Desde la consola de AWS:**
1. Busca **Firehose** y entra en **Amazon Data Firehose → Create Firehose stream**.
2. En **Source**, selecciona **Amazon Kinesis Data Streams** y elige `stream-sensores-bda`.
3. En **Destination**, selecciona **Amazon S3**.
4. Introduce **Firehose stream name:** `firehose-sensores-s3`.
5. En **Destination settings**:
   - **S3 bucket:** selecciona `bucket-glue-bda`.
   - **S3 bucket prefix:** `raw/streaming/`
6. Despliega **Buffer hints, compression and encryption**:
   - **Buffer size:** `1 MiB`
   - **Buffer interval:** `60 seconds` *(valor mínimo para ver llegar los ficheros en clase en un minuto)*.
7. Despliega **Advanced settings → Service access**, marca **Choose existing IAM role** y selecciona **`LabRole`**.
8. Pulsa **Create Firehose stream**.

**Desde AWS CLI:**
```bash
aws firehose create-delivery-stream \
  --delivery-stream-name firehose-sensores-s3 \
  --delivery-stream-type KinesisStreamAsSource \
  --kinesis-stream-source-configuration "KinesisStreamARN=$STREAM_ARN,RoleARN=$ROLE_ARN" \
  --extended-s3-destination-configuration "{
    \"RoleARN\": \"$ROLE_ARN\",
    \"BucketARN\": \"arn:aws:s3:::$BUCKET\",
    \"Prefix\": \"raw/streaming/\",
    \"BufferingHints\": {\"SizeInMBs\": 1, \"IntervalInSeconds\": 60}
  }" \
  --region $AWS_REGION

# Comprobar estado hasta que pase a ACTIVE
aws firehose describe-delivery-stream \
  --delivery-stream-name firehose-sensores-s3 \
  --query 'DeliveryStreamDescription.{Name:DeliveryStreamName,Status:DeliveryStreamStatus}' \
  --region $AWS_REGION
```

#### Paso 2: Enviar eventos y verificar las carpetas en Amazon S3

1. Envía 2 o 3 registros desde CloudShell con `aws kinesis put-record` (como en el apartado anterior) y espera ~60 segundos.
2. **En consola:** abre **Amazon S3 → `bucket-glue-bda` → `raw/streaming/`** y navega por las subcarpetas de fecha `YYYY/MM/DD/HH/` para descargar o abrir el archivo entregado con los JSON agrupados.
3. **En AWS CLI:**
```bash
aws s3 ls --recursive s3://$BUCKET/raw/streaming/
```

---

## 2.5. Monitorización, buenas prácticas y conexión con AWS Glue

### Métricas clave en Amazon CloudWatch

Puedes supervisar tus flujos desde la pestaña **Monitoring** de Kinesis Data Streams y Amazon Data Firehose o directamente desde **CloudWatch**:

| Métrica | Qué indica |
| :--- | :--- |
| **`IncomingRecords` / `IncomingBytes`** | Volumen de eventos y bytes que entran al *stream* por minuto. |
| **`GetRecords.IteratorAgeMilliseconds`** | Retraso del consumidor respecto al último dato recibido (si crece, Lambda no da abasto). |
| **`WriteProvisionedThroughputExceeded` / `ReadProvisionedThroughputExceeded`** | Indica que se ha superado el límite de `1 MB/s` de entrada o `2 MB/s` de lectura de un Shard. |
| **`DeliveryToS3.Success`** | Porcentaje de entregas exitosas desde Amazon Data Firehose hacia S3. |

Ejemplo de consulta de `IncomingRecords` desde **AWS CLI**:
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Kinesis \
  --metric-name IncomingRecords \
  --dimensions Name=StreamName,Value=stream-sensores-bda \
  --start-time "$(date -u -d '30 minutes ago' +%Y-%m-%dT%H:%M:%SZ)" \
  --end-time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --period 60 \
  --statistics Sum \
  --region $AWS_REGION
```

### Buenas prácticas y ahorro en AWS Academy

- **Elegir bien la *Partition Key*:** utiliza claves variadas (por ejemplo, el ID del sensor) para repartir la carga de forma uniforme entre Shards y evitar cuellos de botella.
- **Usar `1` Shard en pruebas:** el modo *Provisioned* con `1` Shard minimiza el gasto en el laboratorio.
- **Gestionar errores en Lambda y Firehose:** configura destinos de fallo (DLQ con SQS en Lambda o prefijo de respaldo de errores en S3 para Firehose) para no perder eventos.

> **¡Muy importante en AWS Academy!** Los Shards de Kinesis Data Streams **facturan por hora aunque no envíes datos**. Elimina el *stream* y el *Firehose* al terminar la práctica.

### Conexión con el Apartado 3 (AWS Glue)

```text
+--------------------+      +--------------------+      +--------------------+
| 1. Kinesis + Lambda|      | 2. Data Firehose   |      | 3. AWS Glue +      |
| Ingesta streaming  | ───> |    -> S3           | ───> |    Athena (Ap. 3)  |
| Alertas al instante|      | Agrupa y guarda en |      | Crawlers, Visual   |
| en tiempo real     |      | raw/streaming/     |      | ETL, Parquet y SQL |
+--------------------+      +--------------------+      +--------------------+
```

Los registros agrupados por Firehose en `s3://bucket-glue-bda/raw/streaming/` pueden catalogarse automáticamente con un **Crawler de AWS Glue** (Apartado 3), convertirse a **Apache Parquet** en **Visual ETL** y consultarse mediante SQL en **Amazon Athena**.

---

### Limpieza de recursos al finalizar (AWS Academy)

```bash
aws firehose delete-delivery-stream --delivery-stream-name firehose-sensores-s3 --region $AWS_REGION
aws lambda delete-event-source-mapping --uuid "$ESM_UUID" --region $AWS_REGION
aws lambda delete-function --function-name lambda-kinesis-bda --region $AWS_REGION
aws kinesis delete-stream --stream-name stream-sensores-bda --enforce-consumer-deletion --region $AWS_REGION
```
