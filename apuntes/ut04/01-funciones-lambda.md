```
------------- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL Y BIG DATA -------------
---------------------------------------------------------------------------------

Módulo:                     BIG DATA APLICADO
Profesor:                   Víctor J. González
Unidad de Trabajo:          UT04. INGESTA DE DATOS EN ENTORNOS DISTRIBUIDOS
Apartado:                   1.- Funciones serverless con AWS Lambda
Resultados de aprendizaje:  RA1
```

# UT04. INGESTA DE DATOS EN ENTORNOS DISTRIBUIDOS

## 1.1. Introducción a AWS Lambda

**AWS Lambda** es un servicio de computación orientada a eventos que permite ejecutar código sin tener que aprovisionar ni administrar servidores físicamente.

La principal ventaja de Lambda es la **eficiencia operativa**, ya que AWS se encarga de las tareas pesadas de administración:

- **Mantenimiento:** AWS actualiza el software de base y aplica los parches de seguridad del entorno de ejecución.
- **Escalado automático:** si recibes 1 petición, se ejecuta una instancia; si recibes 10.000 peticiones, AWS levanta 10.000 instancias de forma transparente.
- **Alta disponibilidad:** Lambda está diseñada para ejecutarse en múltiples Zonas de Disponibilidad (*AZs*) dentro de una región. Si una AZ falla, el código se ejecuta en otra.

A diferencia de un servidor **Amazon EC2**, donde se paga por hora aunque la máquina esté vacía o sin carga, en AWS Lambda **solo se paga por trabajo realizado**.

El coste se calcula en función de dos factores:

1. **Número de peticiones:** cuántas veces se invoca la función.
2. **Tiempo de ejecución:** se mide desde que el código comienza a ejecutarse hasta que termina o se detiene.
   - Se factura en **milisegundos**.
   - El precio depende de la **cantidad de memoria** asignada a la función.

**Tarifas de referencia para arquitectura `x86`:**

| Tramo mensual de duración (GB/segundo)        | Precio por duración                    | Precio por solicitudes                  |
| :-------------------------------------------- | :------------------------------------- | :-------------------------------------- |
| Primeros 6.000 millones de GB/segundo por mes | `0,0000166667 USD` por cada GB/segundo | `0,20 USD` por un millón de solicitudes |
| Próximos 9.000 millones de GB/segundo por mes | `0,000015 USD` por cada GB/segundo     | `0,20 USD` por un millón de solicitudes |
| Más de 15.000 millones de GB/segundo por mes  | `0,0000133334 USD` por cada GB/segundo | `0,20 USD` por un millón de solicitudes |



## 1.2. Creación, prueba y monitorización de una función Lambda

### Estructura del código Python (`lambda_handler`)

Una función Lambda en Python parte habitualmente de un fichero `lambda_function.py` con la siguiente estructura base:

```python
import json

print('Loading function')

def lambda_handler(event, context):
    #print("Received event: " + json.dumps(event, indent=2))
    print("value1 = " + event['key1'])
    print("value2 = " + event['key2'])
    print("value3 = " + event['key3'])
    return event['key1']  # Echo back the first key value
    #raise Exception('Something went wrong')
```

La función `lambda_handler` recibe siempre dos parámetros:

- **`event`**: es un diccionario de Python que contiene la información que disparó la función. Su estructura depende del origen que la invocó:
  - Si procede de **Amazon S3**, contendrá el nombre del *bucket* y la clave (`key`) del archivo.
  - Si procede de **API Gateway**, incluirá la ruta, el método (`GET`/`POST`), las cabeceras (*headers*) y el cuerpo del mensaje.
- **`context`**: es un objeto con métodos y atributos que AWS inyecta en tiempo de ejecución para conocer el estado de la infraestructura:
  - `context.aws_request_id`: ID único de la ejecución (muy útil para localizarla en CloudWatch).
  - `context.function_name`: nombre de la función Lambda.
  - `context.invoked_function_arn`: ARN utilizado para invocar la función.
  - `context.log_group_name`: grupo de registros de CloudWatch donde se escribe la salida de `print()`.
  - `context.get_remaining_time_in_millis()`: milisegundos restantes antes de que la función se detenga por *timeout*.

### Preparación del entorno y creación de la función con AWS CLI

Antes de ejecutar los comandos en **AWS CloudShell** (o en una terminal local configurada con las credenciales del laboratorio), conviene guardar en variables de entorno la región (por ejemplo, `us-east-1` en entornos AWS Academy), el ARN del rol **`LabRole`** y el ID de tu cuenta de AWS para reutilizarlos en toda la unidad:

```bash
export AWS_REGION="us-east-1"
export ROLE_ARN=$(aws iam get-role --role-name LabRole --query 'Role.Arn' --output text)
export ACCOUNT_ID=$(aws sts get-caller-identity --query 'Account' --output text)
```

- `aws iam get-role --role-name LabRole`: obtiene el ARN completo del rol preconfigurado en AWS Academy que necesitan las funciones Lambda para ejecutarse y escribir logs en CloudWatch.
- `aws sts get-caller-identity`: devuelve el identificador numérico de 12 dígitos de tu cuenta (`ACCOUNT_ID`), útil para construir ARNs y nombres de *buckets* únicos.

