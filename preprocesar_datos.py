# ============================================================
# PREPROCESAR_DATOS.PY
# ------------------------------------------------------------
# Script de pre-cálculo para el Dashboard Dash.
# Se ejecuta UNA SOLA VEZ (o cada vez que llegan datos nuevos),
# NO cada vez que se abre la web.
#
# Reutiliza el 100% del código ya construido en:
#   - funciones_analisis_climatico.py
#   - funciones_analisis_fotovoltaicas.py
#
# Genera en datos_procesados/:
#   - meteo_ues.parquet          (datos curados, columnas livianas)
#   - meteo_eep.parquet
#   - meteo_stats.json           (estadísticos mensuales pre-calculados)
#   - fv_2023.parquet ... fv_2026.parquet
#   - fv_stats.json
#   - fv_inversores_activos.json (qué inversores tienen datos reales)
# ============================================================

import pandas as pd
import numpy as np
import json
import os

from funciones_analisis_climatico import (
    cargar_estacion,
    curar_dataframe,
    calcular_estadisticos_mensuales,
)
from funciones_analisis_fotovoltaicas import (
    cargar_carpeta_fotovoltaica,
    curar_dataframe_fv,
    calcular_estadisticos_mensuales_fv,
    obtener_columnas_validas_fv,
)

CARPETA_SALIDA = "datos_procesados"
os.makedirs(CARPETA_SALIDA, exist_ok=True)


# ════════════════════════════════════════════════════════════
# VARIABLES LIVIANAS PARA EL DASHBOARD
# ════════════════════════════════════════════════════════════

VARIABLES_METEO_DASHBOARD = [
    "Temp - °C", "High Temp - °C", "Low Temp - °C", "Heat Index - °C",
    "Hum - %", "Dew Point - °C",
    "Barometer - mb",
    "Avg Wind Speed - km/h", "High Wind Speed - km/h", "Prevailing Wind Dir",
    "Rain - mm", "High Rain Rate - mm",
    "Solar Rad - W/m^2", "UV Index",
]

VARIABLES_FV_PIRANOMETRO = [
    "IntSolIrr_PYRA0102", "TmpAmb C_PYRA0102", "TmpMdul C_PYRA0102",
]

PREFIJOS_FV_INVERSOR = ["Pac_", "E-Total_", "Vpv_", "Ipv_"]


# ════════════════════════════════════════════════════════════
# SECCIÓN 1 — PIPELINE METEOROLÓGICO
# ════════════════════════════════════════════════════════════

