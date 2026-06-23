"""
Universidad de El Salvador
Facultad de Ingneiería y Arquitectura
Análisis Numérico

Alumno: Sergio Alejandro Orellana García - OG24004

Clase Estadistica para Parcial #2
El presente archivo contiene la implementación de la clase Datos y la clase AjusteDeCurvas

Para Clase Datos:
Atributos:
    - datos: atributo que almacena los datos leídos desde archivos, es capaz de almacenar distintas cantidades de columnas de datos
    - filas: atributo que almacena la cantidad de filas de datos leídos desde archivos
    - columnas: atributo que almacena la cantidad de columnas de datos leídos desde archivos
Métodos:
    - constructor: recibe una serie de datos o una lista de pares de datos y determina el tipo de dato, así como el número de datos
    - leer_archivo: método que lee datos desde un archivo, creando una tabla de datos con múltiples columnas y filas
    - leer_archivo_pmu: método que lee datos desde un archivo pmu, filtrando por el día deseado para analizar.
    - obtener_serie: método que extrae una columna específica de la tabla de datos y la devuelve como una serie de datos
    - obtener pares: método que extrae dos columnas específicas de la tabla de datos y las devuelve como una lista de pares de datos
    - obtener_x_y: método que extrae dos columnas específicas de la tabla de datos y las devuelve como dos listas separadas, una para X y otra para Y
    - imprimir: método que imprime los datos almacenados en la clase, ya sea la serie o los pares de datos, dependiendo del tipo de dato almacenado

Para Clase Estadistica:
Atributos:
    - datos: instancia de la clase Datos que contiene los datos a ajustar
Métodos:
    Métodos generales:
    - constructor: recibe una instancia de la clase Datos y la almacena en el atributo datos
    - limpiar_datos: método que limpia los datos de la serie, eliminando valores nulos o no numéricos
    - ordenar_datos: Método para ordenar los datos, para series, pares de datos o tablas de datos de múltiples columnas.
    - valor_maximo: método que devuelve el valor máximo de una lista de datos
    - valor_minimo: método que devuelve el valor mínimo de una lista de datos
    - buscar_valores_en_intervalo: método que busca y devuelve la cantidad de valores y los índices de los valores que se encuentran dentro de un intervalo definido por un valor mínimo y un valor máximo
    
    Estadística Básica:
    - media_aritmetica: método que calcula la media aritmética de una lista de datos
    - mediana: método que calcula la mediana de una lista de datos
    - moda: método que calcula la moda de una lista de datos
    - sumatoria_de_datos: método que calcula la sumatoria de una lista de datos
    - desviacion_estandar_con_media: método que calcula la desviación estándar de una lista de datos, requiere calcular la media previamente
    - desviacion_estandar_sin_media: método que calcula la desviación estándar de una lista de datos sin necesidad de calcular la media previamente
    - varianza: método que calcula la varianza de una lista de datos
    - rango: método que calcula el rango de una lista de datos
    - percentil: método que calcula el percentil de una lista de datos
    - coeficiente_variacion: método que calcula el coeficiente de variación de una lista de datos
    - histograma: método que genera un histograma de la serie de datos utilizando la biblioteca matplotlib

    Ajuste de Curvas por mínimos cuadrados:
    - regresion_lineal: método que realiza un ajuste lineal a los pares de datos
    - regresion_potencial: método que realiza un ajuste potencial a los pares de datos
    - regresion_exponencial: método que realiza un ajuste exponencial a los pares de datos
    - regresion_logaritmica: método que realiza un ajuste logarítmico a los pares de datos
    - regresion_polinomial: método que realiza un ajuste polinomial a los pares de datos, recibiendo como parámetro el grado del polinomio a ajustar. Reutiliza métodos de resolución de sistemas de ecuaciones lineales de la clase AlgebraLineal.
    - coeficiente_determinacion: método que calcula el coeficiente de determinación R^2 para un ajuste de curva 
    - plot_regresion: método que plotea la función encontrada por el método regresión por mínimos cuadrados, así como la serie de datos sobre la que se operó.
    
    Interpolación:
    - interpolacion_lineal: método que realiza una interpolación lineal 
    - interpolacion_cuadratica: método que realiza una interpolación cuadrática 
    - interpolacion_polinomial: método que realiza una interpolación polinomial, recibiendo como parámetro el grado del polinomio a ajustar
    - interpolacion_lagrange: método que realiza una interpolación utilizando el método de Lagrange
    - plot_interpolacion: método que grafica los puntos de datos y la curva de interpolación utilizando la biblioteca matplotlib

"""

import numpy as np
import matplotlib.pyplot as plt
from yaml import warnings
from algebra_lineal import Matriz, AlgebraLineal

