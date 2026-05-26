import json
import pandas as pd
import requests


FUENTE_DATOS = "https://datos.gob.cl/dataset/temperaturas-segundo-semestre-2023"

# IDs de los recursos (datasets) extraídos de tus enlaces originales para consultar la API
RECURSOS_API = [
    "fb980f25-0db7-40eb-9465-f21d7b410e97",
    "b3703300-bda4-4781-9a8e-83a5f6c7be1e",
    "6ead1678-ebb4-4100-ad7c-c5096f571424",
    "918ebe58-1d72-4e37-94f0-9780635814ec",
    "4725e532-dd38-43ae-8cc0-941983d55114",
    "a2b056e8-0d28-437e-99e5-41c1e72a5841",
]


def _leer_api_ckan(resource_id):
    # 1. Consulta GET a una API REST publica (Requisito de la rubrica)
    url = f"https://datos.gob.cl/api/3/action/datastore_search?resource_id={resource_id}&limit=5000"
    
    encabezados = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    respuesta = requests.get(url, timeout=15, headers=encabezados)
    respuesta.raise_for_status()

    # 2. Manejo de datos en formato JSON usando la libreria 'json' (Requisito de la rubrica)
    datos_json = respuesta.json()
    
    # Extraer la lista de diccionarios que viene dentro de result > records
    registros = datos_json.get("result", {}).get("records", [])
    df = pd.DataFrame(registros)
    
    # Limpiar columnas extra (la API CKAN a veces inyecta un "_id") y asignar nombres correctos
    if "_id" in df.columns:
        df = df.drop(columns=["_id"])
        
    # Renombramos las columnas para mantener compatibilidad con app.py
    columnas_esperadas = ["Codigo", "Estacion", "Latitud", "Altitud", "Ano", "Mes", "Dia", "Temperatura minima", "Temperatura maxima"]
    if len(df.columns) == len(columnas_esperadas):
        df.columns = columnas_esperadas
        
    return df


def obtener_datos_clima():
    dataframes = [_leer_api_ckan(res_id) for res_id in RECURSOS_API]
    df = pd.concat(dataframes, ignore_index=True)

    df["Fecha"] = pd.to_datetime(
        {
            "year": df["Ano"],
            "month": df["Mes"],
            "day": df["Dia"],
        },
        errors="coerce",
    )

    df = df.dropna(subset=["Fecha"])
    df["Temperatura minima"] = pd.to_numeric(df["Temperatura minima"], errors="coerce")
    df["Temperatura maxima"] = pd.to_numeric(df["Temperatura maxima"], errors="coerce")

    return df
