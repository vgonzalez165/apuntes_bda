import logging
import pandas as pd


from aemet_client import obtener_prediccion_playa

from config import (
    KEY_AEMET_CODIGOS,
    KEY_MITECO,
    MAX_PLAYAS,
    RUTA_PLAYAS_AEMET,
    RUTA_PLAYAS_MITECO,
)
from s3_manager import crear_cliente_s3, crear_bucket, subir_fichero, subir_json_memoria

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def cargar_catalogos():

    df_miteco = pd.read_csv(
        RUTA_PLAYAS_MITECO,
        sep=",",
        encoding="utf-8",
        dtype={"Código_IN": str})

    df_aemet = pd.read_csv(
        RUTA_PLAYAS_AEMET,
        sep=";",
        encoding="latin1",
        dtype={"ID_PLAYA": str, "ID_MUNICIPIO": str},
    )
    return df_miteco, df_aemet


def seleccionar_ids_playa(
        df_miteco,
        df_aemet,
        provincia="Málaga",
        limite=MAX_PLAYAS):
    
    mask = df_miteco["Provincia"].astype(str).str.strip().str.lower() == provincia.strip().lower()
    print("*********** MASK ***********")
    print(mask)
    codigos_ine = df_miteco.loc[mask, "Código_IN"].dropna().unique().tolist()
    print("*********** CODIGOS INE ***********")
    print(codigos_ine)
    filtradas = df_aemet[df_aemet["ID_MUNICIPIO"].isin(codigos_ine)]
    print("*********** FILTRADAS ***********")
    print(filtradas)
    return filtradas["ID_PLAYA"].dropna().unique().tolist()[:limite]


def main(provincia):

    logging.info("Inicio de ingesta Capa Bronce")

    try:
        s3 = crear_cliente_s3()
        crear_bucket(s3)
        logging.info("Bucket creado")

        subidos = []
        logging.info("Cargando el fichero del MITECO")
        # subidos.append(subir_fichero(s3, RUTA_PLAYAS_MITECO, KEY_MITECO, "MITECO_OpenData"))
        logging.info("Cargando el catálogo del AEMET")
        # subidos.append(subir_fichero(s3, RUTA_PLAYAS_AEMET, KEY_AEMET_CODIGOS, "AEMET_Catalogo"))

        df_miteco, df_aemet = cargar_catalogos()
        ids_playa = seleccionar_ids_playa(
                        df_miteco,
                        df_aemet,
                        provincia=provincia,
                        limite=MAX_PLAYAS)
        logging.info("Playas a consultar (%s): %d", provincia, len(ids_playa))

        for idx, id_playa in enumerate(ids_playa, start=1):
            logging.info("[%d/%d] Consultando playa %s", idx, len(ids_playa), id_playa)
            datos = obtener_prediccion_playa(id_playa)
            if datos is not None:
                subidos.append(subir_json_memoria(s3, id_playa, datos, "AEMET_API"))

        logging.info("Total subidos: %d", len(subidos))
        for uri in subidos:
            logging.info(" - %s", uri)
    except ValueError as e:
        print(e)

if __name__ == "__main__":
    main(provincia="Huelva")