class Datos:
    # Constructor de la clase Datos, manejará tablas de datos obtenidas desde archivos, almacenando la cantidad de filas y columnas
    def __init__(self, datos):

        # Conversión a numpy array
        self.datos = np.array(datos, dtype=float)

        # Validando que se hayan proporcionado datos
        if self.datos.size == 0:
            raise ValueError("No se proporcionaron datos")
        
        # Conversión de serie unidimensional a un array de una sola dimensión
        if self.datos.ndim == 2 and self.datos.shape[1] == 1:
            self.datos = self.datos.flatten()
        
        # Identificando caso de serie unidimensional de datos
        if self.datos.ndim == 1:
            # Número de elementos de la serie
            self.filas = self.datos.shape[0]
            # Una serie se considera una sola columna
            self.columnas = 1

        # Identificando caso de tabla de datos con múltiples columnas
        elif self.datos.ndim == 2:
            # Cantidad de filas
            self.filas = self.datos.shape[0]
            # Cantidad de columnas
            self.columnas = self.datos.shape[1]
        
        else:

            raise ValueError("Los datos deben ser un arreglo unidimensional o bidimensional")

    # Método para leer datos desde un archivo, creando una tabla de datos con múltiples columnas y filas
    @classmethod
    def leer_archivo(cls,nombre_archivo,delimiter=",",skip_header=0,comments="#"):
        try:
            datos_raw = np.genfromtxt(nombre_archivo,delimiter=delimiter,skip_header=skip_header,comments=comments,dtype=float)

            if datos_raw.size == 0:
                raise ValueError("El archivo está vacío")
            
            # Validar que el archivo contenga datos numéricos, en caso de que se hayan leído datos no numéricos, se lanzará una advertencia
            if np.any(np.isnan(datos_raw)) or np.any(np.isinf(datos_raw)):
                print("El archivo contiene valores NaN o infinitos. Usar limpiar_datos() antes de operar.")
            
            return cls(datos_raw)
        
        except Exception as e:
            raise ValueError(f"Error al leer archivo: {e}")
        
    # Método para leer datos desde un archivo pmu, filtrando por fecha especificada.
    # Método especializado para leer archivos PMU/FDR y extraer
    # únicamente las filas correspondientes a una fecha específica
    @classmethod
    def leer_archivo_pmu(cls, nombre_archivo,fecha_objetivo,x_col,y_col=None,columna_fecha=0,delimiter=",",comments="#"):

        datos_filtrados = []

        try:
            with open(nombre_archivo, "r", encoding="utf-8") as archivo:

                for linea in archivo:

                    linea = linea.strip()

                    # IGNORAR COMENTARIOS Y LÍNEAS VACÍAS
                    if not linea or linea.startswith(comments):
                        continue

                    partes = linea.split(delimiter)

                    # EXTRAER SOLO LA FECHA
                    fecha = partes[columna_fecha].split()[0]

                    # FILTRAR FECHA OBJETIVO
                    if fecha == fecha_objetivo:

                        # CASO 1: SOLO UNA COLUMNA
                        if y_col is None:

                            datos_filtrados.append(float(partes[x_col]))

                        # CASO 2: DOS COLUMNAS
                        else:

                            datos_filtrados.append([float(partes[x_col]),float(partes[y_col])])

            return cls(datos_filtrados)

        except Exception as e:
            raise ValueError(f"Error al leer archivo PMU: {e}")

    @classmethod
    def leer_archivo_clima(cls, nombre_archivo,fecha_inicio=None,fecha_fin=None):

        import csv
        from datetime import datetime

        fechas = []
        temperaturas = []
        humedades = []

        with open(nombre_archivo, "r", encoding="latin-1") as archivo:

            lector = csv.reader(archivo)

            encabezado_encontrado = False

            for fila in lector:

                # BUSCAR ENCABEZADO REAL
                if not encabezado_encontrado:

                    if len(fila) > 0 and fila[0] == "Date & Time":

                        encabezados = fila

                        idx_fecha = encabezados.index("Date & Time")
                        idx_temp  = encabezados.index("Temp - °C")
                        idx_hum   = encabezados.index("Hum - %")

                        encabezado_encontrado = True

                    continue

                # SALTAR FILAS VACÍAS
                if len(fila) == 0:
                    continue

                try:

                    # CONVERTIR FECHA
                    fecha = datetime.strptime(
                    fila[idx_fecha],
                    "%m/%d/%y %I:%M %p"
                    )

                    # FILTRO POR RANGO
                    if fecha_inicio is not None:

                        fecha_ini = datetime.strptime(
                        fecha_inicio,
                        "%d/%m/%Y"
                        )

                        if fecha < fecha_ini:
                            continue

                    if fecha_fin is not None:

                        fecha_fin_dt = datetime.strptime(
                        fecha_fin,
                        "%d/%m/%Y"
                        )

                        # incluir TODO el día final
                        from datetime import timedelta
                        fecha_fin_dt += timedelta(days=1)

                        if fecha >= fecha_fin_dt:
                            continue

                    # DATOS
                    temp = float(fila[idx_temp])
                    hum  = float(fila[idx_hum])

                    fechas.append(fecha)
                    temperaturas.append(temp)
                    humedades.append(hum)

                except:
                    continue

        return fechas, temperaturas, humedades

    # Método para extraer una columna específica de la tabla de datos y devolverla como una serie de datos
    def obtener_serie(self,columna):
        if self.columnas == 1:

            if columna != 0:
                raise ValueError("La serie de datos solo posee una columna")

            return self.datos

        if columna < 0 or columna >= self.columnas:
            raise ValueError("Índice de columna inválido")

        return self.datos[:, columna]

    # Método para extraer dos columnas específicas de la tabla de datos y devolverlas como una lista de pares de datos
    def obtener_pares(self, col_x, col_y):
        if self.columnas < 2:
            raise ValueError("No existen suficientes columnas para formar pares")

        if col_x < 0 or col_x >= self.columnas:
            raise ValueError("Índice de columna X inválido")

        if col_y < 0 or col_y >= self.columnas:
            raise ValueError("Índice de columna Y inválido")

        if col_x == col_y:
            raise ValueError("Las columnas X y Y deben ser diferentes")

        return self.datos[:, [col_x, col_y]]
    
    # Método para extraer dos columnas específicas de la tabla de datos y devolverlas como dos listas de pares de datos, una para X y otra para Y
    def obtener_x_y(self, col_x=0, col_y=1):
        pares = self.obtener_pares(col_x, col_y)
        return pares[:, 0], pares[:, 1]

    # Método para imprimir los datos almacenados en la clase, ya sea la serie o los pares de datos, dependiendo del tipo de dato almacenado
    def imprimir(self,titulos=None,precision=4):

        # CASO 1: SERIE DE DATOS
        if self.datos.ndim == 1:

            # Título por defecto
            if titulos is None:
                titulos = ["X"]

            # Validación de títulos
            if len(titulos) != 1:
                raise ValueError("Una serie debe tener únicamente un título")

            print("\n========== SERIE DE DATOS ==========\n")

            # Encabezado
            print(f"{'Indice':<10}{titulos[0]:<15}")

            # Datos
            for i, valor in enumerate(self.datos):

                print(f"{i:<10}"f"{valor:<15.{precision}f}")


        # CASO 2: PARES O TABLAS DE DATOS
        elif self.datos.ndim == 2:

            # Títulos por defecto
            if titulos is None:

                if self.columnas == 2:
                    titulos = ["X", "Y"]

                else:
                    titulos = [f"Columna {i}"for i in range(self.columnas)]

            # Validación de cantidad de títulos
            if len(titulos) != self.columnas:
                raise ValueError("La cantidad de títulos no coincide con el número de columnas")

            print("\n========== DATOS ==========\n")

            # Encabezados
            encabezado = f"{'Indice':<10}"

            for titulo in titulos:
                encabezado += f"{titulo:<15}"

            print(encabezado)

            # Filas
            for i, fila in enumerate(self.datos):

                linea = f"{i:<10}"

                for valor in fila:

                    linea += (f"{valor:<15.{precision}f}")

                print(linea)

        print("\n====================================\n")