> **Flujo de trabajo en AWS CLI:** para desplegar una función Lambda desde terminal siempre se sigue el mismo ciclo: escribir el archivo `.py`, empaquetarlo en un `.zip` y subirlo con `aws lambda create-function`.

1. Crea el fichero `lambda_function.py` con el código de ejemplo *Hello world*:

   ```bash
   cat << 'EOF' > lambda_function.py
   import json

   print('Loading function')

   def lambda_handler(event, context):
       print("value1 = " + event['key1'])
       print("value2 = " + event['key2'])
       print("value3 = " + event['key3'])
       return event['key1']
   EOF
   ```

2. Comprime el código en un paquete `.zip` y crea la función Lambda:

   ```bash
   zip myTestFunction.zip lambda_function.py

   aws lambda create-function \
     --function-name myTestFunction \
     --runtime python3.12 \
     --architectures x86_64 \
     --role "$ROLE_ARN" \
     --handler lambda_function.lambda_handler \
     --zip-file fileb://myTestFunction.zip \
     --region "$AWS_REGION"
   ```

  Detalle de cada parámetro:
  
   - `--function-name`: identificador único de la función dentro de la región. Debe tener entre `1` y `64` caracteres y usar únicamente `a-z`, `A-Z`, `0-9`, guiones (`-`) o guiones bajos (`_`).
   - `--runtime`: entorno de ejecución de Python (`python3.12`; puedes sustituirlo por `python3.13` o `python3.14` según la versión disponible en tu región).
   - `--architectures`: arquitectura de CPU (`x86_64` o `arm64`).
   - `--role`: ARN del rol de ejecución (`LabRole`).
   - `--handler`: punto de entrada con el formato `<nombre_archivo_sin_py>.<nombre_funcion>` (`lambda_function.lambda_handler`).
   - `--zip-file fileb://...`: el prefijo **`fileb://`** indica a AWS CLI que lea el fichero en **binario puro** (es obligatorio para archivos `.zip`).

3. Comprueba que la función ha quedado activa y revisa su configuración inicial:

   ```bash
   aws lambda get-function-configuration \
     --function-name myTestFunction \
     --query '{Name:FunctionName,Runtime:Runtime,State:State,Memory:MemorySize,Timeout:Timeout}' \
     --region "$AWS_REGION"
   ```

### Despliegue de cambios y prueba desde AWS CLI

Cada vez que modifiques `lambda_function.py`, debes volver a empaquetar el `.zip` y subir el nuevo código con `aws lambda update-function-code` para que los cambios entren en vigor:

```bash
zip myTestFunction.zip lambda_function.py

aws lambda update-function-code \
  --function-name myTestFunction \
  --zip-file fileb://myTestFunction.zip \
  --region "$AWS_REGION"
```

Para ejecutar una prueba síncrona pasándole un evento JSON y ver inmediatamente en pantalla los últimos 4 KB del registro, utiliza `aws lambda invoke` junto con `--log-type Tail`:

```bash
aws lambda invoke \
  --function-name myTestFunction \
  --cli-binary-format raw-in-base64-out \
  --payload '{"key1":"value1","key2":"value2","key3":"value3"}' \
  --log-type Tail \
  --query 'LogResult' \
  --output text \
  --region "$AWS_REGION" \
  respuesta.json | base64 --decode

cat respuesta.json
```

- `--cli-binary-format raw-in-base64-out` permite pasar el JSON directamente en texto plano en la versión 2 de AWS CLI.
- `--log-type Tail` devuelve los últimos 4 KB del log codificados en Base64 dentro del campo `LogResult`. Al decodificarlo con `base64 --decode` verás las líneas `START RequestId`, las salidas generadas con `print()`, `END RequestId` y `REPORT RequestId` (donde figuran `Duration`, `Billed Duration`, `Memory Size`, `Max Memory Used` e `Init Duration`).
- `respuesta.json` almacena el valor devuelto por el `return` de la función (en este ejemplo, `"value1"`).

### Tipos de invocaciones de funciones Lambda

| Característica              | Invocación síncrona                                                                        | Invocación asíncrona                                                                                              |
| :-------------------------- | :----------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- |
| **Comportamiento**          | El cliente realiza la llamada y espera a que la función termine para recibir la respuesta. | AWS Lambda coloca el evento en una cola interna y libera al cliente de inmediato.                                 |
| **Gestión de fallos**       | Si la función falla, el **cliente** es responsable de reintentar la llamada.               | **AWS** gestiona automáticamente los reintentos.                                                                  |
| **Destinos**                | Devuelve la respuesta directamente al cliente.                                             | Se puede configurar qué hacer si el evento tiene éxito o falla (enviarlo a **SQS**, **SNS** o a otra **Lambda**). |
| **Casos de uso habituales** | Llamadas desde **API Gateway** o **AWS CLI**.                                              | Eventos de **Amazon S3**, **Amazon SNS** o **CloudWatch Logs**.                                                   |

### Monitorización y registros con Amazon CloudWatch

**Amazon CloudWatch** es el servicio de monitoreo y observabilidad diseñado para detectar anomalías, visualizar métricas y reaccionar ante cambios en los recursos y aplicaciones:

