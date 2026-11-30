import logging
import time
import requests
from config import AEMET_API_KEY, AEMET_BASE_URL


def obtener_prediccion_playa(id_playa, api_key=AEMET_API_KEY, sleep_seg=2.5):
    
    id_limpio = str(id_playa).strip().zfill(7)
    url = f"{AEMET_BASE_URL}/{id_limpio}"
    headers = {"api_key": api_key, "Accept": "application/json"}

    logging.info(f"Consultado predición tiempo en {url}")
    try:
        r1 = requests.get(url, headers=headers, timeout=15)
        r1.raise_for_status()

        info = r1.json()
        url_datos = info.get("datos")
        if info.get("estado") != 200 or not url_datos:
            logging.warning("Playa %s -> sin datos (estado=%s)", id_limpio, info.get("estado"))
            return None

        r2 = requests.get(url_datos, timeout=15)
        r2.raise_for_status()

        r2.encoding = "ISO-8859-15"
        return r2.json()

    except (requests.RequestException, ValueError) as e:
        logging.warning("Playa %s -> fallo en consulta: %s", id_limpio, e)
        return None
    finally:
        if sleep_seg > 0:
            time.sleep(sleep_seg)