class Estadistica:
    # Método constructor de la clase Estadistica, recibe una instancia de la clase Datos y la almacena en el atributo datos
    def __init__(self, datos):

        if not isinstance(datos, Datos):
            raise TypeError("El atributo datos debe ser una instancia de la clase Datos")

        self.datos = datos

    # Método para limpiar los datos de la serie, eliminando valores nulos o no numéricos
    def limpiar_datos(self):
        datos_limpios = self.datos.datos

        # CASO 1: SERIE DE DATOS
        if datos_limpios.ndim == 1:
            mascara = np.isfinite(datos_limpios)
            datos_limpios = datos_limpios[mascara]

        # CASO 2: TABLA O PARES DE DATOS
        elif datos_limpios.ndim == 2:
            mascara = np.all(np.isfinite(datos_limpios), axis=1)
            datos_limpios = datos_limpios[mascara]

        # VALIDACIÓN FINAL
        if datos_limpios.size == 0:
            raise ValueError("Todos los datos fueron eliminados durante la limpieza")

        # ACTUALIZACIÓN DEL OBJETO
        self.datos.datos = datos_limpios

        if datos_limpios.ndim == 1:
            self.datos.filas = datos_limpios.shape[0]
            self.datos.columnas = 1
        else:
            self.datos.filas = datos_limpios.shape[0]
            self.datos.columnas = datos_limpios.shape[1]

    # Método para ordenar los datos, para series, pares de datos o tablas de datos de múltiples columnas.
    def bubble_sort(self, columna=0, inplace=True):
        # COPIA DE LOS DATOS
        arr = self.datos.datos.copy()

        # CASO 1: SERIE DE DATOS
        if arr.ndim == 1:
            n = len(arr)
            for i in range(n):

                for j in range(0, n - i - 1):

                    if arr[j] > arr[j + 1]:

                        arr[j], arr[j + 1] = (arr[j + 1],arr[j])

        # CASO 2: TABLAS O PARES DE DATOS
        elif arr.ndim == 2:

            # Validación de columna
            if columna < 0 or columna >= arr.shape[1]:

                raise ValueError("Índice de columna inválido")

            n = len(arr)

            for i in range(n):

                for j in range(0, n - i - 1):

                    if arr[j, columna] > arr[j + 1, columna]:

                        temp = arr[j].copy()

                        arr[j] = arr[j + 1]

                        arr[j + 1] = temp

        # ACTUALIZAR OBJETO ORIGINAL
        if inplace:

            self.datos.datos = arr

            # Actualización de dimensiones
            if arr.ndim == 1:

                self.datos.filas = len(arr)
                self.datos.columnas = 1

            else:

                self.datos.filas = arr.shape[0]
                self.datos.columnas = arr.shape[1]

        # DEVOLVER COPIA ORDENADA
        else:

            return arr
    
    def _ordenar_serie(self, serie):
        arr = serie.copy()
        n = len(arr)
        for i in range(n):
            for j in range(0, n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr

    # Método que devuelve el valor máximo de una lista de datos
    def valor_maximo(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        max_val = serie[0]
        for valor in serie:
            if valor > max_val:
                max_val = valor
        return max_val

    # Método que devuelve el valor mínimo de una lista de datos
    def valor_minimo(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        min_val = serie[0]
        for valor in serie:
            if valor < min_val:
                min_val = valor
        return min_val
    
    # Método que busca y devuelve la cantidad de valores y los índices de los valores que se encuentran dentro de un intervalo definido por un valor mínimo y un valor máximo
    def buscar_valores_en_intervalo(self, limite_inferior, limite_superior, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        if limite_inferior > limite_superior:
            raise ValueError("El límite inferior no puede ser mayor al límite superior")
    
        serie = self.datos.obtener_serie(columna)
        cantidad = 0
        indices = []
    
        for i in range(len(serie)):
            if limite_inferior <= serie[i] <= limite_superior:
                cantidad += 1
                indices.append(i)
    
        return cantidad, np.array(indices)
    
    # Método que calcula la media aritmética de una lista de datos o una columna específica de una tabla de datos
    def media(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        suma = 0
        for valor in serie:
            suma += valor
        return suma / self.datos.filas

    # Método que calcula la mediana de una lista de datos o una columna específica de una tabla de datos
    def mediana(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        arr = self._ordenar_serie(serie)

        n = len(serie)
    
        # Caso par: promedio de los dos centrales
        if n % 2 == 0:
            return (arr[n // 2 - 1] + arr[n // 2]) / 2
        # Caso impar: elemento central
        else:
            return arr[n // 2]

    # Método que calcula la moda de una lista de datos o columna específica de una tabla de datos
    # Devuelve un el valor de la moda y su frecuencia
    def moda(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
    
        valores = []
        frecuencias = []
    
        for valor in serie:
            encontrado = False
            for i in range(len(valores)):
                if valores[i] == valor:
                    frecuencias[i] += 1
                    encontrado = True
                    break
            if not encontrado:
                valores.append(valor)
                frecuencias.append(1)
    
        # Encontrar índice del valor con mayor frecuencia
        indice_moda = 0
        for i in range(len(frecuencias)):
            if frecuencias[i] > frecuencias[indice_moda]:
                indice_moda = i
    
        return valores[indice_moda], frecuencias[indice_moda]
    
    # Método que calcula la sumatoria de una lista de datos o una columna específica de una tabla de datos
    def sumatoria(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        suma = 0
        for valor in serie:
            suma += valor
        return suma 
    
    # Método que calcula la desviación estándar de una lista de datos o una columna específica de una tabla de datos, requiere calcular la media previamente
    def desviacion_estandar_con_media(self, media, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        n = len(serie)
    
        suma = 0
        for valor in serie:
            suma += (valor - media) ** 2
    
        return (suma / (n - 1)) ** 0.5
    
    # Método que calcula la varianza de una lista de datos o una columna específica de una tabla de datos
    def varianza(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        serie = self.datos.obtener_serie(columna)
        n = len(serie)
    
        suma_y = 0
        suma_y_cuadrados = 0
        for valor in serie:
            suma_y += valor
            suma_y_cuadrados += valor ** 2
    
        return (suma_y_cuadrados - (suma_y ** 2) / n) / (n - 1)
    
    # Método que calcula la desviación estándar de una lista de datos o una columna específica de una tabla de datos sin necesidad de calcular la media previamente
    # Reutiliza el método de varianza para calcular la desviación estándar sin necesidad de calcular la media previamente
    def desviacion_estandar_sin_media(self, columna=0):
            return self.varianza(columna) ** 0.5

    # Método que calcula el rango de una lista de datos o una columna específica de una tabla de datos
    def rango(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        return self.valor_maximo(columna) - self.valor_minimo(columna)  
    
    # Método que calcula el percentil de una lista de datos o una columna específica de una tabla de datos
    def percentil(self, p, columna=0, metodo = "bubble"):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        if p < 0 or p > 100:
            raise ValueError("El percentil debe estar entre 0 y 100")
    
        serie = self.datos.obtener_serie(columna)
        if(metodo == "bubble"):
            arr = self._ordenar_serie(serie)
        elif(metodo == "num"):
            arr = np.sort(serie)
        n = len(serie)

        # Cálculo del índice de posición
        L = (p * n) / 100

        # Caso entero: promedio entre L y L+1
        if L == int(L):
            i = int(L)
            return (arr[i - 1] + arr[i]) / 2
    
        # Caso no entero: redondear hacia arriba
        else:
            i = int(L) + 1
            return arr[i - 1]

    # Método que genera un histograma de la serie de datos utilizando la biblioteca matplotlib
    def histograma(self, columna=0, bins=20, color="steelblue", alpha=0.7,
               edgecolor="black", linewidth=1.2, rwidth=1.0,
               xlabel="Valores", ylabel="Cantidad",
               title="Distribución de datos",
               x_fontsize=8, density=False,
               grid=True, x_tick_decimals=2):

        # Validación de columna
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")

        # Obtener serie
        serie = self.datos.obtener_serie(columna)

        fig, ax = plt.subplots(figsize=(12,6))

        # Crear histograma
        frecuencias, limites, patches = ax.hist(serie,bins=bins,color=color,alpha=alpha,edgecolor=edgecolor,linewidth=linewidth,rwidth=rwidth,density=density)

        # Etiquetas y título
        ax.set_xlabel(xlabel, fontsize=x_fontsize)
        ax.set_ylabel(ylabel)
        ax.set_title(title)

        # ===== CREAR ETIQUETAS DE CLASES =====
    
        etiquetas = []

        for i in range(len(limites)-1):

            inicio = limites[i]
            fin = limites[i+1]

            etiqueta = f"{inicio:.{x_tick_decimals}f} - {fin:.{x_tick_decimals}f}"

            etiquetas.append(etiqueta)

        # Posiciones centrales de cada bin
        posiciones = (limites[:-1] + limites[1:]) / 2

        # Colocar etiquetas
        ax.set_xticks(posiciones)
        ax.set_xticklabels(etiquetas, rotation=45, ha="right")

        # Grid
        ax.grid(grid)

        plt.tight_layout()
        plt.show()

    # Método que calcula el coeficiente de variación de una lista de datos o una columna específica de una tabla de datos
    def coeficiente_variacion(self, columna=0):
        if columna < 0 or columna >= self.datos.columnas:
            raise ValueError("Índice de columna inválido")
    
        media = self.media(columna)
    
        if abs(media) < 1e-10:
            raise ValueError("La media es cercana a cero, el coeficiente de variación no es significativo")
    
        desviacion = self.desviacion_estandar_sin_media(columna)
    
        return (desviacion / media) * 100
    
    # Método que realiza un ajuste lineal a los pares de datos utilizando el método de mínimos cuadrados
    def regresion_lineal(self):
        if self.datos.columnas != 2:
            raise ValueError("La regresión lineal requiere exactamente dos columnas (X, Y)")
    
        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        sumX = 0
        sumY = 0
        sumX2 = 0
        sumY2 = 0
        sumXY = 0

        for i in range(n):
            sumX  += x[i]
            sumY  += y[i]
            sumX2 += x[i] * x[i]
            sumY2 += y[i] * y[i]
            sumXY += x[i] * y[i]

        b = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX)
        a = (sumY - b * sumX) / n

        print("\n========== REGRESIÓN LINEAL ==========\n")
        print(f"  Función ajustada:")
        print(f"  y = ({a:.4f}) + ({b:.4f})x")
        print("\n======================================\n")

        return a, b
    
    # Método que realiza un ajuste potencial a los pares de datos utilizando el método de mínimos cuadrados 
    # sobre los datos transformados logarítmicamente
    def regresion_potencial(self):
        if self.datos.columnas != 2:
            raise ValueError("La regresión potencial requiere exactamente dos columnas (X, Y)")
    
        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        # Validación de valores positivos
        for i in range(n):
            if x[i] <= 0 or y[i] <= 0:
                raise ValueError("La regresión potencial requiere valores estrictamente positivos en X e Y")

        # Transformación logarítmica
        sumX  = 0
        sumY  = 0
        sumX2 = 0
        sumY2 = 0
        sumXY = 0

        for i in range(n):
            lnx = np.log(x[i])
            lny = np.log(y[i])
            sumX  += lnx
            sumY  += lny
            sumX2 += lnx * lnx
            sumY2 += lny * lny
            sumXY += lnx * lny

        # Coeficientes sobre datos transformados
        b = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX)
        A = (sumY - b * sumX) / n

        # Recuperar a
        a = np.e ** A

        print("\n========== REGRESIÓN POTENCIAL ==========\n")
        print(f"  Función ajustada:")
        print(f"  y = ({a:.4f}) * x^({b:.4f})")
        print("\n=========================================\n")

        return a, b
    
    # Método que realiza un ajuste logaritmico a los pares de datos utilizando el método de mínimos cuadrados
    def regresion_logaritmica(self):
        if self.datos.columnas != 2:
            raise ValueError("La regresión logarítmica requiere exactamente dos columnas (X, Y)")
    
        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        # Validación de valores positivos en X
        for i in range(n):
            if x[i] <= 0:
                raise ValueError("La regresión logarítmica requiere valores estrictamente positivos en X")

        sumX  = 0
        sumY  = 0
        sumX2 = 0
        sumY2 = 0
        sumXY = 0

        for i in range(n):
            lnx = np.log(x[i])
            sumX  += lnx
            sumY  += y[i]
            sumX2 += lnx * lnx
            sumY2 += y[i] * y[i]
            sumXY += lnx * y[i]

        b = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX)
        a = (sumY - b * sumX) / n

        print("\n========== REGRESIÓN LOGARÍTMICA ==========\n")
        print(f"  Función ajustada:")
        print(f"  y = ({a:.4f}) + ({b:.4f}) * ln(x)")
        print("\n===========================================\n")

        return a, b
    
    # Método que realiza un ajuste exponencial a los pares de datos utilizando el método de mínimos cuadrados
    def regresion_exponencial(self):
        if self.datos.columnas != 2:
            raise ValueError("La regresión exponencial requiere exactamente dos columnas (X, Y)")
    
        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        # Validación de valores positivos en Y
        for i in range(n):
            if y[i] <= 0:
                raise ValueError("La regresión exponencial requiere valores estrictamente positivos en Y")

        sumX  = 0
        sumY  = 0
        sumX2 = 0
        sumY2 = 0
        sumXY = 0

        for i in range(n):
            lny = np.log(y[i])
            sumX  += x[i]
            sumY  += lny
            sumX2 += x[i] * x[i]
            sumY2 += lny * lny
            sumXY += x[i] * lny

        b = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX)
        A = (sumY - b * sumX) / n

        a = np.e ** A

        print("\n========== REGRESIÓN EXPONENCIAL ==========\n")
        print(f"  Función ajustada:")
        print(f"  y = ({a:.4f}) * e^(({b:.4f}) * x)")
        print("\n===========================================\n")

        return a, b
    
    # Método de regresión polinomial que realiza un ajuste polinomial a los pares de datos, recibiendo como parámetro el grado del polinomio a ajustar. 
    # Reutiliza métodos de resolución de sistemas de ecuaciones lineales de la clase AlgebraLineal.
    def regresion_polinomica(self, grado=2):
        if self.datos.columnas != 2:
            raise ValueError("La regresión polinómica requiere exactamente dos columnas (X, Y)")
    
        if grado < 1:
            raise ValueError("El grado del polinomio debe ser al menos 1")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)
        m = grado

        if n <= m:
            raise ValueError("Se necesitan más datos que el grado del polinomio")

        # PASO 1: CONSTRUIR MATRIZ A Y VECTOR B
        A = [[0.0] * (m + 1) for _ in range(m + 1)]
        b = [0.0] * (m + 1)

        for i in range(m + 1):
            for j in range(m + 1):
                suma = 0
                for k in range(n):
                    suma += x[k] ** (i + j)
                A[i][j] = suma
        
            suma_b = 0
            for k in range(n):
                suma_b += y[k] * x[k] ** i
            b[i] = suma_b

        # PASO 2: RESOLVER CON TU CLASE AlgebraLineal
        matriz_A = Matriz(A)
        sistema = AlgebraLineal(matriz_A, b)
        coeficientes = sistema.gauss_con_pivote()
        coeficientes = np.array(coeficientes).real  # Descartar parte imaginaria

        # IMPRESIÓN
        print("\n========== REGRESIÓN POLINÓMICA ==========\n")
        print(f"  Grado: {grado}")
        print(f"  Función ajustada:")
        terminos = f"  y = ({coeficientes[0]:.4f})"
        for i in range(1, m + 1):
            terminos += f" + ({coeficientes[i]:.4f})x^{i}"
        print(terminos)
        print("\n==========================================\n")

        return coeficientes
    
    """
    Método que recibe como parámetros los coeficientes del ajuste de curva y calcula estadísticas de sobre el ajuste de curva por mínimos cuadrados:
    1.	St = suma total de cuadrados.
    2.	Sr = suma de residuos al cuadrado.
    3.	Sy = desviación estándar total. 
    4.	Sy/x = error estándar del estimado.
    5.	R^2 = coeficiente de determinación.
    6.	R = coeficiente de correlación.
    Asimismo, devuelve el valor de R^2."""
    def estadisticas_regresion(self, a, b, tipo):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")
        x = self.datos.obtener_serie(0)
        y_real = self.datos.obtener_serie(1)
        n = len(y_real)
        if n <= 2:
            raise ValueError("Se requieren más de 2 puntos para calcular estadísticas de regresión")
        # CÁLCULO DE VALORES PREDICHOS
        if tipo == "lineal":
            y_predicho = []
            for xi in x:
                y_predicho.append(a + b * xi)
        elif tipo == "potencial":
            y_predicho = []
            for xi in x:
                y_predicho.append(a * (xi ** b))
        elif tipo == "logaritmica":
            y_predicho = []
            for xi in x:
                y_predicho.append(a + b * np.log(xi))
        elif tipo == "exponencial":
            y_predicho = []
            for xi in x:
                y_predicho.append(a * np.e ** (b * xi))
        elif tipo == "polinomica":
            y_predicho = []
            for xi in x:
                yi = 0
                for j in range(len(a)):
                    yi += a[j] * (xi ** j)
                y_predicho.append(yi)
        else:
            raise ValueError("Tipo de regresión no reconocido. Use: 'lineal', 'potencial', 'logaritmica', 'exponencial' o 'polinomica'")
        # MEDIA DE Y
        media_y = self.media(1)
        # St SUMA TOTAL DE CUADRADOS
        St = 0
        for valor in y_real:
            St += (valor - media_y) ** 2
        # Sr SUMA DE RESIDUOS
        Sr = 0
        for i in range(n):
            Sr += (y_real[i] - y_predicho[i]) ** 2
        # DESVIACIÓN ESTÁNDAR TOTAL
        Sy = (St / (n - 1)) ** 0.5
        # ERROR ESTÁNDAR DEL ESTIMADO
        Syx = (Sr / (n - 2)) ** 0.5
        # COEFICIENTE DE DETERMINACIÓN
        r2 = (St - Sr) / St
        # COEFICIENTE DE CORRELACIÓN
        if tipo == "polinomica" or b is None:
            r = r2 ** 0.5
        elif b < 0:
            r = -(r2 ** 0.5)
        else:
            r = r2 ** 0.5
        print("\n====== ESTADÍSTICAS DE REGRESIÓN ======\n")
        print(f"  St   = {St:.4f}")
        print(f"  Sr   = {Sr:.4f}")
        print(f"  Sy   = {Sy:.4f}")
        print(f"  Sy/x = {Syx:.4f}")
        print(f"  r²   = {r2:.4f}")
        print(f"  r    = {r:.4f}")
        print("\n=======================================\n")
        return r2  
    
    # Método que plotea la función encontrada por el método regresión por mínimos cuadrados, así como la serie de datos sobre la que se operó.
    def plot_regresion(self, tipo, *coeficientes, titulo="Regresión por mínimos cuadrados", xlabel="X", ylabel="Y", precision=4):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        # ORDENAR DATOS PARA QUE LA CURVA SE DIBUJE CORRECTAMENTE
        pares = self.datos.obtener_pares(0, 1).copy()
        n = len(pares)

        for i in range(n):
            for j in range(0, n - i - 1):
                if pares[j, 0] > pares[j + 1, 0]:
                    temp = pares[j].copy()
                    pares[j] = pares[j + 1]
                    pares[j + 1] = temp

        x_ordenado = pares[:, 0]
        y_ordenado = pares[:, 1]

        # GENERACIÓN DE CURVA
        y_regresion = []

        if tipo == "lineal":
            a, b = coeficientes
            for xi in x_ordenado:
                y_regresion.append(a + b * xi)
            ecuacion = f"y = ({a:.{precision}f}) + ({b:.{precision}f})x"

        elif tipo == "potencial":
            a, b = coeficientes
            for xi in x_ordenado:
                y_regresion.append(a * (xi ** b))
            ecuacion = f"y = ({a:.{precision}f})x^({b:.{precision}f})"

        elif tipo == "exponencial":
            a, b = coeficientes
            for xi in x_ordenado:
                y_regresion.append(a * np.e ** (b * xi))
            ecuacion = f"y = ({a:.{precision}f})e^(({b:.{precision}f})x)"

        elif tipo == "logaritmica":
            a, b = coeficientes
            for xi in x_ordenado:
                y_regresion.append(a + b * np.log(xi))
            ecuacion = f"y = ({a:.{precision}f}) + ({b:.{precision}f})ln(x)"

        elif tipo == "polinomica":
            coef = coeficientes[0]
            for xi in x_ordenado:
                yi = 0
                for j in range(len(coef)):
                    yi += coef[j] * (xi ** j)
                y_regresion.append(yi)
            ecuacion = f"({coef[0]:.{precision}f})"
            for i in range(1, len(coef)):
                ecuacion += f" + ({coef[i]:.{precision}f})x^{i}"
            ecuacion = "y = " + ecuacion

        else:
            raise ValueError("Tipo de regresión inválido. Use: 'lineal', 'potencial', 'exponencial', 'logaritmica' o 'polinomica'")

        # CÁLCULO DE r² — siempre sobre datos originales
        if tipo == "polinomica":
            r2 = self.estadisticas_regresion(coeficientes[0], None, "polinomica")
        else:
            a, b = coeficientes
            r2 = self.estadisticas_regresion(a, b, tipo)

        # GRÁFICA
        plt.figure(figsize=(8, 5))
        plt.scatter(x_ordenado, y_ordenado, s=45, label="Datos experimentales")
        plt.plot(x_ordenado, y_regresion, linewidth=1.5,label=f"{ecuacion}\n$R^2$ = {r2:.{precision}f}")
        plt.title(titulo)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show()

    # Método que realiza una interpolación lineal para un valor objetivo de X, utilizando los dos puntos más cercanos a ese valor objetivo. 
    # Devuelve el valor interpolado de Y correspondiente al valor objetivo de X.
    def interpolacion_lineal(self, x_objetivo, verbose=True):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        if x_objetivo < x[0] or x_objetivo > x[-1]:
            raise ValueError("x_objetivo está fuera del rango de los datos")

        # BÚSQUEDA DE LOS DOS PUNTOS MÁS CERCANOS
        x0, y0, x1, y1 = None, None, None, None
        for i in range(n - 1):
            if x[i] <= x_objetivo <= x[i + 1]:
                x0, y0 = x[i], y[i]
                x1, y1 = x[i + 1], y[i + 1]
                break

        # INTERPOLACIÓN LINEAL
        y_objetivo = y0 + (y1 - y0) * ((x_objetivo - x0) / (x1 - x0))

        if verbose:
            print("\n========== INTERPOLACIÓN LINEAL ==========\n")
            print(f"  Puntos usados: ({x0}, {y0}) y ({x1}, {y1})")
            print(f"  x objetivo   = {x_objetivo}")
            print(f"  y interpolada = {y_objetivo:.4f}")
            print("\n==========================================\n")

        return y_objetivo

    # Método que realiza una interpolación cuadrática para un valor objetivo de X, utilizando los tres puntos más cercanos a ese valor objetivo. 
    # Devuelve el valor interpolado de Y correspondiente al valor objetivo de X.
    def interpolacion_cuadratica(self, x_objetivo, verbose=True):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        if n < 3:
            raise ValueError("Se necesitan al menos 3 puntos para interpolación cuadrática")

        if x_objetivo < x[0] or x_objetivo > x[-1]:
            raise ValueError("x_objetivo está fuera del rango de los datos")

        # BÚSQUEDA DE LOS TRES PUNTOS MÁS CERCANOS
        indice = 1
        for i in range(1, n - 1):
            if x[i] <= x_objetivo:
                indice = i

        # Centrar los tres puntos alrededor de x_objetivo
        if indice == 0:
            indice = 1
        if indice >= n - 1:
            indice = n - 2

        x0, y0 = x[indice - 1], y[indice - 1]
        x1, y1 = x[indice],     y[indice]
        x2, y2 = x[indice + 1], y[indice + 1]

        # INTERPOLACIÓN CUADRÁTICA (forma de Lagrange con 3 puntos)
        t0 = y0 * ((x_objetivo - x1) * (x_objetivo - x2)) / ((x0 - x1) * (x0 - x2))
        t1 = y1 * ((x_objetivo - x0) * (x_objetivo - x2)) / ((x1 - x0) * (x1 - x2))
        t2 = y2 * ((x_objetivo - x0) * (x_objetivo - x1)) / ((x2 - x0) * (x2 - x1))

        y_objetivo = t0 + t1 + t2

        if verbose:
            print("\n========== INTERPOLACIÓN CUADRÁTICA ==========\n")
            print(f"  Puntos usados: ({x0}, {y0}), ({x1}, {y1}), ({x2}, {y2})")
            print(f"  x objetivo    = {x_objetivo}")
            print(f"  y interpolada = {y_objetivo:.4f}")
            print("\n===============================================\n")

        return y_objetivo

    # Método que realiza una interpolación de Lagrange para un valor objetivo de X, utilizando todos los puntos disponibles. 
    # Devuelve el valor interpolado de Y correspondiente al valor objetivo de X.
    def interpolacion_lagrange(self, x_objetivo, verbose=True):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        if x_objetivo < x[0] or x_objetivo > x[-1]:
            raise ValueError("x_objetivo está fuera del rango de los datos")

        # POLINOMIO DE LAGRANGE CON TODOS LOS PUNTOS
        y_objetivo = 0
        for i in range(n):
            L = 1
            for j in range(n):
                if j != i:
                    L *= (x_objetivo - x[j]) / (x[i] - x[j])
            y_objetivo += y[i] * L

        if verbose:
            print("\n========== INTERPOLACIÓN DE LAGRANGE ==========\n")
            print(f"  Puntos usados: {n}")
            print(f"  x objetivo    = {x_objetivo}")
            print(f"  y interpolada = {y_objetivo:.4f}")
            print("\n================================================\n")

        return y_objetivo

    # Método que realiza una interpolación polinomial para un valor objetivo de X, utilizando un polinomio de grado especificado por el usuario. 
    # Reutiliza métodos de resolución de sistemas de ecuaciones lineales de la clase AlgebraLineal para encontrar los coeficientes del polinomio 
    # de interpolación. Devuelve el valor interpolado de Y correspondiente al valor objetivo de X.
    def interpolacion_polinomial(self, x_objetivo, grado, verbose=True):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)
        n = len(x)

        if grado < 1:
            raise ValueError("El grado debe ser al menos 1")

        if n < grado + 1:
            raise ValueError(f"Se necesitan al menos {grado + 1} puntos para un polinomio de grado {grado}")

        if x_objetivo < x[0] or x_objetivo > x[-1]:
            raise ValueError("x_objetivo está fuera del rango de los datos")

        # Cada fila i: [x[i]^0, x[i]^1, ..., x[i]^grado]
        m = grado + 1
        A = [[0.0] * m for _ in range(m)]
        b = [0.0] * m

        for i in range(m):
            for j in range(m):
                A[i][j] = x[i] ** j
            b[i] = y[i]

        # RESOLVER CON AlgebraLineal
        matriz_A = Matriz(A)
        sistema  = AlgebraLineal(matriz_A, b)
        coeficientes = sistema.gauss_con_pivote()
        coeficientes = np.array(coeficientes).real

        # EVALUAR EL POLINOMIO EN x_objetivo
        y_objetivo = 0
        for i in range(m):
            y_objetivo += coeficientes[i] * (x_objetivo ** i)

        if verbose:
            print("\n========== INTERPOLACIÓN POLINOMIAL ==========\n")
            print(f"  Grado         = {grado}")
            print(f"  Puntos usados = {m}")
            print(f"  x objetivo    = {x_objetivo}")
            print(f"  y interpolada = {y_objetivo:.4f}")
            print("\n===============================================\n")

        return y_objetivo
    
    def plot_interpolacion(self, metodo, x_interp, y_interp, xlabel="Eje X", ylabel="Eje Y",
                       title="Interpolación Realizada", color="steelblue", steps=100, **kwargs):
        if self.datos.columnas != 2:
            raise ValueError("Se requieren exactamente dos columnas (X, Y)")

        x = self.datos.obtener_serie(0)
        y = self.datos.obtener_serie(1)

        # RANGO DE LA CURVA
        x_min = x[0]
        x_max = x[-1]

        # GENERACIÓN DE LA CURVA PUNTO A PUNTO
        x_curva = []
        y_curva = []

        paso = (x_max - x_min) / (steps - 1)

        for i in range(steps):
            xi = x_min + i * paso
            try:
                if metodo == "lineal":
                    yi = self.interpolacion_lineal(xi, verbose=False)
                elif metodo == "cuadratica":
                    yi = self.interpolacion_cuadratica(xi, verbose=False)
                elif metodo == "lagrange":
                    yi = self.interpolacion_lagrange(xi, verbose=False)
                elif metodo == "polinomial":
                    grado = kwargs.get("grado", 2)
                    yi = self.interpolacion_polinomial(xi, grado, verbose=False)
                else:
                    raise ValueError("Método no reconocido. Use: 'lineal', 'cuadratica', 'lagrange' o 'polinomial'")
                x_curva.append(xi)
                y_curva.append(yi)
            except:
                # Saltar puntos problemáticos en los extremos
                continue

        # GRÁFICA
        plt.figure(figsize=(8, 5))

        # CURVA INTERPOLADA
        plt.plot(x_curva, y_curva, color=color, linewidth=1.5,label=f"Interpolación {metodo}")

        # PUNTOS ORIGINALES
        plt.scatter(x, y, color="black", zorder=5, s=45,label="Datos originales")

        # PUNTO INTERPOLADO
        plt.scatter(x_interp, y_interp, color="red", zorder=6, s=80,label=f"Punto interpolado")

        # RÓTULO DEL PUNTO INTERPOLADO
        plt.annotate(f"  ({x_interp:.4f}, {y_interp:.4f})",xy=(x_interp, y_interp),fontsize=9,color="red")

        # LÍNEAS GUÍA AL PUNTO INTERPOLADO
        plt.axvline(x=x_interp, color="red", linestyle="--", linewidth=0.8, alpha=0.5)
        plt.axhline(y=y_interp, color="red", linestyle="--", linewidth=0.8, alpha=0.5)

        # CONFIGURACIÓN
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show()