- **Métricas:** recolecta datos numéricos sobre el rendimiento de los sistemas (uso de CPU de instancias EC2, número de invocaciones (`Invocations`), duración (`Duration`), errores (`Errors`) o limitaciones (`Throttles`) en Lambda, etc.).
- **Logs:** centraliza y almacena registros de texto de los servicios. En funciones Lambda, todo lo que se escriba con `print()` termina automáticamente en el grupo de registros `/aws/lambda/<nombre-funcion>`.
- **Alarmas:** permiten reaccionar ante umbrales enviando un correo vía SNS, deteniendo una instancia o activando *Auto Scaling* si hay mucha carga.

#### Consultar logs y métricas de CloudWatch desde AWS CLI

Desde la terminal puedes leer en cualquier momento el grupo de registros `/aws/lambda/<nombre-funcion>`, donde quedan registradas las líneas de cada ejecución (`INIT_START`, `START`, salidas de `print()`, `END` y `REPORT`):

```bash
# Ver los logs generados en los últimos 15 minutos
aws logs tail /aws/lambda/myTestFunction --since 15m --region "$AWS_REGION"

# Seguir los logs en tiempo real mientras pruebas la función (pulsa Ctrl+C para salir)
aws logs tail /aws/lambda/myTestFunction --follow --region "$AWS_REGION"
```

También puedes inspeccionar secuencias de registro concretas o filtrar líneas que contengan errores:

```bash
# Listar las últimas secuencias de registro ordenadas por actividad más reciente
aws logs describe-log-streams \
  --log-group-name /aws/lambda/myTestFunction \
  --order-by LastEventTime \
  --descending \
  --max-items 5 \
  --region "$AWS_REGION"

# Filtrar únicamente eventos que contengan la palabra ERROR
aws logs filter-log-events \
  --log-group-name /aws/lambda/myTestFunction \
  --filter-pattern "ERROR" \
  --region "$AWS_REGION"
```

Para consultar métricas numéricas de CloudWatch (por ejemplo, `Invocations`, `Errors`, `Duration` o `Throttles` en la última hora):

```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=myTestFunction \
  --start-time "$(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ)" \
  --end-time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --period 300 \
  --statistics Sum \
  --region "$AWS_REGION"
```

*(Nota: la sintaxis `date -d '1 hour ago'` funciona directamente en Linux y AWS CloudShell).*

---

## 1.3. Invocaciones Lambda síncronas

### Crear la función `lambda_sync` con AWS CLI

Crea el fichero `lambda_function.py` con una respuesta JSON estándar (`statusCode` y `body`), empaquétalo y despliega la función `lambda_sync`:

```bash
cat << 'EOF' > lambda_function.py
import json

def lambda_handler(event, context):
    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }
EOF

zip lambda_sync.zip lambda_function.py

aws lambda create-function \
  --function-name lambda_sync \
  --runtime python3.12 \
  --architectures x86_64 \
  --role "$ROLE_ARN" \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda_sync.zip \
  --region "$AWS_REGION"
```

### Invocar la función síncronamente con AWS CLI

1. Verifica que tu variable `$AWS_REGION` coincide con la región donde creaste la función (por ejemplo, `us-east-1`) y lista las funciones disponibles para comprobar que aparece `lambda_sync`:
   ```bash
   aws lambda list-functions --region "$AWS_REGION"
   ```
   En la salida JSON podrás localizar la entrada con `"FunctionName": "lambda_sync"`, su `FunctionArn`, `Runtime`, `Role`, `Handler`, `Timeout` y `MemorySize`.

2. Invoca la función de forma síncrona (es el modo por defecto cuando no se especifica `--invocation-type`):
   ```bash
   aws lambda invoke \
     --function-name lambda_sync \
     --cli-binary-format raw-in-base64-out \
     --payload '{"key1":"value1","key2":"value2"}' \
     --region "$AWS_REGION" \
     response.json
   ```
   - `response.json` indica el fichero local donde AWS CLI guardará el cuerpo devuelto por la función.
   - En la terminal recibirás el estado de la invocación:
     ```json
     {
         "StatusCode": 200,
         "ExecutedVersion": "$LATEST"
     }
     ```
     El código HTTP **`200`** confirma que la función se ha ejecutado correctamente de manera síncrona.

3. Consulta el contenido del fichero de respuesta:
   ```bash
   cat response.json
   ```
   Salida obtenida:
   ```text
   {"statusCode": 200, "body": "\"Hello from Lambda!\""}
   ```

---

## 1.4. Invocaciones Lambda asíncronas y cola de mensajes fallidos (DLQ con SQS)

Las **invocaciones asíncronas** se producen cuando la función recibe un evento de forma desacoplada (por ejemplo, desde Amazon S3, Amazon SNS o CloudWatch Events / EventBridge), o al invocar explícitamente con tipo `Event`.

```text
[Cliente / Origen] ──(Eventos)──> [Cola interna de eventos] ──> [Función Lambda]
```

Características clave del procesamiento asíncrono:

- Los eventos se almacenan en una **cola interna de eventos** y Lambda libera al cliente de inmediato.
- En caso de error durante la ejecución, Lambda volverá a reintentar la función hasta **3 intentos en total** (la ejecución inicial más 2 reintentos por defecto).
- Es posible definir una **DLQ (*Dead Letter Queue* / cola de mensajes fallidos)** mediante **Amazon SNS** o **Amazon SQS** para conservar los eventos cuyo procesamiento haya fallado tras agotar los reintentos.