def procesar_meteorologico(archivos_ues, archivos_eep):
    """
    Ejecuta el pipeline completo de la Tarea 1 (carga, curación,
    estadísticos) y exporta versiones livianas para el dashboard.

    Parámetros:
        archivos_ues (list): rutas a los CSV de 7GT-UES
        archivos_eep (list): rutas a los CSV de 7GT-EEP
    """

    print("\n" + "=" * 60)
    print("  PROCESANDO DATOS METEOROLÓGICOS")
    print("=" * 60)

    # --- 1. Carga y curación (reutiliza funciones existentes) ---
    df_ues = cargar_estacion(archivos_ues)
    df_eep = cargar_estacion(archivos_eep)

    df_ues_curado = curar_dataframe(df_ues, "7GT-UES")
    df_eep_curado = curar_dataframe(df_eep, "7GT-EEP")

    # --- 2. Recortar a columnas livianas para el dashboard ---
    cols_ues = [c for c in VARIABLES_METEO_DASHBOARD if c in df_ues_curado.columns]
    cols_eep = [c for c in VARIABLES_METEO_DASHBOARD if c in df_eep_curado.columns]

    df_ues_liviano = df_ues_curado[cols_ues].copy()
    df_eep_liviano = df_eep_curado[cols_eep].copy()

    # --- 3. Exportar a parquet (formato binario rápido de leer) ---
    df_ues_liviano.to_parquet(f"{CARPETA_SALIDA}/meteo_ues.parquet")
    df_eep_liviano.to_parquet(f"{CARPETA_SALIDA}/meteo_eep.parquet")

    print(f"  Exportado: meteo_ues.parquet  ({len(df_ues_liviano):,} filas, "
          f"{len(cols_ues)} columnas)")
    print(f"  Exportado: meteo_eep.parquet  ({len(df_eep_liviano):,} filas, "
          f"{len(cols_eep)} columnas)")

    # --- 4. Pre-calcular estadísticos mensuales (usa tu motor matemático) ---
    stats_ues = calcular_estadisticos_mensuales(df_ues_curado, "7GT-UES")
    stats_eep = calcular_estadisticos_mensuales(df_eep_curado, "7GT-EEP")

    # --- 5. Guardar estadísticos en JSON ---
    # Solo las variables del dashboard, para no inflar el archivo
    stats_export = {"UES": {}, "EEP": {}}

    for periodo, variables in stats_ues.items():
        stats_export["UES"][periodo] = {
            k: v for k, v in variables.items() if k in VARIABLES_METEO_DASHBOARD
        }
    for periodo, variables in stats_eep.items():
        stats_export["EEP"][periodo] = {
            k: v for k, v in variables.items() if k in VARIABLES_METEO_DASHBOARD
        }

    with open(f"{CARPETA_SALIDA}/meteo_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats_export, f, ensure_ascii=False, indent=2)

    print(f"  Exportado: meteo_stats.json")
    print("=" * 60 + "\n")

    return df_ues_liviano, df_eep_liviano, stats_export


# ════════════════════════════════════════════════════════════
# SECCIÓN 2 — PIPELINE FOTOVOLTAICO
# ════════════════════════════════════════════════════════════

def procesar_fotovoltaico(carpetas_por_anio):
    """
    Ejecuta el pipeline completo de la Tarea 2 (carga, curación,
    estadísticos) y exporta versiones livianas para el dashboard.

    Parámetros:
        carpetas_por_anio (dict): {2023: "ruta/2023/", 2024: ..., ...}
    """

    print("\n" + "=" * 60)
    print("  PROCESANDO DATOS FOTOVOLTAICOS")
    print("=" * 60)

    inversores_activos_global = set()
    stats_export = {}

    for anio, carpeta in carpetas_por_anio.items():

        if not os.path.isdir(carpeta):
            print(f"  [AVISO] Carpeta no encontrada, se omite: {carpeta}")
            continue

        # --- 1. Carga y curación ---
        df_fv = cargar_carpeta_fotovoltaica(carpeta)
        if len(df_fv) == 0:
            continue

        df_fv_curado = curar_dataframe_fv(df_fv, str(anio))

        # --- 2. Detectar columnas válidas (excluye inversores muertos) ---
        columnas_validas = obtener_columnas_validas_fv(df_fv_curado)

        # --- 3. Filtrar a piranómetro + variables de inversor ---
        cols_dashboard = []
        for col in columnas_validas:
            if col in VARIABLES_FV_PIRANOMETRO:
                cols_dashboard.append(col)
                continue
            for prefijo in PREFIJOS_FV_INVERSOR:
                if col.startswith(prefijo):
                    cols_dashboard.append(col)
                    inversores_activos_global.add(col.split("_", 1)[1])
                    break

        df_liviano = df_fv_curado[cols_dashboard].copy()

        # --- 4. Exportar a parquet ---
        ruta_parquet = f"{CARPETA_SALIDA}/fv_{anio}.parquet"
        df_liviano.to_parquet(ruta_parquet)
        print(f"  Exportado: fv_{anio}.parquet  ({len(df_liviano):,} filas, "
              f"{len(cols_dashboard)} columnas)")

        # --- 5. Pre-calcular estadísticos mensuales ---
        stats_anio = calcular_estadisticos_mensuales_fv(df_fv_curado, str(anio))

        stats_export[str(anio)] = {}
        for periodo, variables in stats_anio.items():
            stats_export[str(anio)][periodo] = {
                k: v for k, v in variables.items() if k in cols_dashboard
            }

    # --- 6. Guardar estadísticos e inversores activos ---
    with open(f"{CARPETA_SALIDA}/fv_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats_export, f, ensure_ascii=False, indent=2)

    with open(f"{CARPETA_SALIDA}/fv_inversores_activos.json", "w", encoding="utf-8") as f:
        json.dump(sorted(inversores_activos_global), f, ensure_ascii=False, indent=2)

    print(f"  Exportado: fv_stats.json")
    print(f"  Inversores activos detectados: {sorted(inversores_activos_global)}")
    print("=" * 60 + "\n")

    return stats_export


# ════════════════════════════════════════════════════════════
# EJECUCIÓN PRINCIPAL
# ════════════════════════════════════════════════════════════

if __name__ == "__main__":

    # ── Rutas meteorológicas (ajusta a tu entorno) ────────────
    ARCHIVOS_UES = [
        "/home/ues/code/TAREA01/7GT-UES_1-1-25_12-00_AM_1_Year_1779324630_v2.csv",
        "/home/ues/code/TAREA01/7GT-UES_1-1-26_12-00_AM_1_Year_1781286375_v2.csv",
    ]
    ARCHIVOS_EEP = [
        "/home/ues/code/TAREA01/7GT-EEP_1-1-25_12-00_AM_1_Year_1779324867_v2.csv",
        "/home/ues/code/TAREA01/7GT-EEP_1-1-26_12-00_AM_1_Year_1781286714_v2.csv",
    ]

    # ── Rutas fotovoltaicas (ajusta a tu entorno) ─────────────
    CARPETAS_FV = {
        2023: "/home/ues/code/TAREA01/planta_fotovoltaica/2023/",
        2024: "/home/ues/code/TAREA01/planta_fotovoltaica/2024/",
        2025: "/home/ues/code/TAREA01/planta_fotovoltaica/2025/",
        2026: "/home/ues/code/TAREA01/planta_fotovoltaica/2026/",
    }

    print("\n" + "#" * 60)
    print("#  INICIANDO PRE-PROCESAMIENTO COMPLETO DEL DASHBOARD")
    print("#" * 60)

    procesar_meteorologico(ARCHIVOS_UES, ARCHIVOS_EEP)
    procesar_fotovoltaico(CARPETAS_FV)

    print("\n✓ Pre-procesamiento completo. Archivos listos en:",
          os.path.abspath(CARPETA_SALIDA))