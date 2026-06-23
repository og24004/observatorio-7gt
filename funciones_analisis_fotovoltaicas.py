"""
Universidad de El Salvador
Facultad de Ingeniería y Arquitectura
Escuela de Ingenería Eléctrica
Análisis Númerico | ANN115

Tarea 02: PROYECTO DE PROGRAMACIÓN NUMÉRICA Y ANÁLISIS DE PLANTAS FOTOVOLTACIAS

Docente: PhD. e Ing. Carlos Osmín Pocasangre Jiménez
Integrantes:
- Orellana García, Sergio Alejandro | OG24004 
- Aquino González, Fausto Isaías | AG24017 
- Rivera Ayala Roberto Alessandro | RA22029
- Barrera Polanco Edgar José | BP23009 
- Rodríguez Sandoval Nelson Eduardo | RS23029 

En este archivo se encuentran todas las funciones necesarias para el archivo "Tarea_ANN115.ipynb" 
Reutiliza librerías previamente desarrolladas para la unidad de Álgebra Lineal y Estadística e incorpora nuevas 
funciones para el aálisis de plantas fotovoltaicas de la tarea 02
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
sys.setrecursionlimit(10000)

# Importar motor matemático del proyecto climático
from funciones_analisis_climatico import (
    _quicksort,
    _calcular_percentil,
    calcular_estadisticos,
    calcular_bins_sturges,
    raiz_cuadrada,
    Datos,
    Estadistica,
    interpolar_serie_lineal,
)

# ── PARÁMETROS GLOBALES ───────────────────────────────────────
ENCODING_FV = "latin-1"
SEPARADOR_FV = ";"
SKIP_ROWS_FV = 4      # L0: versión, L1: vacía, L2: dispositivos, L3: IDs

# Columnas a excluir del análisis estadístico
# (texto, flags, redundancias en otras unidades)
COLUMNAS_EXCLUIR_FV = [
    "Error", "Mode", "Power On", "Serial Number",
    "TmpAmb F", "TmpAmb K",     # redundantes con TmpAmb C
    "TmpMdul F", "TmpMdul K",   # redundantes con TmpMdul C
]

# Variables continuas del piranómetro para estadísticos
COLUMNAS_PYRA = [
    "envhmdt",      # Humedad ambiental (%)
    "envpress",     # Presión ambiental (hPa)
    "IntSolIrr",    # Irradiancia solar (W/m²)
    "SMA-h-On",     # Horas de operación acumuladas (h)
    "TmpAmb C",     # Temperatura ambiente (°C)
    "TmpMdul C",    # Temperatura del módulo (°C)
]

# Variables continuas del inversor para estadísticos
COLUMNAS_WR = [
    "E-Total",      # Energía total generada (kWh)
    "Fac",          # Frecuencia AC (Hz)
    "h-On",         # Horas encendido (h)
    "h-Total",      # Horas totales (h)
    "Iac",          # Corriente AC (mA)
    "Ipv",          # Corriente DC del panel (A)
    "Pac",          # Potencia AC activa (W)
    "Temperature",  # Temperatura interna del inversor (°C)
    "Vac",          # Voltaje AC (V)
    "Vpv",          # Voltaje DC del panel (V)
    "CO2 saved",    # CO2 ahorrado (lbs)
]

# Inversores sin datos en toda la serie histórica — excluir del análisis
INVERSORES_SIN_DATOS = ["INV18", "INV19", "INV20", "INV21",
                         "INV22", "INV23", "INV25", "INV28",
                         "INV29", "INV30"]

# Sensores con fallo total en algún año 
SENSORES_FALLO_TOTAL = {
    "PYRA0102_2026": "Piranómetro sin datos en todo 2026",
    "INV18_todos"  : "Inversor 2 sin datos en toda la serie",
}

# Funciones para Fase 1

# función para carga de un archivo diario
def cargar_dia_fotovoltaico(ruta_archivo):
    """
    Carga un archivo CSV diario de la planta fotovoltaica y devuelve
    un DataFrame con índice DatetimeIndex completo (fecha + hora).

    Particularidades respecto a WeatherLink:
      - Separador: punto y coma (;) en lugar de coma
      - Cabecera doble: L4=variables, L5=unidades
      - La fecha NO está en el archivo — se extrae del nombre del archivo
      - Los dispositivos se detectan dinámicamente desde L2
      - Columnas duplicadas (3 inversores) se renombran con sufijo
        _INV1, _INV2, _INV3 para distinguirlas

    Parámetros:
        ruta_archivo (str): ruta al archivo .csv diario

    Retorna:
        df (DataFrame): datos con índice DatetimeIndex y columnas
                        renombradas por dispositivo
    """

    # ── 1. EXTRAER FECHA DEL NOMBRE DEL ARCHIVO ───────────────
    # Formato esperado: YYYY-MM-DD.csv
    nombre = os.path.basename(ruta_archivo)       # "2025-01-01.csv"
    fecha_str = nombre.replace(".csv", "")         # "2025-01-01"
    fecha_base = pd.to_datetime(fecha_str, format="%Y-%m-%d")

    # ── 2. LEER METADATOS PARA DETECTAR DISPOSITIVOS ──────────
    with open(ruta_archivo, encoding=ENCODING_FV) as f:
        lineas = f.readlines()

    # L2: nombres de dispositivos por columna
    dispositivos = lineas[2].strip().split(SEPARADOR_FV)
    # L4: nombres de variables (cabecera principal)
    variables    = lineas[4].strip().split(SEPARADOR_FV)

    # ── 3. CONSTRUIR NOMBRES DE COLUMNAS ÚNICOS ───────────────
    # Problema: hay 3 bloques WR725UAE con las mismas variables
    # Solución: numerar cada aparición del dispositivo
    conteo_dispositivo = {}
    nombres_columnas   = []

    for i, var in enumerate(variables):
        disp = dispositivos[i] if i < len(dispositivos) else ""
        disp = disp.strip()
        var  = var.strip()

        if i == 0:
            # Primera columna siempre es TimeStamp
            nombres_columnas.append("TimeStamp")
            continue

        if not var:
            nombres_columnas.append(f"col_{i}")
            continue

        # Contar instancias del mismo dispositivo
        if disp not in conteo_dispositivo:
            conteo_dispositivo[disp] = 0
        conteo_dispositivo[disp] += 1
        instancia = conteo_dispositivo[disp]

        # PYRA0102 solo aparece una vez → sin sufijo
        # WR725UAE aparece N veces → sufijo _INV1, _INV2, ...
        if disp == "WR725UAE":
            nombre_col = f"{var}_INV{instancia}"
        elif disp:
            nombre_col = f"{var}_{disp}"
        else:
            nombre_col = var

        nombres_columnas.append(nombre_col)

    # ── 4. LEER DATOS SALTANDO LAS 6 FILAS DE CABECERA ────────
    # skiprows=6: L0 versión, L1 vacía, L2 dispositivos,
    #             L3 IDs, L4 variables, L5 unidades
    df = pd.read_csv(
        ruta_archivo,
        sep=SEPARADOR_FV,
        skiprows=6,
        encoding=ENCODING_FV,
        header=None,
        names=nombres_columnas,
        na_values=["", " ", "---", "nan"],
    )

    # ── 5. CONSTRUIR ÍNDICE DATETIME COMPLETO ─────────────────
    # Los timestamps son solo HH:MM — combinamos con la fecha del archivo
    timestamps = []
    for t in df["TimeStamp"]:
        try:
            hora = pd.to_datetime(str(t).strip(), format="%H:%M")
            ts   = fecha_base.replace(
                hour=hora.hour, minute=hora.minute, second=0
            )
            timestamps.append(ts)
        except Exception:
            timestamps.append(pd.NaT)

    df.index = pd.DatetimeIndex(timestamps)
    df.drop(columns=["TimeStamp"], inplace=True)

    # ── 6. CONVERTIR COLUMNAS NUMÉRICAS A FLOAT ───────────────
    for col in df.columns:
        if col in COLUMNAS_EXCLUIR_FV or col.startswith("Error") \
                or col.startswith("Mode") or col.startswith("Power"):
            continue
        try:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        except Exception:
            pass

    return df

def cargar_carpeta_fotovoltaica(ruta_carpeta, fecha_inicio=None, fecha_fin=None):
    """
    Carga y concatena todos los archivos CSV diarios de una carpeta,
    ordenados cronológicamente.

    El orden se determina a partir del nombre del archivo (YYYY-MM-DD),
    usando un algoritmo de ordenamiento explícito — sin os.listdir()
    sorted() sobre fechas directamente.

    Parámetros:
        ruta_carpeta (str)       : ruta a la carpeta con los CSV diarios
        fecha_inicio (Timestamp) : filtro de inicio (opcional)
        fecha_fin    (Timestamp) : filtro de fin (opcional)

    Retorna:
        df_total (DataFrame): serie temporal continua con todos los días
    """

    # 1. LISTAR Y ORDENAR ARCHIVOS CSV 
    # Recopilar todos los .csv de la carpeta
    todos_archivos = []
    for nombre in os.listdir(ruta_carpeta):
        if nombre.endswith(".csv"):
            todos_archivos.append(nombre)

    # Ordenar por nombre (YYYY-MM-DD.csv → orden cronológico natural)
    todos_archivos = _quicksort(todos_archivos)

    print(f"\n{'='*55}")
    print(f"  CARGA FOTOVOLTAICA — {ruta_carpeta}")
    print(f"{'='*55}")
    print(f"  Archivos CSV encontrados: {len(todos_archivos)}")

    # 2. CARGAR CADA DÍA 
    fragmentos = []
    errores    = []

    for nombre in todos_archivos:
        ruta_completa = os.path.join(ruta_carpeta, nombre)
        try:
            df_dia = cargar_dia_fotovoltaico(ruta_completa)
            if len(df_dia) > 0:
                fragmentos.append(df_dia)
        except Exception as e:
            errores.append(f"{nombre}: {e}")

    if errores:
        print(f"  Advertencia — {len(errores)} archivos con error:")
        for err in errores[:5]:   # mostrar solo los primeros 5
            print(f"    {err}")

    if not fragmentos:
        print("  ERROR: no se cargó ningún archivo.")
        return pd.DataFrame()

    # 3. CONCATENAR Y ORDENAR 
    df_total = pd.concat(fragmentos, axis=0)
    df_total.sort_index(inplace=True)
    df_total = df_total[~df_total.index.duplicated(keep="first")]

    n_antes = len(df_total)
    df_total = df_total[df_total.index.notna()]
    n_descartados = n_antes - len(df_total)
    if n_descartados > 0:
        print(f"  Advertencia: {n_descartados} registros con timestamp "f"inválido descartados")

    # 4. FILTRO TEMPORAL OPCIONAL 
    if fecha_inicio is not None:
        df_total = df_total[df_total.index >= fecha_inicio]
    if fecha_fin is not None:
        df_total = df_total[df_total.index <= fecha_fin]

    print(f"  Registros totales : {len(df_total):>8,}")
    print(f"  Desde : {df_total.index.min()}")
    print(f"  Hasta : {df_total.index.max()}")
    print(f"{'='*55}\n")

    return df_total

# Funciones para la curación de datos, utilizando interpolación
def _interpolar_huecos_pequenos(arreglo, max_hueco=3):
    """
    Variante de interpolar_serie_lineal() que solo rellena huecos
    de NaN cuya longitud sea <= max_hueco registros consecutivos.

    Huecos más largos se dejan como NaN porque representan periodos
    nocturnos o cortes prolongados del inversor — no fallos de sensor.

    Parámetros:
        arreglo   (np.array): serie 1D con NaN
        max_hueco (int)     : máximo de NaN consecutivos a interpolar

    Retorna:
        resultado (np.array): serie con huecos pequeños interpolados
    """
    n         = len(arreglo)
    resultado = arreglo.copy()

    i = 0
    while i < n:

        if resultado[i] != resultado[i]:   # es NaN

            inicio_hueco = i
            j = i + 1
            while j < n and resultado[j] != resultado[j]:
                j += 1
            fin_hueco    = j
            largo_hueco  = fin_hueco - inicio_hueco

            # Solo interpolar si el hueco es pequeño Y tiene vecinos
            if largo_hueco <= max_hueco and inicio_hueco > 0 and fin_hueco < n:
                y0 = resultado[inicio_hueco - 1]
                y1 = resultado[fin_hueco]
                x0 = inicio_hueco - 1
                x1 = fin_hueco

                for k in range(inicio_hueco, fin_hueco):
                    fraccion     = (k - x0) / (x1 - x0)
                    resultado[k] = y0 + (y1 - y0) * fraccion

            i = fin_hueco

        else:
            i += 1

    return resultado

def curar_dataframe_fv(df, nombre="DataFrame FV"):
    """
    Aplica curación numérica al DataFrame fotovoltaico:

    1. Identifica y omite columnas no numéricas (Error, Mode, etc.)
    2. Omite columnas redundantes (temperaturas en °F y K)
    3. Aplica interpolar_serie_lineal() a cada columna numérica elegible
    4. Imprime resumen de NaN reparados por columna

    Diferencia clave respecto a curar_dataframe() climático:
    Los NaN nocturnos (irradiancia=0, inversores apagados) son
    estructurales — no se interpolan porque representan ausencia
    real de generación, no fallos de sensor.

    Parámetros:
        df   (DataFrame): salida de cargar_carpeta_fotovoltaica()
        nombre (str)    : etiqueta para el reporte en consola

    Retorna:
        df_curado (DataFrame): copia con NaN de fallo interpolados
    """

    # Columnas que nunca se interpolan
    OMITIR_SIEMPRE = [
        "Error", "Mode", "Power On", "Serial Number",
        "TmpAmb F", "TmpAmb K",
        "TmpMdul F", "TmpMdul K",
        "CO2 saved",
    ]

    # Columnas de inversores donde NaN nocturno es estructural
    # (el inversor está apagado, no es un fallo de lectura)
    # Se interpolan SOLO si el NaN está rodeado de valores no nulos
    COLUMNAS_INV = [
        "E-Total", "Fac", "h-On", "h-Total",
        "Iac", "Ipv", "Pac", "Temperature", "Vac", "Vpv",
    ]

    df_curado = df.copy()

    print(f"\n{'='*60}")
    print(f"  CURACIÓN NUMÉRICA FV — {nombre}")
    print(f"{'='*60}")

    nan_total_antes   = 0
    nan_total_despues = 0

    for columna in df_curado.columns:

        # --- omitir columnas no numéricas o redundantes ---
        omitir = False
        for patron in OMITIR_SIEMPRE:
            if patron in columna:
                omitir = True
                break
        if omitir:
            continue

        # --- convertir a float ---
        try:
            df_curado[columna] = df_curado[columna].astype(float)
        except (ValueError, TypeError):
            continue

        nan_antes = int(df_curado[columna].isna().sum())
        if nan_antes == 0:
            continue

        # --- decidir si es columna de inversor ---
        es_inversor = False
        for nombre_inv in COLUMNAS_INV:
            if columna.startswith(nombre_inv):
                es_inversor = True
                break

        arreglo = np.array(df_curado[columna], dtype=float)

        if es_inversor:
            # Interpolar SOLO huecos pequeños (≤ 3 registros consecutivos)
            # Huecos grandes son noche — no se tocan
            arreglo = _interpolar_huecos_pequenos(arreglo, max_hueco=3)
        else:
            # Columnas PYRA: interpolar todo (sensor siempre activo)
            arreglo = interpolar_serie_lineal(arreglo)

        df_curado[columna] = arreglo

        nan_despues = int(df_curado[columna].isna().sum())
        reparados   = nan_antes - nan_despues
        nan_total_antes   += nan_antes
        nan_total_despues += nan_despues

        print(f"  [OK]  {columna[:50]:<50}  "
              f"NaN antes={nan_antes:>5}  "
              f"reparados={reparados:>5}  "
              f"restantes={nan_despues}")

    print(f"\n  RESUMEN: {nan_total_antes} NaN procesados → "
          f"{nan_total_despues} restantes (NaN nocturnos preservados)")
    print(f"{'='*60}\n")

    return df_curado

# Funciones para Fase 2:

def obtener_columnas_validas_fv(df_curado):
    """
    Detecta dinámicamente qué columnas tienen datos suficientes
    para calcular estadísticos, excluyendo:
      - Inversores sin datos (100% NaN)
      - Columnas no numéricas
      - Columnas excluidas por parámetro

    Retorna:
        columnas_validas (list): nombres de columnas analizables
    """
    columnas_validas = []

    for columna in df_curado.columns:

        # Excluir columnas de texto/flags
        omitir = False
        for patron in COLUMNAS_EXCLUIR_FV:
            if patron in columna:
                omitir = True
                break
        if omitir:
            continue

        # Excluir inversores sin datos
        for inv in INVERSORES_SIN_DATOS:
            if inv in columna:
                omitir = True
                break
        if omitir:
            continue

        # Verificar que tenga al menos algunos datos válidos
        try:
            serie = df_curado[columna].astype(float)
            n_validos = 0
            for v in serie:
                if v == v:
                    n_validos += 1
            if n_validos > 10:
                columnas_validas.append(columna)
        except Exception:
            continue

    return columnas_validas

def calcular_estadisticos_mensuales_fv(df_curado, nombre="FV"):
    """
    Calcula estadísticos descriptivos mensuales para todas las
    columnas válidas del DataFrame fotovoltaico.

    Diferencia clave respecto a la versión climática:
    Los NaN nocturnos se excluyen del cálculo (ya los filtra
    calcular_estadisticos() con el bucle de limpieza interno),
    por lo que los estadísticos reflejan solo las horas de operación
    real de la planta.

    Parámetros:
        df_curado (DataFrame): datos curados
        nombre    (str)      : etiqueta para consola

    Retorna:
        resultados (dict): resultados[periodo][columna] = dict_stats
    """

    columnas_validas = obtener_columnas_validas_fv(df_curado)

    # Obtener meses únicos
    meses = []
    for ts in df_curado.index:
        if pd.isna(ts):         
            continue
        periodo = f"{ts.year}-{ts.month:02d}"
        if periodo not in meses:
            meses.append(periodo)

    resultados = {}

    print(f"\n{'='*55}")
    print(f"  ESTADÍSTICOS MENSUALES FV — {nombre}")
    print(f"  Columnas analizadas: {len(columnas_validas)}")
    print(f"{'='*55}")

    for mes in meses:

        resultados[mes] = {}

        # Filtrar mes con bucle explícito
        mascara = []
        for ts in df_curado.index:
            if pd.isna(ts):
                mascara.append(False)
                continue
            mascara.append(f"{ts.year}-{ts.month:02d}" == mes)

        df_mes = df_curado[mascara]

        for columna in columnas_validas:
            serie = np.array(df_mes[columna], dtype=float)
            resultados[mes][columna] = calcular_estadisticos(serie)

        print(f"  [{mes}]  {len(df_mes):>6} registros  "
              f"({sum(mascara)} filas del mes)")

    # Histórico total
    resultados['HISTORICO'] = {}
    for columna in columnas_validas:
        serie = np.array(df_curado[columna], dtype=float)
        resultados['HISTORICO'][columna] = calcular_estadisticos(serie)

    print(f"  [HISTÓRICO]  {len(df_curado):>6} registros totales")
    print(f"{'='*55}\n")

    return resultados

# Funciones para Fase 3:

def graficar_histograma_fv(df_curado, columna, nombre_planta="Planta FV",
                            color_barras="#FF9800", color_media="#E53935",
                            color_mediana="#43A047"):
    """
    Genera un histograma de frecuencias para una variable fotovoltaica
    continua, calculando bins dinámicamente con la Regla de Sturges.

    Los valores 0 (registros nocturnos en irradiancia/potencia) se
    incluyen intencionalmente — reflejan el ciclo día/noche real de
    la planta, no se tratan como datos faltantes.

    Parámetros:
        df_curado     (DataFrame): datos FV curados
        columna       (str)      : nombre exacto de la columna
        nombre_planta (str)      : etiqueta para el título
        color_barras  (str)      : color hex de las barras (naranja solar
                                    por defecto, distinto del azul climático)
        color_media   (str)      : color de la línea de media
        color_mediana (str)      : color de la línea de mediana
    """

    serie = np.array(df_curado[columna], dtype=float)

    datos = []
    for v in serie:
        if v == v:
            datos.append(float(v))

    n = len(datos)
    if n == 0:
        print(f"  Sin datos para graficar: {columna}")
        return

    k, ancho, minimo, maximo = calcular_bins_sturges(np.array(datos))

    bordes = []
    for i in range(k + 1):
        bordes.append(minimo + i * ancho)
    bordes[-1] = maximo + 1e-9

    frecuencias = [0] * k
    for v in datos:
        for i in range(k):
            if bordes[i] <= v < bordes[i + 1]:
                frecuencias[i] += 1
                break

    suma = 0.0
    for v in datos:
        suma += v
    media = suma / n

    ordenados = _quicksort(datos)
    mediana   = _calcular_percentil(ordenados, 50)

    etiquetas = []
    for i in range(k):
        etiquetas.append(f"[{bordes[i]:.1f}, {bordes[i+1]:.1f})")

    fig, ax = plt.subplots(figsize=(12, 5))
    posiciones = list(range(k))

    ax.bar(posiciones, frecuencias, width=1.0,
           color=color_barras, edgecolor="#cccccc",
           linewidth=0.5, alpha=0.88, label="Frecuencia")

    pos_media   = (media   - minimo) / ancho
    pos_mediana = (mediana - minimo) / ancho

    ax.axvline(x=pos_media,   color=color_media,   linewidth=2,
               linestyle="--", label=f"Media = {media:.2f}")
    ax.axvline(x=pos_mediana, color=color_mediana, linewidth=2,
               linestyle=":",  label=f"Mediana = {mediana:.2f}")

    ax.set_xticks(posiciones)
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=8)
    ax.set_xlabel(columna, fontsize=11)
    ax.set_ylabel("Frecuencia absoluta", fontsize=11)
    ax.set_title(
        f"Histograma de Frecuencias — {columna}\n"
        f"{nombre_planta}  |  n={n:,}  |  "
        f"Bins={k} (Regla de Sturges)  |  incluye ceros nocturnos",
        fontsize=12, fontweight="bold"
    )
    ax.legend(fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.show()

def graficar_boxplot_mensual_fv(df_curado, columna, nombre_planta="Planta FV"):
    """
    Genera un diagrama de caja y bigotes mensual para una variable
    fotovoltaica continua, usando el mismo algoritmo manual de
    percentiles y criterio de Tukey que el proyecto climático.

    Los ceros nocturnos se incluyen — esto hace que variables como
    irradiancia o potencia tengan P25 muy bajo o igual a 0 en la
    mayoría de meses, lo cual es correcto: la mitad del día no hay sol.

    Parámetros:
        df_curado     (DataFrame): datos FV curados
        columna       (str)      : variable a graficar
        nombre_planta (str)      : etiqueta para el título
    """

    meses = []
    for ts in df_curado.index:
        if pd.isna(ts):
            continue
        periodo = f"{ts.year}-{ts.month:02d}"
        if periodo not in meses:
            meses.append(periodo)

    datos_por_mes = []

    for mes in meses:

        mascara = []
        for ts in df_curado.index:
            if pd.isna(ts):
                mascara.append(False)
                continue
            mascara.append(f"{ts.year}-{ts.month:02d}" == mes)

        serie = []
        for v, m in zip(df_curado[columna], mascara):
            if m and v == v:
                serie.append(float(v))

        if len(serie) < 4:
            continue

        ordenados = _quicksort(serie)
        p25 = _calcular_percentil(ordenados, 25)
        p50 = _calcular_percentil(ordenados, 50)
        p75 = _calcular_percentil(ordenados, 75)
        iqr = p75 - p25

        limite_inf = p25 - 1.5 * iqr
        limite_sup = p75 + 1.5 * iqr

        bigote_inf = ordenados[0]
        for v in ordenados:
            if v >= limite_inf:
                bigote_inf = v
                break

        bigote_sup = ordenados[-1]
        for v in reversed(ordenados):
            if v <= limite_sup:
                bigote_sup = v
                break

        outliers = []
        for v in ordenados:
            if v < bigote_inf or v > bigote_sup:
                outliers.append(v)

        datos_por_mes.append({
            'mes': mes, 'p25': p25, 'p50': p50, 'p75': p75,
            'bigote_inf': bigote_inf, 'bigote_sup': bigote_sup,
            'outliers': outliers, 'n': len(serie),
        })

    n_meses = len(datos_por_mes)
    if n_meses == 0:
        print("Sin datos suficientes para graficar.")
        return

    fig, ax = plt.subplots(figsize=(max(14, n_meses * 0.85), 6))

    def color_anio(mes_str):
        anio = int(mes_str[:4])
        paleta = {
            2023: "#EF6C00",  # naranja oscuro
            2024: "#FB8C00",  # naranja medio
            2025: "#FFB74D",  # naranja claro
            2026: "#FFD54F",  # amarillo
        }
        return paleta.get(anio, "#FF9800")

    for i, d in enumerate(datos_por_mes):
        x     = i + 1
        ancho = 0.5
        color = color_anio(d['mes'])

        ax.add_patch(plt.Rectangle(
            (x - ancho / 2, d['p25']), ancho, d['p75'] - d['p25'],
            linewidth=1.5, edgecolor=color, facecolor=color,
            alpha=0.3, zorder=2,
        ))
        ax.plot([x - ancho/2, x + ancho/2], [d['p50'], d['p50']],
                color=color, linewidth=2.5, zorder=3)
        ax.plot([x, x], [d['bigote_inf'], d['p25']],
                color=color, linewidth=1.2, zorder=2)
        ax.plot([x, x], [d['p75'], d['bigote_sup']],
                color=color, linewidth=1.2, zorder=2)

        semi = ancho * 0.35
        ax.plot([x - semi, x + semi], [d['bigote_inf']]*2,
                color=color, linewidth=1.2, zorder=2)
        ax.plot([x - semi, x + semi], [d['bigote_sup']]*2,
                color=color, linewidth=1.2, zorder=2)

        for ov in d['outliers']:
            ax.plot(x, ov, marker="o", markersize=3,
                    color=color, alpha=0.5, zorder=4)

        ax.text(x, d['bigote_inf'] - (d['bigote_sup']-d['bigote_inf'])*0.04,
                f"n={d['n']}", ha="center", va="top",
                fontsize=6.5, color="#555555")

    posiciones  = list(range(1, n_meses + 1))
    etiquetas_x = [d['mes'] for d in datos_por_mes]
    ax.set_xticks(posiciones)
    ax.set_xticklabels(etiquetas_x, rotation=45, ha="right", fontsize=8)

    from matplotlib.patches import Patch
    leyenda = [
        Patch(facecolor="#EF6C00", alpha=0.5, label="2023"),
        Patch(facecolor="#FB8C00", alpha=0.5, label="2024"),
        Patch(facecolor="#FFB74D", alpha=0.5, label="2025"),
        Patch(facecolor="#FFD54F", alpha=0.5, label="2026"),
    ]
    ax.legend(handles=leyenda, fontsize=9, loc="upper right")

    ax.set_ylabel(columna, fontsize=11)
    ax.set_title(
        f"Diagrama de Caja y Bigotes Mensual — {columna}\n"
        f"{nombre_planta}  |  Bigotes: criterio de Tukey  |  "
        f"incluye ceros nocturnos",
        fontsize=12, fontweight="bold",
    )
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_xlim(0.3, n_meses + 0.7)

    plt.tight_layout()
    plt.show()