### Crear y probar una función asíncrona con AWS CLI

1. Crea la función `lambda_async` con un código que imprima el valor de `key1` recibido en el evento:

   ```bash
   cat << 'EOF' > lambda_function.py
   import json

   def lambda_handler(event, context):
       print("key1: " + event['key1'])
   EOF

   zip lambda_async.zip lambda_function.py

   aws lambda create-function \
     --function-name lambda_async \
     --runtime python3.12 \
     --architectures x86_64 \
     --role "$ROLE_ARN" \
     --handler lambda_function.lambda_handler \
     --zip-file fileb://lambda_async.zip \
     --region "$AWS_REGION"
   ```

2. Invoca la función de forma asíncrona añadiendo `--invocation-type Event`:

   ```bash
   aws lambda invoke \
     --function-name lambda_async \
     --cli-binary-format raw-in-base64-out \
     --payload '{"key1": "value1"}' \
     --invocation-type Event \
     --region "$AWS_REGION" \
     response.json
   ```

3. Observa las diferencias frente a la invocación síncrona:
   - La terminal devuelve **`"StatusCode": 202`** (*Accepted*), no `200`, indicando que el evento ha sido aceptado en la cola para procesarse.
   - Si ejecutas `cat response.json`, el fichero está **vacío**, ya que en modo asíncrono el resultado de la función no se devuelve al cliente.

4. Comprueba la salida impresa en CloudWatch desde la terminal y verifica que aparece `key1: value1`:

   ```bash
   aws logs tail /aws/lambda/lambda_async --since 5m --region "$AWS_REGION"
   ```

### Comportamiento ante errores y reintentos automáticos

1. Modifica `lambda_function.py` para forzar una excepción, vuelve a empaquetar y redespliega con `update-function-code`:

   ```bash
   cat << 'EOF' > lambda_function.py
   import json

   def lambda_handler(event, context):
       print("key1: " + event['key1'])
       raise Exception("Ha habido una excepción")
   EOF

   zip lambda_async.zip lambda_function.py

   aws lambda update-function-code \
     --function-name lambda_async \
     --zip-file fileb://lambda_async.zip \
     --region "$AWS_REGION"
   ```

2. Vuelve a invocar la función de forma asíncrona y sigue los logs en tiempo real con `--follow`:

   ```bash
   aws lambda invoke \
     --function-name lambda_async \
     --cli-binary-format raw-in-base64-out \
     --payload '{"key1": "value1"}' \
     --invocation-type Event \
     --region "$AWS_REGION" \
     response.json

   aws logs tail /aws/lambda/lambda_async --follow --region "$AWS_REGION"
   ```

3. Comprobarás que:
   - Se registra `[ERROR] Exception: Ha habido una excepción`.
   - AWS reintenta la ejecución automáticamente con el mismo `RequestId` (por ejemplo, el segundo intento se lanza aproximadamente un minuto después del primero), alcanzando hasta **3 intentos en total** (1 inicial + 2 reintentos).

### Configuración asíncrona y comparativa entre Amazon SQS y Amazon SNS

Por defecto, toda función Lambda configurada para invocaciones asíncronas aplica estos límites:

- **Antigüedad máxima del evento (`MaximumEventAgeInSeconds`):** `21600` segundos (`6` horas).
- **Reintentos (`MaximumRetryAttempts`):** `2` (es decir, hasta 3 intentos en total).
- **Cola de mensajes fallidos (DLQ):** ninguna configurada inicialmente.

Puedes consultar estos parámetros en cualquier momento con `aws lambda get-function-event-invoke-config --function-name lambda_async --region "$AWS_REGION"`.

Para gestionar los mensajes fallidos utilizaremos **Amazon SQS**, aunque conviene distinguir entre **SQS** y **SNS**:

| Característica | Amazon SQS (*Simple Queue Service*) | Amazon SNS (*Simple Notification Service*) |
| :--- | :--- | :--- |
| **Tipo de servicio** | Servicio de **colas**. | Servicio de mensajería **Pub/Sub** (*Publicación/Suscripción*). |
| **Funcionamiento** | Un productor envía un mensaje a una cola. Queda guardado hasta que un consumidor esté libre, lo recoge, lo procesa y lo borra. | Un productor envía un mensaje a un tema (*topic*). SNS reparte ese mensaje a todos los suscritos a ese tema. |
| **Modelo** | **Pull:** el receptor pide el dato. | **Push:** SNS envía el dato. |
| **Persistencia / Destinos** | Persistencia: si el consumidor está caído, el mensaje no se pierde. | Los destinatarios pueden ser correos electrónicos, SMS, funciones Lambda, *endpoints* HTTP o colas SQS. |

### Crear la cola en Amazon SQS y asociarla como DLQ con AWS CLI

