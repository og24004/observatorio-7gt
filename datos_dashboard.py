# ============================================================
# DATOS_DASHBOARD.PY
# ------------------------------------------------------------
# Módulo centralizado de acceso a los datos pre-procesados.
# Las páginas importan de aquí en lugar de leer archivos
# directamente — así si cambia la ubicación de datos_procesados/
# solo se ajusta en un lugar.
#
# Los .parquet se cargan UNA VEZ al iniciar la app (variables
# de módulo) — no en cada callback — para que la web responda
# rápido a cada interacción del usuario.
# ============================================================

import pandas as pd
import json
import os

CARPETA_DATOS = "datos_procesados"


# ── CARGA ÚNICA AL INICIAR LA APP ─────────────────────────────

def _cargar_parquet_seguro(ruta):
    if os.path.exists(ruta):
        return pd.read_parquet(ruta)
    return pd.DataFrame()


def _cargar_json_seguro(ruta):
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    return {}


DF_UES = _cargar_parquet_seguro(f"{CARPETA_DATOS}/meteo_ues.parquet")
DF_EEP = _cargar_parquet_seguro(f"{CARPETA_DATOS}/meteo_eep.parquet")
STATS_METEO = _cargar_json_seguro(f"{CARPETA_DATOS}/meteo_stats.json")

DF_FV = {}
for anio in [2023, 2024, 2025, 2026]:
    DF_FV[anio] = _cargar_parquet_seguro(f"{CARPETA_DATOS}/fv_{anio}.parquet")
STATS_FV = _cargar_json_seguro(f"{CARPETA_DATOS}/fv_stats.json")
INVERSORES_ACTIVOS = _cargar_json_seguro(f"{CARPETA_DATOS}/fv_inversores_activos.json")


# ── FUNCIONES DE ACCESO — METEOROLÓGICO ───────────────────────

def obtener_df_estacion(estacion):
    """
    Retorna el DataFrame curado de la estación pedida.
    Parámetros:
        estacion (str): 'UES' o 'EEP'
    """
    return DF_UES if estacion == "UES" else DF_EEP


def obtener_stats_estacion(estacion):
    """
    Retorna el diccionario de estadísticos mensuales pre-calculados
    para la estación pedida.
    """
    return STATS_METEO.get(estacion, {})


def obtener_periodos_meteo(estacion):
    """
    Lista de periodos disponibles (meses + HISTORICO) en orden,
    para poblar selectores.
    """
    stats = obtener_stats_estacion(estacion)
    periodos = [p for p in stats.keys() if p != "HISTORICO"]
    periodos.sort()
    return periodos


VARIABLES_METEO_LABELS = {
    "Temp - °C": "Temperatura (°C)",
    "High Temp - °C": "Temperatura Máxima (°C)",
    "Low Temp - °C": "Temperatura Mínima (°C)",
    "Heat Index - °C": "Índice de Calor (°C)",
    "Hum - %": "Humedad Relativa (%)",
    "Dew Point - °C": "Punto de Rocío (°C)",
    "Barometer - mb": "Presión Barométrica (mb)",
    "Avg Wind Speed - km/h": "Velocidad de Viento Promedio (km/h)",
    "High Wind Speed - km/h": "Velocidad de Viento Máxima (km/h)",
    "Rain - mm": "Precipitación (mm)",
    "High Rain Rate - mm": "Tasa Máxima de Lluvia (mm)",
    "Solar Rad - W/m^2": "Radiación Solar (W/m²)",
}


def variables_meteo_disponibles(estacion):
    """
    Solo retorna variables que realmente existen en el DataFrame
    de esa estación (ej. EEP no tiene UV Index).
    """
    df = obtener_df_estacion(estacion)
    return [v for v in VARIABLES_METEO_LABELS if v in df.columns]