1. **Crear la cola SQS** (por defecto `create-queue` crea una cola **Estándar**, con entrega al menos una vez y orden de mejor esfuerzo) y guardar tanto su URL como su ARN en variables de entorno:

   ```bash
   QUEUE_URL=$(aws sqs create-queue \
     --queue-name cola-mensajes-fallidos-lambda \
     --region "$AWS_REGION" \
     --query 'QueueUrl' --output text)

   QUEUE_ARN=$(aws sqs get-queue-attributes \
     --queue-url "$QUEUE_URL" \
     --attribute-names QueueArn \
     --region "$AWS_REGION" \
     --query 'Attributes.QueueArn' --output text)

   echo "Cola creada: $QUEUE_ARN"
   ```

2. **Asociar la DLQ y ajustar reintentos/antigüedad máxima.** En AWS CLI esta configuración se realiza con dos comandos independientes:
   - `update-function-configuration --dead-letter-config` vincula la cola SQS (o tema SNS) de mensajes fallidos a la función.
   - `put-function-event-invoke-config` define cuántos reintentos automáticos realizará Lambda (`0`, `1` o `2`) y la antigüedad máxima del evento en la cola interna en segundos (`60` a `21600`).

   ```bash
   # Vincular la cola SQS como DLQ de la función
   aws lambda update-function-configuration \
     --function-name lambda_async \
     --dead-letter-config TargetArn="$QUEUE_ARN" \
     --region "$AWS_REGION"

   # Configurar reintentos (0 a 2) y antigüedad máxima (21600 s = 6 h)
   aws lambda put-function-event-invoke-config \
     --function-name lambda_async \
     --maximum-retry-attempts 2 \
     --maximum-event-age-in-seconds 21600 \
     --region "$AWS_REGION"
   ```

3. Comprueba la configuración asíncrona aplicada y el campo `DeadLetterConfig`:

   ```bash
   aws lambda get-function-event-invoke-config \
     --function-name lambda_async \
     --region "$AWS_REGION"

   aws lambda get-function-configuration \
     --function-name lambda_async \
     --query 'DeadLetterConfig' \
     --region "$AWS_REGION"
   ```

### Probar la DLQ e inspeccionar el mensaje fallido en SQS

1. Vuelve a invocar `lambda_async` (con la excepción activa) usando `--invocation-type Event` y espera unos minutos comprobando en los logs que falla tras agotar sus reintentos:

   ```bash
   aws lambda invoke \
     --function-name lambda_async \
     --cli-binary-format raw-in-base64-out \
     --payload '{"key1": "value1"}' \
     --invocation-type Event \
     --region "$AWS_REGION" \
     response.json

   aws logs tail /aws/lambda/lambda_async --follow --region "$AWS_REGION"
   ```

2. Sondea e inspecciona los mensajes depositados en la cola SQS con `aws sqs receive-message`:

   ```bash
   aws sqs receive-message \
     --queue-url "$QUEUE_URL" \
     --message-attribute-names All \
     --attribute-names All \
     --max-number-of-messages 5 \
     --wait-time-seconds 10 \
     --region "$AWS_REGION"
   ```

3. En la respuesta JSON devuelta por SQS encontrarás tres bloques de información principales:
   - **`Body`:** contiene el JSON del evento original que disparó la función (`{"key1": "value1"}`).
   - **`MessageAttributes`:** incluye los detalles del error que provocó el envío a la DLQ (`ErrorCode`, `ErrorMessage` —por ejemplo, `"Ha habido una excepción"`— y `RequestID`).
   - **`Attributes`**, **`MessageId`** y **`MD5OfBody`:** recogen los metadatos del mensaje en la cola (ID del mensaje, resumen MD5 del cuerpo, ID de la cuenta remitente en `SenderId`, fecha de envío en `SentTimestamp`, primera recepción y recuento aproximado de recepciones).

> **Importante:** `receive-message` lee el mensaje sin eliminarlo de la cola (queda oculto temporalmente durante el *Visibility Timeout*). Si ya lo has revisado y quieres borrarlo, utiliza el valor `ReceiptHandle` devuelto en la respuesta anterior:
> ```bash
> aws sqs delete-message \
>   --queue-url "$QUEUE_URL" \
>   --receipt-handle "<RECEIPT_HANDLE>" \
>   --region "$AWS_REGION"
>
> # O vaciar todos los mensajes de la cola de una vez:
> aws sqs purge-queue --queue-url "$QUEUE_URL" --region "$AWS_REGION"
> ```

---

## 1.5. CloudWatch Events y Amazon EventBridge

### Diferencia entre CloudWatch Events y Amazon EventBridge

Aunque en la documentación y los servicios de AWS puedan aparecer referencias a ambos, **Amazon EventBridge es la evolución de CloudWatch Events**:

- EventBridge realiza las mismas funciones que CloudWatch Events, pero con funcionalidades añadidas.
- La **diferencia principal** es que CloudWatch Events se centraba únicamente en eventos de servicios de AWS, mientras que **EventBridge** permite integrar también **aplicaciones de terceros (SaaS)** (como *Zendesk* o *Shopify*) y **aplicaciones propias personalizadas**.

### Arquitectura de EventBridge

Amazon EventBridge es un **bus de eventos sin servidor (*serverless*)** compuesto por tres elementos:

1. **Orígenes (*Producers*):** recibe señales procedentes de servicios de AWS, aplicaciones SaaS y de tu propio código.
2. **Reglas (*Rules*):** definen filtros o programaciones que determinan cuándo se dispara un evento.
3. **Destinos (*Targets*):** envían la señal a más de 20 destinos posibles, como una función Lambda, una cola SQS, un flujo de Amazon Kinesis o un tema de SNS.

### Crear una regla programada en EventBridge con AWS CLI

En este ejercicio configuraremos una regla para que invoque una función Lambda cada minuto. Desde AWS CLI el proceso requiere cinco pasos explícitos, incluyendo conceder manualmente el permiso de invocación a EventBridge sobre la función Lambda.

1. **Crear la función `Lambda-EventBridge` y capturar su ARN:**

   ```bash
   cat << 'EOF' > lambda_function.py
   import json

   def lambda_handler(event, context):
       print(json.dumps(event))
   EOF

   zip lambda_eb.zip lambda_function.py

   LAMBDA_EB_ARN=$(aws lambda create-function \
     --function-name Lambda-EventBridge \
     --runtime python3.12 \
     --architectures x86_64 \
     --role "$ROLE_ARN" \
     --handler lambda_function.lambda_handler \
     --zip-file fileb://lambda_eb.zip \
     --region "$AWS_REGION" \
     --query 'FunctionArn' --output text)
   ```

2. **Crear la regla programada en el bus `default` con `aws events put-rule`:**

   ```bash
   RULE_ARN=$(aws events put-rule \
     --name rule-test \
     --schedule-expression "rate(1 minute)" \
     --state ENABLED \
     --region "$AWS_REGION" \
     --query 'RuleArn' --output text)
   ```

   **Formatos admitidos en `--schedule-expression`:**
   - **Frecuencia periódica (`rate`):** `"rate(1 minute)"` (singular si es `1`) o `"rate(5 minutes)"`, `"rate(1 hour)"`, `"rate(1 day)"`.
   - **Expresión CRON (`cron`):** siempre en horario UTC con seis campos (`minutos`, `horas`, `día del mes`, `mes`, `día de la semana`, `año`), por ejemplo `"cron(0 8 * * ? *)"` (todos los días a las 08:00 UTC).

3. **Conceder permiso a EventBridge para invocar la función (`aws lambda add-permission`):**

   > **Paso imprescindible:** sin esta política basada en recursos, EventBridge lanzará la regla pero no podrá invocar la función Lambda. Restringimos el permiso con `--source-arn` para que únicamente `rule-test` pueda llamarla.

   ```bash
   aws lambda add-permission \
     --function-name Lambda-EventBridge \
     --statement-id allow-eventbridge-rule-test \
     --action "lambda:InvokeFunction" \
     --principal events.amazonaws.com \
     --source-arn "$RULE_ARN" \
     --region "$AWS_REGION"
   ```

4. **Asociar la función Lambda como destino (*target*) de la regla:**

   ```bash
   aws events put-targets \
     --rule rule-test \
     --targets "Id=1,Arn=$LAMBDA_EB_ARN" \
     --region "$AWS_REGION"
   ```

5. **Comprobar las ejecuciones y desactivar o eliminar la regla al terminar:**

   ```bash
   # Seguir los logs en directo para verificar la ejecución automática cada minuto
   aws logs tail /aws/lambda/Lambda-EventBridge --follow --region "$AWS_REGION"

   # Desactivar temporalmente la regla sin borrarla
   aws events disable-rule --name rule-test --region "$AWS_REGION"

   # Eliminar por completo (es obligatorio quitar primero los destinos y después borrar la regla)
   aws events remove-targets --rule rule-test --ids "1" --region "$AWS_REGION"
   aws events delete-rule --name rule-test --region "$AWS_REGION"
   ```

#### Estructura del evento recibido desde EventBridge

Al revisar los logs en CloudWatch tras una ejecución programada, observarás que EventBridge envía un JSON con la siguiente estructura:

```json
{
  "version": "0",
  "id": "6207b943-7374-3162-b80b-080f53f5046d",
  "detail-type": "Scheduled Event",
  "source": "aws.events",
  "account": "152506673044",
  "time": "2026-04-08T07:44:56Z",
  "region": "us-east-1",
  "resources": [
    "arn:aws:events:us-east-1:152506673044:rule/rule-test"
  ],
  "detail": {}
}
```

> **Recomendación al terminar la práctica:** recuerda **desactivar** (`disable-rule`) o **eliminar** (`remove-targets` + `delete-rule`) la regla en EventBridge para que no siga invocando la función Lambda indefinidamente cada minuto.

---

## 1.6. Notificaciones de eventos de Amazon S3

Otra fuente habitual de eventos para disparar funciones Lambda es **Amazon S3**. Los eventos pueden lanzarse por diversos motivos: al subir un archivo, al copiarlo, al eliminarlo o incluso al modificar sus permisos.

**Ejemplos de uso:**
- Generar automáticamente una miniatura de una imagen en cuanto se sube a un bucket.
- Limpiar y procesar automáticamente los datos de un fichero CSV al subirlo.

### Configurar un disparador de S3 a Lambda con AWS CLI

> **Importante:** el *bucket* de S3 debe crearse en la **misma región** que la función Lambda. Además, es obligatorio conceder primero el permiso de invocación sobre la función Lambda **antes** de activar la notificación en el *bucket*.

1. **Crear la función `lambda-s3` y guardar su ARN:**

   ```bash
   cat << 'EOF' > lambda_function.py
   import json

   def lambda_handler(event, context):
       print(json.dumps(event))
   EOF

   zip lambda_s3.zip lambda_function.py

   LAMBDA_S3_ARN=$(aws lambda create-function \
     --function-name lambda-s3 \
     --runtime python3.12 \
     --architectures x86_64 \
     --role "$ROLE_ARN" \
     --handler lambda_function.lambda_handler \
     --zip-file fileb://lambda_s3.zip \
     --region "$AWS_REGION" \
     --query 'FunctionArn' --output text)
   ```

2. **Crear el *bucket* S3 en la misma región.** El nombre debe ser único globalmente en todo AWS, por lo que es buena práctica añadir el ID de cuenta (`$ACCOUNT_ID`):

   ```bash
   BUCKET_NAME="bucket-s3-prueba-lambda-$ACCOUNT_ID"

   aws s3api create-bucket \
     --bucket "$BUCKET_NAME" \
     --region "$AWS_REGION"
   ```

   *(Nota: en la región `us-east-1` no se pasa `--create-bucket-configuration`; si trabajas en otra región como `eu-west-1`, añade `--create-bucket-configuration LocationConstraint=$AWS_REGION`).*

3. **Autorizar a Amazon S3 a invocar la función Lambda (`add-permission`):**

   > **Orden obligatorio:** ejecuta este comando **antes** del paso 4. Si intentas configurar la notificación en S3 sin haber dado este permiso primero, S3 devolverá el error `Unable to validate the following destination configurations`.

   ```bash
   aws lambda add-permission \
     --function-name lambda-s3 \
     --statement-id allow-s3-invoke \
     --action "lambda:InvokeFunction" \
     --principal s3.amazonaws.com \
     --source-account "$ACCOUNT_ID" \
     --source-arn "arn:aws:s3:::$BUCKET_NAME" \
     --region "$AWS_REGION"
   ```

4. **Configurar la notificación de eventos en el *bucket* (`put-bucket-notification-configuration`):**

   Crea un archivo JSON con la configuración básica para capturar todos los eventos de creación de objetos (`s3:ObjectCreated:*`):

   ```bash
   cat << EOF > notificacion-s3.json
   {
     "LambdaFunctionConfigurations": [
       {
         "Id": "event-test-s3-lambda",
         "LambdaFunctionArn": "$LAMBDA_S3_ARN",
         "Events": ["s3:ObjectCreated:*"]
       }
     ]
   }
   EOF

   aws s3api put-bucket-notification-configuration \
     --bucket "$BUCKET_NAME" \
     --notification-configuration file://notificacion-s3.json \
     --region "$AWS_REGION"
   ```

   Si además quieres restringir el evento por **Prefijo** (ruta o carpeta) y **Sufijo** (extensión de archivo), por ejemplo para disparar solo al subir archivos `.json` dentro de `entrada/`, añade el bloque `Filter` dentro de la entrada de `LambdaFunctionConfigurations`:

   ```json
   "Filter": {
     "Key": {
       "FilterRules": [
         { "Name": "prefix", "Value": "entrada/" },
         { "Name": "suffix", "Value": ".json" }
       ]
     }
   }
   ```

   Puedes verificar tanto la notificación del *bucket* como la política de permisos de la Lambda:

   ```bash
   aws s3api get-bucket-notification-configuration --bucket "$BUCKET_NAME" --region "$AWS_REGION"
   aws lambda get-policy --function-name lambda-s3 --region "$AWS_REGION"
   ```

5. **Probar la integración subiendo un archivo y revisar los logs:**

   ```bash
   echo '{"pasajero": "Ana", "sobrevivio": 1}' > titanic.json

   aws s3 cp titanic.json "s3://$BUCKET_NAME/titanic.json" --region "$AWS_REGION"

   aws logs tail /aws/lambda/lambda-s3 --since 5m --region "$AWS_REGION"
   ```

### Estructura del evento recibido desde Amazon S3

El evento que S3 envía a Lambda llega en una lista `Records`. A continuación se muestra un ejemplo real de la estructura recibida al subir `titanic.json`:

```json
{
  "Records": [
    {
      "eventVersion": "2.1",
      "eventSource": "aws:s3",
      "awsRegion": "us-east-1",
      "eventTime": "2026-04-08T08:17:04.415Z",
      "eventName": "ObjectCreated:Put",
      "userIdentity": {
        "principalId": "AWS:AROASHAQ3E6KNBL63G2LO:user4828250=vgonzalez165@alumno.uned.es"
      },
      "requestParameters": {
        "sourceIPAddress": "217.71.24.9"
      },
      "responseElements": {
        "x-amz-request-id": "Z0SZCCAWQ7N2R4H1",
        "x-amz-id-2": "yxNCQKy7JanJY4arsue3nr47tgCDObRekmUNy9k6jQE/bc6aY4kd1w+PubtKyNf4VBUXxsQf6g8Q9mjCZoLScLidP5Y80n1uE"
      },
      "s3": {
        "s3SchemaVersion": "1.0",
        "configurationId": "event-test-s3-lambda",
        "bucket": {
          "name": "bucket-s3-prueba-lambda",
          "ownerIdentity": {
            "principalId": "A103J50XVM9MLO"
          },
          "arn": "arn:aws:s3:::bucket-s3-prueba-lambda"
        },
        "object": {
          "key": "titanic.json",
          "size": 321394,
          "eTag": "0fc0eddbd7955635750e2f2f98d4c3ea",
          "sequencer": "0069D60F0050BE588F"
        }
      }
    }
  ]
}
```

Los tres campos clave que conviene identificar dentro de `event['Records'][0]` son:

- **Tipo de evento:** `event['Records'][0]['eventName']` → `"ObjectCreated:Put"`
- **Nombre del bucket:** `event['Records'][0]['s3']['bucket']['name']` → `"bucket-s3-prueba-lambda"`
- **Nombre del fichero que lanzó el evento:** `event['Records'][0]['s3']['object']['key']` → `"titanic.json"`

```python
def lambda_handler(event, context):
    record = event['Records'][0]
    tipo_evento = record['eventName']
    bucket = record['s3']['bucket']['name']
    fichero = record['s3']['object']['key']
    print(f"Evento: {tipo_evento} | Bucket: {bucket} | Fichero: {fichero}")
```

---

## 1.7. Gestión habitual y limpieza de recursos desde AWS CLI

### Modificar memoria, *timeout* y variables de entorno

Sin necesidad de reempaquetar el código, puedes ajustar los recursos de cualquier función desde la terminal con `update-function-configuration`:

```bash
aws lambda update-function-configuration \
  --function-name lambda-s3 \
  --memory-size 256 \
  --timeout 30 \
  --environment "Variables={ENTORNO=practica,BUCKET_ORIGEN=$BUCKET_NAME}" \
  --region "$AWS_REGION"
```

- `--memory-size`: memoria RAM en MB (de `128` a `10240`). Al incrementar la memoria, AWS también asigna proporcionalmente más potencia de CPU y ancho de banda de red.
- `--timeout`: tiempo máximo de ejecución en segundos (por defecto `3` s; máximo `900` s = `15` min).
- `--environment`: variables accesibles desde Python con `os.environ['BUCKET_ORIGEN']`.

### Empaquetar librerías externas de Python

El entorno de Python en Lambda incluye la biblioteca estándar y el SDK **`boto3`**, pero si necesitas paquetes externos (por ejemplo, `requests`) debes instalarlos dentro de la carpeta que vas a comprimir:

```bash
mkdir -p paquete
pip install -t ./paquete requests
cp lambda_function.py ./paquete/
(cd paquete && zip -r ../funcion_con_deps.zip .)

aws lambda update-function-code \
  --function-name mi-funcion \
  --zip-file fileb://funcion_con_deps.zip \
  --region "$AWS_REGION"
```

### Resumen rápido de comandos AWS CLI

| Operación                                 | Comando principal en AWS CLI                                                             |
| :---------------------------------------- | :--------------------------------------------------------------------------------------- |
| **Crear función**                         | `aws lambda create-function`                                                             |
| **Desplegar cambios de código**           | `zip ...` + `aws lambda update-function-code`                                            |
| **Cambiar RAM / *timeout* / variables**   | `aws lambda update-function-configuration`                                               |
| **Consultar configuración de la función** | `aws lambda get-function-configuration`                                                  |
| **Invocar (síncrono / asíncrono)**        | `aws lambda invoke` (`--invocation-type Event`)                                          |
| **Ver logs en CloudWatch**                | `aws logs tail /aws/lambda/<nombre> --follow`                                            |
| **Consultar métricas en CloudWatch**      | `aws cloudwatch get-metric-statistics`                                                   |
| **Crear cola SQS y asociar DLQ**          | `aws sqs create-queue` + `aws lambda update-function-configuration --dead-letter-config` |
| **Configurar reintentos asíncronos**      | `aws lambda put-function-event-invoke-config`                                            |
| **Crear regla programada (EventBridge)**  | `aws events put-rule` + `aws lambda add-permission` + `aws events put-targets`           |
| **Disparador desde S3**                   | `aws lambda add-permission` + `aws s3api put-bucket-notification-configuration`          |
| **Eliminar función**                      | `aws lambda delete-function`                                                             |

### Limpieza completa de los recursos creados en este apartado

En entornos **AWS Academy**, es buena práctica eliminar todos los recursos de prueba al finalizar la sesión para mantener limpia la cuenta y no consumir presupuesto innecesariamente:

```bash
# 1. Eliminar todas las funciones Lambda de prueba
for fn in myTestFunction lambda_sync lambda_async Lambda-EventBridge lambda-s3; do
  aws lambda delete-function --function-name "$fn" --region "$AWS_REGION"
done

# 2. Eliminar la regla de EventBridge (primero destinos, luego regla)
aws events remove-targets --rule rule-test --ids "1" --region "$AWS_REGION"
aws events delete-rule --name rule-test --region "$AWS_REGION"

# 3. Eliminar la cola SQS
aws sqs delete-queue --queue-url "$QUEUE_URL" --region "$AWS_REGION"

# 4. Vaciar y eliminar el bucket S3 de pruebas
aws s3 rb "s3://$BUCKET_NAME" --force --region "$AWS_REGION"
```
