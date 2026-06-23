"""
Universidad de El Salvador
Facultad de Ingeniería y Arquitectura
Escuela de Ingenería Eléctrica
Análisis Númerico | ANN115

Tarea 01: PROYECTO DE PROGRAMACIÓN NUMÉRICA Y ANÁLISIS CLIMÁTICO AVANZADO: REPLICACIÓN DEL ENTORNO WEB WEATHERLINK PRO MEDIANTE ALGORITMOS

Docente: PhD. e Ing. Carlos Osmín Pocasangre Jiménez
Integrantes:
- Orellana García, Sergio Alejandro | OG24004 
- Aquino González, Fausto Isaías | AG24017 
- Rivera Ayala Roberto Alessandro | RA22029
- Barrera Polanco Edgar José | BP23009 
- Rodríguez Sandoval Nelson Eduardo | RS23029 

En este archivo se encuentran todas las funciones necesarias para el archivo "Tarea_ANN115.ipynb" 
Reutiliza librerías previamente desarrolladas para la unidad de Álgebra Lineal y Estadística e incorpora nuevas funciones para el aálisis climático
de la tarea 01

"""
# IMPORTACIÓN DELIBRERÍAS UTILIZADAS
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
sys.setrecursionlimit(10000)


# PARÁMETROS GLOBALES PARA LA CARGA DE ARCHIVOS
SKIP_ROWS = 5
ENCODING = "latin-1"
MARCADOR_FALLO = "--"
FECHA_INICIO = pd.Timestamp("2025-02-01 00:00:00")

COLUMNAS_SIN_SENSOR = ["UV Index", "High UV Index", "UV Dose - MEDs"]
COLUMNAS_INFRECUENTES = ["ET - mm"]
COLUMNAS_TEXTO = ["Prevailing Wind Dir", "High Wind Direction", "Avg Wind Dir"]

# Clases de Unidad de Álgebra Lineal

# Clase Matriz
class Matriz:

    # Constructor para inicializar la matriz de datos a partir de una lista o con ceros
    # Cuenta con los atributos de datos, filas y columnas, donde los datos son de tipo complejo
    def __init__(self, datos = None, filas = 0, columnas = 0):
        if datos is not None:
            self.datos = np.array(datos, dtype = complex)
        else:
            self.datos = np.zeros((filas, columnas), dtype = complex)
        self.actualizar_dimensiones()

    # Método para actualizar las dimensiones de la matriz de datos
    def actualizar_dimensiones(self):

        # Si los datos son un vector 1D,
        # convertir automáticamente a vector columna
        if self.datos.ndim == 1:
            self.datos = self.datos.reshape(-1, 1)

        self.filas = self.datos.shape[0]

        self.columnas = self.datos.shape[1] if self.filas > 0 else 0

    # Método para leer una matriz a partir de un archivo
    @classmethod 
    def leer_matriz_desdearchivo(cls, nombre_archivo, delimiter = ",", skip_header = 0, comments = "#"):
        # Utilizando genfromtxt para leer el archivo, permitiendo delimitadores personalizados, saltar encabezados y comentarios
        datos_raw = np.genfromtxt(nombre_archivo, delimiter = delimiter, skip_header = skip_header, comments = comments, dtype=complex)

        # Validando que el archivo no esté vacío y tenga al menos una fila y una columna
        if datos_raw.ndim == 1:
            raise ValueError("El archivo debe contener al menos una fila y una columna de datos")
        
        # Devolviendo una instancia de la clase con la matriz de datos leída
        return cls(datos = datos_raw)


    # Método para leer un sistema a partir de un archivo
    @classmethod
    def leer_sistema_desdearchivo(cls, nombre_archivo, delimiter = ",", skip_header = 0, comments = "#"):
        # Utilizando genfromtxt para leer el archivo, permitiendo delimitadores personalizados, saltar encabezados y comentarios
        datos_raw = np.genfromtxt(nombre_archivo, delimiter = delimiter, skip_header = skip_header, comments = comments, dtype=complex)

        A = datos_raw[:, :-1]
        B = datos_raw[:, -1].reshape(-1, 1) 

        # Validando que el número de filas en A y B sea el mismo
        if A.shape[0] != B.shape[0]:
            raise ValueError("Dimensiones inconsistentes")

        # Devolviendo una instancia de la clase con la matriz A y el vector B
        return cls(datos = A), B
    
    
    # Método para guardar la matriz de datos y, opcionalmente sus resultados en un archivo csv
    # Si se proporciona un vector B, se guarda junto a la matriz A en el mismo archivo, con B como última columna
    def escribir_csv(self, nombre_archivo, b_vector = None):
        
        # Validando si se proporciona un vector B de resultados
        if b_vector is not None:
            b_vector = np.array(b_vector)

            # Validando que el vector B tenga la misma cantidad de filas que la matriz A
            if b_vector.shape[0] != self.filas:
                raise ValueError("El vector B debe tener la misma cantidad de filas que la matriz")

            # Reshape del vector B para que tenga una dimensión compatible para la concatenación con la matriz A
            b_vector = b_vector.reshape(-1, 1)
            resultado = np.column_stack((self.datos, b_vector))
        else:
            resultado = self.datos

        # Guardando el resultado en un archivo csv utilizando savetxt, con delimitador de coma y formato de string para permitir números complejos
        np.savetxt(nombre_archivo, resultado, delimiter=",", fmt='%s')
    
    @classmethod 
    def leer_sistema_consola(cls):
        # Recibiendo número de ecuaciones del sistema, si no se ingresa un entero, devuelve error
        try:
            n = int(input("Ingrese el número de ecuaciones en el sistema: "))
        except ValueError:
            raise ValueError("Entrada no válida. Ingrese un número entero.")
        
        # Creando matriz de coeficientes A  y vector de términos independientes B
        A = []
        B = []

        print("\nIngrese el sistema de ecuaciones de la forma: a+bj c+dj , utilizando j para complejos y separando por espacios.")
        
        # Recibiendo entradas de usuario
        for i in range(n):
            while True:
                try:
                    # Recibiendo cada ecuación, eliminando espacios adicionales (strip) y creando un vector de strings separadso por espacios (split)
                    entrada = input(f"Ecuación {i+1}: ").strip().split()

                    # Validadndo que se ingresen n coeficientes + 1 término independiente
                    if len(entrada) != n + 1:
                        raise ValueError(f"Entrada no válida. Se esperaban {n} coeficientes y 1 término independiente, separados por espacios.")
                    
                    # Conversión de strings a complejos
                    valores = [complex(x) for x in entrada]

                    # Agregando coeficientes a matriz A y términos independientes a vector B
                    coeficientes = valores[:-1] 
                    b = valores[-1] 
                    A.append(coeficientes)
                    B.append(b)
                    break
            
                except Exception as e:
                    print(f"Error: {e}. Intente nuevamente.")

        # Convirtiendo A y B a numpy arrays de tipo complejo        
        A = np.array(A, dtype=complex)
        B = np.array(B, dtype=complex).reshape(-1, 1)

        # Devolviendo una instancia de la clase con la matriz A y el vector B
        return cls(datos=A), B

    @classmethod
    def leer_matriz_consola(cls):
        try:
            filas = int(input("Ingrese el número de filas: "))
            columnas = int(input("Ingrese el número de columnas: "))
        except ValueError:
            raise ValueError("Debe ingresar números enteros válidos")

        datos = []

        print("\nIngrese la matriz fila por fila (valores separados por espacios):")

        for i in range(filas):
            while True:
                try:
                    entrada = input(f"Fila {i+1}: ").strip().split()

                    if len(entrada) != columnas:
                        raise ValueError(f"Debe ingresar exactamente {columnas} valores")

                    fila = [complex(x) for x in entrada]
                    datos.append(fila)
                    break

                except Exception as e:
                    print(f"Error: {e}. Intente nuevamente.")

        return cls(datos=datos)

    def imprimir(self, B=None, precision=2):

        A = self.datos

        # Convertir a string con formato
        def formatear(valor):
            if isinstance(valor, complex):
                return f"{valor.real:.{precision}f}{valor.imag:+.{precision}f}j"
            else:
                return f"{valor:.{precision}f}"

        A_str = [[formatear(x) for x in fila] for fila in A]

        # Si hay vector B (sistema)
        if B is not None:
            B = np.array(B).reshape(-1, 1)
            B_str = [[formatear(x[0])] for x in B]

            # Combinar A y B con separador visual
            resultado = [
                A_str[i] + ["|"] + B_str[i]
                for i in range(len(A_str))]
            
        else:
            resultado = A_str

        # Calcular ancho máximo por columna
        col_widths = [max(len(str(fila[i])) for fila in resultado) for i in range(len(resultado[0]))]

        # Imprimir alineado
        for fila in resultado:
            fila_formateada = "  ".join(
                str(valor).rjust(col_widths[i])
                for i, valor in enumerate(fila))
            print(fila_formateada)
# Clase Algebra Lineal
class AlgebraLineal:
    # Constructor para inicializar la clase con una matriz de datos y un vector de términos independientes (opcional)
    def __init__(self, A, B=None):
        # Validar que matriz sea objeto de la clase Matriz
        if not isinstance(A, Matriz):
            raise TypeError("A debe ser un objeto de la clase Matriz")

        self.A = A

        # Manejo opcional de B (para sistemas)
        if B is not None:
            # Si B es objeto Matriz
            if isinstance(B, Matriz):
                self.B = B

            # Si B es vector/lista/array
            else:
                self.B = np.array(B,dtype=complex)

        else:
            self.B = None
    
    def imprimir_resultado(self,objeto_resultado,titulo="Resultado",precision=4):

        print(f"\n------- {titulo} -------\n")

        # ===== CASO 1: SOLUCIÓN DE SISTEMA =====
        if (isinstance(objeto_resultado, (np.ndarray, list))
            and np.ndim(objeto_resultado) == 1):

            print("\n ---- Matriz A ----\n")
            self.A.imprimir(precision=precision)

            # Imprimir B SOLO si existe
            if self.B is not None:

                print("\n ---- Vector B ----\n")

                if isinstance(self.B, Matriz):

                    self.B.imprimir(precision=precision)

                else:

                    # Convertir automáticamente a vector columna
                    B_matriz = Matriz(
                        np.array(self.B, dtype=complex).reshape(-1,1)
                    )

                    B_matriz.imprimir(precision=precision)

            print("\n ---- Solución ----\n")

            solucion = np.array(objeto_resultado).flatten()

            for i, valor in enumerate(solucion):

                if np.iscomplexobj(valor):

                    valor_str = (
                        f"{valor.real:.{precision}f}"
                        f"{valor.imag:+.{precision}f}j"
                    )

                else:

                    valor_str = f"{valor:.{precision}f}"

                print(f"x{i+1} = [ {valor_str} ]")

        # ===== CASO 2: RESULTADO ES MATRIZ =====
        elif isinstance(objeto_resultado, Matriz):

            print("\n ---- Matriz A ----\n")
            self.A.imprimir(precision=precision)

            # Imprimir B SOLO si es matriz
            if isinstance(self.B, Matriz):

                print("\n ---- Matriz B ----\n")
                self.B.imprimir(precision=precision)

            print("\n ---- Resultado ----\n")
            objeto_resultado.imprimir(precision=precision)

        #    ===== CASO 3: DESCOMPOSICIÓN LU =====
        elif (isinstance(objeto_resultado, tuple)
            and len(objeto_resultado) == 2):

            L, U = objeto_resultado

            print("\n ---- Matriz A ----\n")
            self.A.imprimir(precision=precision)

            print("\n ---- Matriz L ----\n")
            L.imprimir(precision=precision)

            print("\n ---- Matriz U ----\n")
            U.imprimir(precision=precision)

        # ===== CASO 4: ESCALAR =====
        else:

            print("\n ---- Matriz A ----\n")
            self.A.imprimir(precision=precision)

            print("\n ---- Resultado ----\n")

            if np.iscomplexobj(objeto_resultado):

                print(
                    f"{objeto_resultado.real:.{precision}f}"
                    f"{objeto_resultado.imag:+.{precision}f}j"
                )

            else:

                print(f"{objeto_resultado:.{precision}f}")

    def pivoteo_parcial(self, A, B):

        n = A.shape[0]

        for i in range(n):
            max_fila = i
            max_val = abs(A[i, i])

            for j in range(i + 1, n):

                if abs(A[j, i]) > max_val:
                    max_val = abs(A[j, i])
                    max_fila = j

            # Verificar pivote
            if max_val < 1e-12:
                raise ValueError("La matriz es singular")

            # Intercambiar filas
            if max_fila != i:

                A[[i, max_fila]] = A[[max_fila, i]]

                B[[i, max_fila]] = B[[max_fila, i]]

        return A, B

    def pivoteo_completo(self, AB, i, marcas):
        n = AB.shape[0]

        # Buscar máximo en la submatriz restante
        max_fila = i
        max_col = i
        max_val = abs(AB[i, i])

        for fila in range(i, n):
            for col in range(i, n):
                if abs(AB[fila, col]) > max_val:
                    max_val = abs(AB[fila, col])
                    max_fila = fila
                    max_col = col

        # Verificar si el pivote es cero
        if max_val == 0:
            raise ValueError("La matriz es singular")

        # ===== Intercambio de filas =====
        if max_fila != i:
            AB[[i, max_fila]] = AB[[max_fila, i]]

        # ===== Intercambio de columnas =====
        if max_col != i:
            AB[:, [i, max_col]] = AB[:, [max_col, i]]

            # Registrar cambio de variables
            marcas[i], marcas[max_col] = marcas[max_col], marcas[i]

        return AB, marcas

    def gauss_sin_pivote(self):
        # Validar que exista vector B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")
        
        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        # Copias para no modificar originales
        A = self.A.datos.astype(complex).copy()

        n = self.A.filas

        # Crear matriz aumentada [A | B]
        AB = np.hstack((A, B))

        # Eliminación hacia adelante
        for i in range(n):
            # Verificar pivote distinto de cero
            if AB[i, i] == 0:
                raise ValueError("Pivote cero detectado")
            # Eliminación
            for j in range(i + 1, n):
                factor = AB[j, i] / AB[i, i]
                AB[j] = AB[j] - factor * AB[i]
        
        # ===== Sustitución regresiva =====
        x = np.zeros(n, dtype=complex)

        for i in range(n - 1, -1, -1):

            suma = 0

            for j in range(i + 1, n):
                suma += AB[i, j] * x[j]

            x[i] = (AB[i, -1] - suma) / AB[i, i]

        return x

    def gauss_con_pivote(self):
        # Validar que exista vector B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")
        
        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        # Copias para no modificar originales
        A = self.A.datos.astype(complex).copy()

        n = self.A.filas

        # Crear matriz aumentada [A | B]
        AB = np.hstack((A, B))

        marcas = list(range(n))

        # Eliminación hacia adelante
        for i in range(n):
            # Pivoteo completo
            AB, marcas = self.pivoteo_completo(AB, i, marcas)

            # Eliminación
            for j in range(i + 1, n):
                factor = AB[j, i] / AB[i, i]
                AB[j] = AB[j] - factor * AB[i]
        
        # ===== Sustitución regresiva =====
        x = np.zeros(n, dtype=complex)

        for i in range(n - 1, -1, -1):

            suma = 0

            for j in range(i + 1, n):
                suma += AB[i, j] * x[j]

            x[i] = (AB[i, -1] - suma) / AB[i, i]

        return x

    def gauss_jordan_sin_pivote(self):
        # Validar que exista vector B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")

        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        # Copias para no modificar originales
        A = self.A.datos.astype(complex).copy()

        n = self.A.filas

        # Crear matriz aumentada [A | B]
        AB = np.hstack((A, B))

        # Eliminación Gauss Jordan
        for i in range(n):

            # Validar pivote
            if AB[i, i] == 0:
                raise ValueError("Pivote cero detectado")

            # Normalizar fila pivote
            pivote = AB[i, i]
            AB[i] = AB[i] / pivote

            # Hacer ceros arriba y abajo
            for j in range(n):
                if j != i:
                    factor = AB[j, i]
                    AB[j] = AB[j] - factor * AB[i]
        # Extraer solución
        x = AB[:, -1]

        return x
    
    def gauss_jordan_con_pivote(self):
        # Validar que exista vector B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")

        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        # Copias para no modificar originales
        A = self.A.datos.astype(complex).copy()

        n = self.A.filas

        # Crear matriz aumentada [A | B]
        AB = np.hstack((A, B))

        marcas = list(range(n))

        # Eliminación Gauss Jordan con pivoteo completo
        for i in range(n):

            # Pivoteo completo
            AB, marcas = self.pivoteo_completo(AB, i, marcas)

            # Normalizar fila pivote
            pivote = AB[i, i]
            AB[i] = AB[i] / pivote

            # Hacer ceros arriba y abajo
            for j in range(n):
                if j != i:
                    factor = AB[j, i]
                    AB[j] = AB[j] - factor * AB[i]

        # Extraer solución considerando cambios de variables por pivoteo de columnas
        x = np.zeros(n, dtype=complex)
        for i in range(n):
            x[marcas[i]] = AB[i, -1]

        return x
    
    def gauss_seidel_sin_pivote(self, tol=1e-10, max_iter=1000):
        # Validar existencia de B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")

        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        A = self.A.datos.astype(complex)

        n = self.A.filas

        # Vector inicial
        x = np.zeros(n, dtype=complex)

        # Error anterior
        error_anterior = np.inf

        for k in range(max_iter):

            x_anterior = x.copy()

            # Iteración Gauss-Seidel
            for i in range(n):

                suma1 = 0
                suma2 = 0

                for j in range(i):
                    suma1 += A[i, j] * x[j]

                for j in range(i + 1, n):
                    suma2 += A[i, j] * x_anterior[j]

                x[i] = (B[i] - suma1 - suma2) / A[i, i]

            # Calcular error actual
            error_actual = np.linalg.norm(x - x_anterior, ord=np.inf)

            # VERIFICAR CONVERGENCIA
            if error_actual < tol:

                print(f"Convergió en {k+1} iteraciones")
                return x

            # VERIFICAR DIVERGENCIA 

            # Si error crece demasiado
            if error_actual > error_anterior * 10:

                raise ValueError("El método diverge: el error está creciendo")

            # Si aparecen NaN o infinitos
            if np.isnan(error_actual) or np.isinf(error_actual):

                raise ValueError("El método diverge: aparecieron valores inválidos")

            # Actualizar error anterior
            error_anterior = error_actual

        # Si no converge en máximo de iteraciones
        raise ValueError("El método no convergió en el número máximo de iteraciones")
    
    def gauss_seidel_con_pivote(self, tol=1e-10, max_iter=1000):
        # Validar existencia de B
        if self.B is None:
            raise ValueError("No existe vector B para resolver el sistema")

        # Validar que B tenga la misma cantidad de filas que la matriz A
        if self.B.shape[0] != self.A.filas:
            raise ValueError("B debe tener la misma cantidad de filas que la matriz A")

        # Reshape del vector B para que tenga una dimensión compatible para operaciones posteriores
        B = np.array(self.B, dtype=complex).reshape(-1,1)

        A = self.A.datos.astype(complex)

        n = self.A.filas

        A, B = self.pivoteo_parcial(A, B)

        # Vector inicial
        x = np.zeros(n, dtype=complex)

        # Error anterior
        error_anterior = np.inf

        for k in range(max_iter):

            x_anterior = x.copy()

            # Iteración Gauss-Seidel
            for i in range(n):

                suma1 = 0
                suma2 = 0

                for j in range(i):
                    suma1 += A[i, j] * x[j]

                for j in range(i + 1, n):
                    suma2 += A[i, j] * x_anterior[j]

                x[i] = (B[i] - suma1 - suma2) / A[i, i]

            # Calcular error actual
            error_actual = np.linalg.norm(x - x_anterior, ord=np.inf)

            # VERIFICAR CONVERGENCIA
            if error_actual < tol:

                print(f"Convergió en {k+1} iteraciones")
                return x

            # VERIFICAR DIVERGENCIA 

            # Si error crece demasiado
            if error_actual > error_anterior * 10:

                raise ValueError("El método diverge: el error está creciendo")

            # Si aparecen NaN o infinitos
            if np.isnan(error_actual) or np.isinf(error_actual):

                raise ValueError("El método diverge: aparecieron valores inválidos")

            # Actualizar error anterior
            error_anterior = error_actual

        # Si no converge en máximo de iteraciones
        raise ValueError("El método no convergió en el número máximo de iteraciones")

    def descomposicion_LU(self):
        A = self.A.datos.astype(complex)

        # Validar matriz cuadrada
        if self.A.filas != self.A.columnas:
            raise ValueError("La matriz debe ser cuadrada")

        n = self.A.filas

        # Inicializar L y U
        L = np.eye(n, dtype=complex)
        U = np.zeros((n, n), dtype=complex)

        # Método de Doolittle
        for i in range(n):
            # Calcular fila de U
            for j in range(i, n):
                suma = 0
                for k in range(i):
                    suma += L[i, k] * U[k, j]
                U[i, j] = A[i, j] - suma
            # Calcular columna de L 
            for j in range(i + 1, n):
                suma = 0
                for k in range(i):
                    suma += L[j, k] * U[k, i]
                # Validar pivote
                if U[i, i] == 0:
                    raise ValueError("Pivote cero detectado")
                L[j, i] = (A[j, i] - suma) / U[i, i]

        return Matriz(L), Matriz(U)
    
    def validacion_solucion(self, objeto_resultado, precision=6):

        # Validar existencia de B
        if self.B is None:
            raise ValueError("No existe vector B para validar")

        # Convertir solución a vector columna
        x = np.array(objeto_resultado, dtype=complex).reshape(-1, 1)

        # Convertir B a vector columna SIEMPRE
        B = np.array(self.B, dtype=complex).reshape(-1, 1)

        # Calcular Ax
        Ax = np.dot(self.A.datos, x)

        print("\n------- VALIDACIÓN DE SOLUCIÓN -------\n")

        encabezado = (
            f"{'Ecuación':<12}"
            f"{'B esperado':<25}"
            f"{'Ax calculado':<25}"
            f"{'Error abs':<20}"
            f"{'Error rel':<20}"
        )

        print(encabezado)
        print("-" * len(encabezado))

        # ===== VALIDACIÓN FILA POR FILA =====
        for i in range(len(B)):

            esperado = B[i][0]
            calculado = Ax[i][0]

            error_abs = abs(esperado - calculado)

            # Evitar división por cero
            if abs(esperado) > 1e-12:
                error_rel = error_abs / abs(esperado)
            else:
                error_rel = 0

            # ===== FORMATEADOR =====
            def formatear(valor):

                if np.iscomplexobj(valor):

                    if np.isclose(valor.imag, 0):

                        return f"{valor.real:.{precision}f}"

                    return (
                        f"{valor.real:.{precision}f}"
                        f"{valor.imag:+.{precision}f}j"
                    )

                return f"{valor:.{precision}f}"

            print(
                f"{'Eq'+str(i+1):<12}"
                f"{formatear(esperado):<25}"
                f"{formatear(calculado):<25}"
                f"{error_abs:<20.{precision}e}"
                f"{error_rel:<20.{precision}e}"
            )

        # ===== ERROR GLOBAL =====
        error_global = (
            np.linalg.norm(B - Ax)
            / np.linalg.norm(B)
        )

        print(
            "\nError relativo global:"
            f" {error_global:.{precision}e}"
        )

    def suma(self, A, B):

        # Validar tipos
        if not isinstance(A, Matriz) or not isinstance(B, Matriz):
            raise TypeError("Ambos argumentos deben ser objetos Matriz")

        # Validar dimensiones
        if (A.filas != B.filas or A.columnas != B.columnas):
            raise ValueError("Las matrices deben tener las mismas dimensiones")

        # Crear matriz resultado vacía
        resultado = []

        # Recorrer filas
        for i in range(A.filas):

            fila = []

            # Recorrer columnas
            for j in range(A.columnas):

                suma = (A.datos[i][j] + B.datos[i][j])

                fila.append(suma)

            resultado.append(fila)

        # Retornar objeto Matriz
        return Matriz(resultado)
    
    def resta(self, A, B):
        # Validar tipos
        if not isinstance(A, Matriz) or not isinstance(B, Matriz):
            raise TypeError("Ambos argumentos deben ser objetos Matriz")

        # Validar dimensiones
        if (A.filas != B.filas or A.columnas != B.columnas):
            raise ValueError("Las matrices deben tener las mismas dimensiones")

        resultado = []

        # Recorrer filas
        for i in range(A.filas):

            fila = []

            # Recorrer columnas
            for j in range(A.columnas):

                resta = (A.datos[i][j]-B.datos[i][j])

                fila.append(resta)

            resultado.append(fila)

        return Matriz(resultado)
    
    def multiplicacion(self, A, B):
        # Validar tipos
        if not isinstance(A, Matriz) or not isinstance(B, Matriz):
            raise TypeError("Ambos argumentos deben ser objetos Matriz")

        # Validar compatibilidad
        if A.columnas != B.filas:
            raise ValueError("Número de columnas de A debe ser igual al número de filas de B")

        resultado = []

        # Recorrer filas de A
        for i in range(A.filas):

            fila = []

            # Recorrer columnas de B
            for j in range(B.columnas):

                suma = 0 + 0j

                # Producto punto
                for k in range(A.columnas):

                    suma += (A.datos[i][k]*B.datos[k][j])

                fila.append(suma)

            resultado.append(fila)

        return Matriz(resultado)
    
    def multiplicacion_hadamard(self, A, B):                                    
        # Validar tipos
        if not isinstance(A, Matriz) or not isinstance(B, Matriz):
            raise TypeError("Ambos argumentos deben ser objetos Matriz")

        # Validar dimensiones
        if (A.filas != B.filas or A.columnas != B.columnas):
            raise ValueError("Las matrices deben tener las mismas dimensiones")

        resultado = []

        # Recorrer filas
        for i in range(A.filas):

            fila = []

            # Recorrer columnas
            for j in range(A.columnas):

                producto = (A.datos[i][j]*B.datos[i][j])

                fila.append(producto)

            resultado.append(fila)

        return Matriz(resultado)
    
    @staticmethod 
    def formatear_polinomio(coeficientes, precision=2):

        coeficientes = np.array(coeficientes)

        grado = len(coeficientes) - 1

        terminos = []

        for i, coef in enumerate(coeficientes):

            potencia = grado - i

            # Ignorar coeficientes cero
            if np.isclose(coef, 0):
                continue

            # Formatear coeficiente
            if np.iscomplexobj(coef):

                if np.isclose(coef.imag, 0):
                    coef_str = f"{coef.real:.{precision}f}"
                else:
                    coef_str = (f"({coef.real:.{precision}f}"f"{coef.imag:+.{precision}f}j)")

            else:
                coef_str = f"{coef:.{precision}f}"

            # Construcción de término
            if potencia > 1:
                termino = f"{coef_str}x^{potencia}"

            elif potencia == 1:
                termino = f"{coef_str}x"

            else:
                termino = f"{coef_str}"

            terminos.append(termino)

        # Unir términos
        polinomio = " + ".join(terminos)

        # Mejorar signos
        polinomio = polinomio.replace("+ -", "- ")

        return polinomio
    
    @staticmethod 
    def multiplicacion_polinomios(p1, p2, precision=2):

        P = np.array(p1, dtype=complex)
        Q = np.array(p2, dtype=complex)

        resultado = np.convolve(P, Q)

        print("\n===== MULTIPLICACIÓN DE POLINOMIOS =====\n")

        print("Polinomios a operar:\n")

        print("P(x) =",AlgebraLineal.formatear_polinomio(P, precision))

        print("Q(x) =",AlgebraLineal.formatear_polinomio(Q, precision))

        print("\nResultado:\n")

        print("R(x) =",AlgebraLineal.formatear_polinomio(resultado, precision))

    @staticmethod 
    def division_polinomios(p1, p2, precision=2):

        P = np.array(p1, dtype=complex)
        Q = np.array(p2, dtype=complex)

        cociente, residuo = np.polydiv(P, Q)

        print("\n===== DIVISIÓN DE POLINOMIOS =====\n")

        print("Polinomios a operar:\n")

        print("P(x) =",AlgebraLineal.formatear_polinomio(P, precision))

        print("Q(x) =",AlgebraLineal.formatear_polinomio(Q, precision))

        print("\nResultado:\n")

        print("C(x) =",AlgebraLineal.formatear_polinomio(cociente, precision))

        print("R(x) =",AlgebraLineal.formatear_polinomio(residuo, precision))

    def transpuesta(self,A):
        # Validar tipo
        if not isinstance(A, Matriz):
            raise TypeError("A debe ser objeto Matriz")

        resultado = []

    # Recorrer columnas de A
        for j in range(A.columnas):

            fila = []

            # Recorrer filas de A
            for i in range(A.filas):

                fila.append(A.datos[i][j])

            resultado.append(fila)

        return Matriz(resultado)
    
    def determinante(self,A):
        # Validar tipo
        if not isinstance(A, Matriz):
            raise TypeError("A debe ser objeto Matriz")

        # Validar cuadrada
        if A.filas != A.columnas:
            raise ValueError("La matriz debe ser cuadrada")

        n = A.filas

        # Copia manual
        M = A.datos.astype(complex).copy()

        determinante = 1 + 0j

        intercambios = 0

        # Eliminación Gaussiana
        for i in range(n):

            # Pivoteo parcial
            pivote = i

            for j in range(i + 1, n):

                if abs(M[j][i]) > abs(M[pivote][i]):
                    pivote = j

            # Intercambio
            if pivote != i:

                M[[i, pivote]] = M[[pivote, i]]

                intercambios += 1

            # Verificar pivote
            if abs(M[i][i]) < 1e-12:
                return 0

            # Eliminación
            for j in range(i + 1, n):

                factor = M[j][i] / M[i][i]

                for k in range(i, n):

                    M[j][k] -= factor * M[i][k]

        # Producto diagonal
        for i in range(n):

            determinante *= M[i][i]

        # Ajustar signo
        if intercambios % 2 != 0:
            determinante *= -1

        return determinante
    
    def inversa(self, A):
        # Validar tipo
        if not isinstance(A, Matriz):
            raise TypeError("A debe ser objeto Matriz")

        # Validar cuadrada
        if A.filas != A.columnas:
            raise ValueError("La matriz debe ser cuadrada")

        n = A.filas

        # Copia de matriz
        M = A.datos.astype(complex).copy()

        # Crear identidad manualmente
        I = []

        for i in range(n):

            fila = []

            for j in range(n):

                if i == j:
                    fila.append(1 + 0j)
                else:
                    fila.append(0 + 0j)

            I.append(fila)

        I = np.array(I, dtype=complex)

        # Crear matriz aumentada
        AI = np.hstack((M, I))

        # ===== Gauss-Jordan =====
        for i in range(n):

            # Pivoteo parcial
            pivote = i

            for j in range(i + 1, n):

                if abs(AI[j][i]) > abs(AI[pivote][i]):
                    pivote = j

            # Intercambiar filas
            if pivote != i:

                AI[[i, pivote]] = AI[[pivote, i]]

            # Validar pivote
            if abs(AI[i][i]) < 1e-12:
                raise ValueError("La matriz no es invertible")

            # Normalizar fila pivote
            pivote_valor = AI[i][i]

            for j in range(2 * n):

                AI[i][j] /= pivote_valor

            # Eliminar demás filas
            for k in range(n):

                if k != i:

                    factor = AI[k][i]

                    for j in range(2 * n):

                        AI[k][j] -= (factor * AI[i][j])

        # Extraer inversa
        inversa = []

        for i in range(n):

            fila = []

            for j in range(n, 2 * n):

                fila.append(AI[i][j])

            inversa.append(fila)

        return Matriz(inversa)

# Clases de Unidad de Estadística

#Clase Datos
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
#Clase Estadística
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

    def _quicksort(self, lista):
        """
        Implementación recursiva de QuickSort.
        Complejidad promedio O(n log n), frente a O(n²) del bubble sort.
        Pivote: elemento central de cada sublista.
        """
        if len(lista) <= 1:
            return lista

        indice_pivote = len(lista) // 2
        pivote = lista[indice_pivote]

        menores = []
        iguales = []
        mayores = []

        for v in lista:
            if v < pivote:
                menores.append(v)
            elif v == pivote:
                iguales.append(v)
            else:
                mayores.append(v)

        return self._quicksort(menores) + iguales + self._quicksort(mayores)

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
        n = len(serie)
        if metodo == "quick":
            arr = self._quicksort(list(serie))
        elif metodo == "bubble":
                arr = self._ordenar_serie(serie)
        elif metodo == "num":
                arr = np.sort(serie)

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

# Funciones para Fase 1

# FUNCIÓN: raíz cuadrada por método babilónico (Newton-Raphson)
def raiz_cuadrada(numero, tolerancia=1e-10, max_iter=100):
    """
    Calcula la raíz cuadrada de 'numero' usando el método babilónico
    (caso especial de Newton-Raphson para f(x) = x² - numero).
    
    Fórmula de iteración:  x_{n+1} = (x_n + numero / x_n) / 2
    
    Converge cuando |x_{n+1} - x_n| < tolerancia.
    """
    if numero < 0:
        return float('nan')
    if numero == 0:
        return 0.0
    
    # Estimación inicial: el propio número como punto de partida
    x = numero
    
    for _ in range(max_iter):
        x_nuevo = (x + numero / x) / 2.0
        
        # Criterio de convergencia
        diferencia = x_nuevo - x
        if diferencia < 0:
            diferencia = -diferencia   # valor absoluto manual
        
        if diferencia < tolerancia:
            return x_nuevo
        
        x = x_nuevo
    
    return x  # devolver la mejor aproximación si no convergió}

# FUNCIÓN: interpolación lineal manual para una serie de NaN
def interpolar_serie_lineal(serie_numpy):
    """
    Recorre un arreglo numpy con valores NaN y rellena cada hueco
    mediante interpolación lineal entre el vecino anterior y posterior
    con valor válido. Esta función implementa el algoritmo desde cero 
    usando solo estructuras de control iterativas (for, if, while)
    Parámetros:
        serie_numpy (np.array): arreglo 1D con posibles np.nan
    Retorna:
        resultado (np.array): arreglo con NaN reemplazados
    Casos manejados:
        - NaN al inicio (sin vecino izquierdo): se rellena con el
          primer valor válido encontrado hacia la derecha.
        - NaN al final (sin vecino derecho): se rellena con el
          último valor válido encontrado hacia la izquierda.
        - NaN en medio: interpolación lineal estándar.
    """
    
    n = len(serie_numpy)
    resultado = serie_numpy.copy()
    
    i = 0
    while i < n:
        
        # ---- detectar inicio de un hueco ----
        if resultado[i] != resultado[i]:   # NaN != NaN es True en IEEE 754
            
            inicio_hueco = i
            
            # Buscar el extremo derecho del hueco
            j = i + 1
            while j < n and resultado[j] != resultado[j]:
                j += 1
            fin_hueco = j  # primer índice válido después del hueco
            
            # ---- Caso 1: NaN al inicio del arreglo (sin vecino izquierdo) ----
            if inicio_hueco == 0:
                if fin_hueco < n:
                    # Rellenar con el primer valor válido (extrapolación plana)
                    valor_derecho = resultado[fin_hueco]
                    for k in range(inicio_hueco, fin_hueco):
                        resultado[k] = valor_derecho
                # Si todo es NaN no hay nada que hacer
            
            # ---- Caso 2: NaN al final del arreglo (sin vecino derecho) ----
            elif fin_hueco == n:
                # Rellenar con el último valor válido (extrapolación plana)
                valor_izquierdo = resultado[inicio_hueco - 1]
                for k in range(inicio_hueco, fin_hueco):
                    resultado[k] = valor_izquierdo
            
            # ---- Caso 3: hueco interior — interpolación lineal ----
            else:
                y0 = resultado[inicio_hueco - 1]   # valor válido izquierdo
                y1 = resultado[fin_hueco]           # valor válido derecho
                x0 = inicio_hueco - 1              # índice izquierdo
                x1 = fin_hueco                     # índice derecho
                longitud = x1 - x0                 # distancia total
                
                # Aplicar fórmula: y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                for k in range(inicio_hueco, fin_hueco):
                    fraccion = (k - x0) / longitud
                    resultado[k] = y0 + (y1 - y0) * fraccion
            
            # Avanzar el cursor al final del hueco procesado
            i = fin_hueco
        
        else:
            i += 1
    
    return resultado

# FUNCIÓN DE CARGA DE UN ARCHIVO CSV DE WEATHERLINK
def cargar_csv_weatherlink(ruta_archivo):
    """
    Carga un archivo CSV de WeatherLink y devuelve un DataFrame limpio.
    Pasos:
      a) Salta las 5 filas de metadatos superiores
      b) Interpreta '--' como NaN
      c) Convierte la columna de fecha al tipo datetime de pandas
      d) Establece la fecha como índice del DataFrame
    Parámetros:
        ruta_archivo (str): ruta al archivo .csv de WeatherLink
    Retorna:
        df (DataFrame): datos con índice de tipo DatetimeIndex
    """
    df = pd.read_csv(ruta_archivo,skiprows=SKIP_ROWS,encoding=ENCODING,na_values=[MARCADOR_FALLO, ""])
    
    # Renombrar la primera columna a 'Fecha' (viene como 'Date & Time')
    df.rename(columns={df.columns[0]: "Fecha"}, inplace=True)
    
    # Formato: M/D/YY H:MM AM/PM 
    df["Fecha"] = pd.to_datetime(df["Fecha"], format="%m/%d/%y %I:%M %p")
    
    # Establecer la fecha como índice para facilitar el filtrado temporal
    df.set_index("Fecha", inplace=True)
    
    return df

# FUNCIÓN DE CONCATENACIÓN Y FILTRO TEMPORAL
def cargar_estacion(lista_archivos):
    """
    Carga y concatena todos los archivos de una estación,
    luego filtra para quedarse solo con registros desde FECHA_INICIO.
    Parámetros:
        lista_archivos (list): lista de rutas a los CSV de la estación
    Retorna:
        df_total (DataFrame): serie temporal continua desde FECHA_INICIO
    """
    fragmentos = []
    
    for ruta in lista_archivos:
        df_fragmento = cargar_csv_weatherlink(ruta)
        fragmentos.append(df_fragmento)
        print(f"  Cargado: {ruta}  -  {len(df_fragmento)} registros")
    
    # Concatenar los años verticalmente (axis=0)
    df_total = pd.concat(fragmentos, axis=0)
    
    # Ordenar cronológicamente (por si hubiera solapamiento)
    df_total.sort_index(inplace=True)
    
    # ---- VENTANA TEMPORAL ESTRICTA ----
    # Descartar todo lo anterior al 01/02/2025 00:00
    df_total = df_total[df_total.index >= FECHA_INICIO]
    
    # Eliminar filas completamente duplicadas (si hay solapamiento entre archivos)
    df_total = df_total[~df_total.index.duplicated(keep='first')]
    
    print(f"Total tras filtro temporal: {len(df_total)} registros")
    print(f"Desde: {df_total.index.min()}  |  Hasta: {df_total.index.max()}")
    
    return df_total

# FUNCIÓN PARA APLICAR CURACIÓN AL DATAFRAME USANDO INTERPOLACIONES
def curar_dataframe(df, nombre_estacion="Estación"):
    """
    Aplica la curación numérica completa a un DataFrame de WeatherLink:
    1. Convierte todas las columnas numéricas a float (por si quedaron como object tras la carga).
    2. Identifica y omite columnas sin sensor y columnas de texto.
    3. Aplica interpolar_serie_lineal() a cada columna numérica elegible.
    4. Imprime un resumen de cuántos NaN fueron reparados por columna.
    Parámetros:
        df (DataFrame): DataFrame cargado con cargar_estacion()
        nombre_estacion (str): nombre para el reporte en consola
    Retorna:
        df_curado (DataFrame): copia del DataFrame con NaN interpolados
    """
    # COLUMNAS A EXCLUIR DE LA INTERPOLACIÓN
    # (sensores no instalados o variables de registro infrecuente)
    COLUMNAS_SIN_SENSOR = ["UV Index","High UV Index", "UV Dose - MEDs",]

    COLUMNAS_INFRECUENTES = ["ET - mm"]

    # Columnas de texto (viento cardinal) — nunca se interpolan numéricamente
    COLUMNAS_TEXTO = ["Prevailing Wind Dir","High Wind Direction","Avg Wind Dir",]

    df_curado = df.copy()
    
    print(f"\n{'='*55}")
    print(f"  CURACIÓN NUMÉRICA — {nombre_estacion}")
    print(f"{'='*55}")
    
    columnas_omitidas     = COLUMNAS_SIN_SENSOR + COLUMNAS_INFRECUENTES
    nan_total_antes       = 0
    nan_total_despues     = 0
    
    for columna in df_curado.columns:
        
        # --- omitir columnas de texto ---
        if columna in COLUMNAS_TEXTO:
            continue
        
        # --- omitir columnas sin sensor o infrecuentes ---
        if columna in columnas_omitidas:
            nan_col = df_curado[columna].isna().sum()
            if nan_col > 0:
                print(f"  [OMITIDA]  {columna[:45]:<45}  NaN={nan_col}")
            continue
        
        # --- intentar convertir a numérico ---
        try:
            df_curado[columna] = df_curado[columna].astype(float)
        except (ValueError, TypeError):
            # Si no es convertible a float, es texto — omitir
            continue
        
        nan_antes = int(df_curado[columna].isna().sum())
        
        if nan_antes == 0:
            continue  # columna limpia, nada que hacer
        
        # --- aplicar interpolación lineal manual ---
        arreglo = np.array(df_curado[columna], dtype=float)
        arreglo_interpolado = interpolar_serie_lineal(arreglo)
        df_curado[columna] = arreglo_interpolado
        
        nan_despues = int(df_curado[columna].isna().sum())
        reparados   = nan_antes - nan_despues
        
        nan_total_antes   += nan_antes
        nan_total_despues += nan_despues
        
        print(f"  [OK]  {columna[:45]:<45}  "
              f"NaN antes={nan_antes:>5}  →  reparados={reparados:>5}  "
              f"restantes={nan_despues}")
    
    print(f"\n  RESUMEN: {nan_total_antes} NaN totales interpolados → "
          f"{nan_total_despues} restantes (solo en columnas omitidas)")
    print(f"{'='*55}\n")
    
    return df_curado

# Funciones para Fase 2
# Lista de columnas continuas que se analizarán estadísticamente.
# Se excluyen columnas de texto y columnas sin sensor.
COLUMNAS_CONTINUAS = [
    "Inside Temp - °C", "High Inside Temp - °C", "Low Inside Temp - °C",
    "Inside Hum - %", "High Inside Hum - %", "Low Inside Hum - %",
    "Inside Dew Point - °C", "Inside Wet Bulb - °C",
    "Inside Heat Index - °C", "Inside High Heat Index - °C",
    "Barometer - mb", "High Bar - mb", "Low Bar - mb",
    "Absolute Pressure - mb",
    "Temp - °C", "High Temp - °C", "Low Temp - °C",
    "Hum - %", "High Hum - %", "Low Hum - %",
    "Dew Point - °C", "High Dew Point - °C", "Low Dew Point - °C",
    "Wet Bulb - °C", "High Wet Bulb - °C", "Low Wet Bulb - °C",
    "Avg Wind Speed - km/h", "Wind Run - km",
    "High Wind Speed - km/h",
    "Wind Chill - °C", "Low Wind Chill - °C",
    "Heat Index - °C", "High Heat Index - °C",
    "Thw Index - °C", "High Thw Index - °C", "Low Thw Index - °C",
    "Thsw Index - °C", "High Thsw Index - °C", "Low Thsw Index - °C",
    "Rain - mm", "High Rain Rate - mm",
    "Solar Rad - W/m^2", "High Solar Rad - W/m^2", "Solar Energy - Ly",
    "Heating Degree Days", "Cooling Degree Days",]

# FUNCIÓN DE ORDENAMIENTO
def _quicksort(lista):
    """
    QuickSort recursivo — O(n log n) promedio.
    Reemplaza al bubble sort O(n²) para series grandes.
    Pivote: elemento central de cada sublista.
    """
    if len(lista) <= 1:
        return lista

    pivote = lista[len(lista) // 2]

    menores = []
    iguales = []
    mayores = []

    for v in lista:
        if v < pivote:
            menores.append(v)
        elif v == pivote:
            iguales.append(v)
        else:
            mayores.append(v)

    return _quicksort(menores) + iguales + _quicksort(mayores)

# FUNCIÓN DE CÁLCULO DE PERCENTIL SOBRE LISTA ORDENADA
def _calcular_percentil(datos_ordenados, p):
    """
    Calcula el percentil p sobre una lista ya ordenada.

    Fórmula de posición: L = (p * n) / 100
      - Si L es entero exacto → promedio de arr[L-1] y arr[L]
      - Si no                 → arr[ceil(L) - 1]
    """
    n = len(datos_ordenados)

    if n == 0:
        return float('nan')

    L = (p * n) / 100.0
    L_entero = int(L)

    if L == L_entero and L_entero > 0:
        return (datos_ordenados[L_entero - 1] + datos_ordenados[L_entero]) / 2.0
    else:
        techo = L_entero + 1 if L > L_entero else L_entero
        indice = min(techo - 1, n - 1)
        return datos_ordenados[indice]

# FUNCIÓN PRINCIPAL DE CÁLCULO DE ESTADÍSTICOS PARA UNA SERIE NUMÉRICA
def calcular_estadisticos(serie_numpy):

    # limpiar NaN
    valores_limpios = []
    for v in serie_numpy:
        if v == v:
            valores_limpios.append(float(v))

    n = len(valores_limpios)

    if n == 0:
        return {k: float('nan') for k in
                ['n','media','varianza','desv_std','minimo',
                 'maximo','moda','moda_freq','p25','p50','p75']}

    # 1. MEDIA 
    obj = Datos(valores_limpios)
    est = Estadistica(obj)
    media = est.media()

    # 2. VARIANZA 
    varianza = est.varianza()

    # 3. DESVIACIÓN ESTÁNDAR (Newton-Raphson) 
    desv_std = raiz_cuadrada(varianza)

    # 4. MÍNIMO Y MÁXIMO 
    minimo = est.valor_minimo()
    maximo = est.valor_maximo()

    # 5. MODA (bucle directo sobre valores redondeados) 
    frecuencias = {}
    for v in valores_limpios:
        v_r = round(v, 1)
        if v_r in frecuencias:
            frecuencias[v_r] += 1
        else:
            frecuencias[v_r] = 1

    moda = None
    moda_freq = 0
    for valor, freq in frecuencias.items():
        if freq > moda_freq:
            moda_freq = freq
            moda = valor

    # 6. ORDENAR CON QUICKSORT 
    ordenados = _quicksort(valores_limpios)

    # 7. PERCENTILES 
    p25 = _calcular_percentil(ordenados, 25)
    p50 = _calcular_percentil(ordenados, 50)
    p75 = _calcular_percentil(ordenados, 75)

    return {
        'n'        : n,
        'media'    : media,
        'varianza' : varianza,
        'desv_std' : desv_std,
        'minimo'   : minimo,
        'maximo'   : maximo,
        'moda'     : moda,
        'moda_freq': moda_freq,
        'p25'      : p25,
        'p50'      : p50,
        'p75'      : p75,
    }

# FUNCIÓN PARA EL CÁLCULO DE ESTADÍSTICOS MENSUALES 
def calcular_estadisticos_mensuales(df_curado, nombre_estacion="Estación"):
    """
    Recorre cada mes presente en el DataFrame y cada columna continua,
    llamando a calcular_estadisticos() para obtener el bloque completo
    de métricas.

    El filtrado mensual se hace con un bucle for explícito sobre el
    índice — sin .groupby() ni .resample() que son caja negra.
    Parámetros:
        df_curado (DataFrame): DataFrame ya curado, índice DatetimeIndex
        nombre_estacion (str): nombre para el reporte en consola
    Retorna:
        resultados (dict): estructura anidada
            resultados[periodo][columna] = dict_estadisticos
        Ejemplos de acceso:
            resultados['2025-03']['Temp - °C']['media']
            resultados['HISTORICO']['Barometer - mb']['p75']
    """

    # Obtener lista de meses únicos presentes en el índice
    meses = []
    for ts in df_curado.index:
        periodo = f"{ts.year}-{ts.month:02d}"
        if periodo not in meses:
            meses.append(periodo)

    resultados = {}

    print(f"\n{'='*55}")
    print(f"  ESTADÍSTICOS MENSUALES — {nombre_estacion}")
    print(f"{'='*55}")

    for mes in meses:

        resultados[mes] = {}

        # Construir máscara booleana para el mes actual
        # sin .groupby() — iteramos sobre el índice manualmente
        mascara = []
        for ts in df_curado.index:
            periodo = f"{ts.year}-{ts.month:02d}"
            mascara.append(periodo == mes)

        df_mes = df_curado[mascara]

        # Cálculo de estadísticos para cada columna continua 
        for columna in COLUMNAS_CONTINUAS:
            if columna not in df_curado.columns:
                continue
            serie = np.array(df_mes[columna], dtype=float)
            resultados[mes][columna] = calcular_estadisticos(serie)

        print(f"  [{mes}]  {len(df_mes):>6} registros procesados")

    # Cálculo de estadísticos históricos sobre el total completo
    resultados['HISTORICO'] = {}

    for columna in COLUMNAS_CONTINUAS:
        if columna not in df_curado.columns:
            continue
        serie = np.array(df_curado[columna], dtype=float)
        resultados['HISTORICO'][columna] = calcular_estadisticos(serie)

    print(f"  [HISTÓRICO]  {len(df_curado):>6} registros totales procesados")
    print(f"{'='*55}\n")

    return resultados

# FUNCIÓN PARA IMPRIMIR EN CONSOLA UN RESUMEN DE ESTADÍSTICAS SOBRE UNA VARIABLE ESPECÍFICA
def imprimir_resumen_estadisticos(resultados, columna, periodos=None):
    """
    Imprime en consola una tabla resumen de estadísticos para una
    columna específica, organizada por periodo mensual y total histórico.
    Parámetros:
        resultados (dict): salida de calcular_estadisticos_mensuales()
        columna (str): nombre exacto de la columna a mostrar
        periodos (list): meses a mostrar; None = todos + HISTÓRICO
    """

    if periodos is None:
        periodos = [k for k in resultados.keys() if k != 'HISTORICO']
        periodos.append('HISTORICO')

    print(f"\n{'='*100}")
    print(f"  ESTADÍSTICOS DESCRIPTIVOS — {columna}")
    print(f"{'='*100}")
    print(f"  {'Periodo':<12} {'n':>7} {'Media':>8} {'Desv.Std':>9} "
          f"{'Mín':>7} {'P25':>7} {'P50':>7} {'P75':>7} {'Máx':>7} {'Moda':>7}")
    print(f"  {'-'*96}")

    for periodo in periodos:

        if periodo not in resultados:
            continue
        if columna not in resultados[periodo]:
            continue

        s = resultados[periodo][columna]

        # separador visual antes del histórico
        if periodo == 'HISTORICO':
            print(f"  {'-'*96}")

        print(f"  {periodo:<12} "
              f"{int(s['n']):>7} "
              f"{s['media']:>8.2f} "
              f"{s['desv_std']:>9.3f} "
              f"{s['minimo']:>7.2f} "
              f"{s['p25']:>7.2f} "
              f"{s['p50']:>7.2f} "
              f"{s['p75']:>7.2f} "
              f"{s['maximo']:>7.2f} "
              f"{s['moda']:>7.2f}")

    print(f"{'='*100}\n")

# Funciones para Fase 3
# FUNCIÓN PARA CALCULAR EL LOGARITMO BASE 10 DE UN NÚMERO, USANDO SERIES DE TAYLOR
def log10_serie(x, terminos=500):
    """
    Calcula el logaritmo base 10 de x usando la serie de Taylor.
    x debe ser mayor que 0.
    """
    if x <= 0:
        raise ValueError("El logaritmo solo está definido para números positivos.")
    
    # Constante ln(10) para el cambio de base
    # Aproximación de ln(10)
    ln10 = 2.302585092994046
    
    # Preparación para la serie: y = (x-1)/(x+1)
    y = (x - 1) / (x + 1)
    y_cuadrado = y**2
    
    suma = 0.0
    potencia_y = y
    
    # Cálculo de la serie: 2 * (y + y^3/3 + y^5/5 + ...)
    for n in range(terminos):
        divisor = 2 * n + 1
        suma += potencia_y / divisor
        potencia_y *= y_cuadrado
        
    ln_x = 2 * suma
    
    return ln_x / ln10

# FUNCIÓN PARA CALCULAR EL NÚMERO DE BINS A OCUPAR EN HISTOGRAMAS USANDO LA REGLA DE STURGES
def calcular_bins_sturges(serie_numpy):
    """
    Calcula dinámicamente el número óptimo de intervalos (bins)
    para un histograma aplicando la Regla de Sturges:
        k = 1 + 3.322 * log₁₀(n)
        Donde 
        - n = número de datos válidos (sin NaN)
        - k = número recomendado de bins
    El logaritmo se calcula manualmente mediante la función log10_serie()
    donde ln se aproxima por la serie de Taylor
    Parámetros:
        serie_numpy (np.array): serie de datos sin NaN
    Retorna:
        k (int): número de bins recomendado
        ancho (float): ancho de cada bin
        minimo (float): valor mínimo de la serie
        maximo (float): valor máximo de la serie
    """

    # limpiar NaN
    datos = []
    for v in serie_numpy:
        if v == v:
            datos.append(float(v))

    n = len(datos)
    if n == 0:
        return 1, 1.0, 0.0, 1.0

    # mínimo y máximo con bucle 
    minimo = datos[0]
    maximo = datos[0]
    for v in datos:
        if v < minimo:
            minimo = v
        if v > maximo:
            maximo = v

    # log₁₀(n) mediante identidad natural 
    log10_n = log10_serie(n)

    # Regla de Sturges 
    k_exacto = 1.0 + 3.322 * log10_n

    # Redondear hacia arriba manualmente (ceil sin math.ceil)
    k_entero = int(k_exacto)
    k = k_entero + 1 if k_exacto > k_entero else k_entero

    # ancho de cada bin 
    rango = maximo - minimo
    ancho = rango / k if k > 0 else rango

    return k, ancho, minimo, maximo


def graficar_histograma(df_curado, columna, nombre_estacion="Estación",
                        color_barras="#2196F3", color_media="#E53935",
                        color_mediana="#43A047"):
    """
    Genera un histograma de frecuencias para una variable continua,
    calculando los bins dinámicamente con la Regla de Sturges.
    El conteo de frecuencias por intervalo se hace con un bucle
    explícito — sin np.histogram() ni plt.hist() con datos crudos.

    Superpone líneas verticales de media y mediana calculadas
    previamente por calcular_estadisticos().

    Parámetros:
        df_curado        (DataFrame): datos limpios con índice DatetimeIndex
        columna          (str)      : nombre exacto de la columna a graficar
        nombre_estacion  (str)      : etiqueta para el título
        color_barras     (str)      : color hex de las barras
        color_media      (str)      : color hex de la línea de media
        color_mediana    (str)      : color hex de la línea de mediana
    """

    # extraer serie limpia 
    serie = np.array(df_curado[columna], dtype=float)

    datos = []
    for v in serie:
        if v == v:
            datos.append(float(v))

    n = len(datos)
    if n == 0:
        print(f"  Sin datos para graficar: {columna}")
        return

    # parámetros de bins via Sturges
    k, ancho, minimo, maximo = calcular_bins_sturges(np.array(datos))

    # construir bordes de los k intervalos 
    # bordes[i] = límite inferior del bin i
    # bordes[i+1] = límite superior del bin i
    bordes = []
    for i in range(k + 1):
        bordes.append(minimo + i * ancho)

    # Ampliar ligeramente el último borde para incluir el valor máximo
    bordes[-1] = maximo + 1e-9

    # contar frecuencias por bin con bucle explícito 
    frecuencias = []
    for _ in range(k):
        frecuencias.append(0)

    for v in datos:
        # Encontrar el bin al que pertenece v
        for i in range(k):
            if bordes[i] <= v < bordes[i + 1]:
                frecuencias[i] += 1
                break

    # calcular media y mediana para las líneas de referencia 
    suma = 0.0
    for v in datos:
        suma += v
    media = suma / n

    ordenados = _quicksort(datos)
    mediana   = _calcular_percentil(ordenados, 50)

    # construir etiquetas del eje x (centro de cada bin) 
    centros = []
    etiquetas = []
    for i in range(k):
        centro = (bordes[i] + bordes[i + 1]) / 2.0
        centros.append(centro)
        etiquetas.append(f"[{bordes[i]:.1f}, {bordes[i+1]:.1f})")

    # RENDERIZADO CON MATPLOTLIB 
    fig, ax = plt.subplots(figsize=(12, 5))

    # Dibujar barras: matplotlib solo recibe los valores ya calculados
    posiciones = list(range(k))
    ax.bar(posiciones, frecuencias, width=1.0,
       color=color_barras, edgecolor="#cccccc",
       linewidth=0.5, alpha=0.88, label="Frecuencia")

    # Líneas verticales de media y mediana
    # Convertir los valores reales a posiciones en el eje de bins
    pos_media   = (media   - minimo) / ancho
    pos_mediana = (mediana - minimo) / ancho

    ax.axvline(x=pos_media,   color=color_media,   linewidth=2,
               linestyle="--", label=f"Media = {media:.2f}")
    ax.axvline(x=pos_mediana, color=color_mediana, linewidth=2,
               linestyle=":",  label=f"Mediana = {mediana:.2f}")

    # Etiquetas y formato
    ax.set_xticks(posiciones)
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=8)
    ax.set_xlabel(columna, fontsize=11)
    ax.set_ylabel("Frecuencia absoluta", fontsize=11)
    ax.set_title(
        f"Histograma de Frecuencias — {columna}\n"
        f"Estación {nombre_estacion}  |  n={n:,}  |  "
        f"Bins={k} (Regla de Sturges)",
        fontsize=12, fontweight="bold"
    )
    ax.legend(fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.show()

# FUNCIÓN PARA GRAFICAR UN DIAGRAMA DE CAJA Y BIGOTES (BOXPLOT) MENSUAL COMPARATIVO
def graficar_boxplot_mensual(df_curado, columna="Temp - °C",
                              nombre_estacion="Estación"):
    """
    Genera un diagrama de caja y bigotes (boxplot) mensual comparativo
    para una variable continua.

    Cada caja se construye manualmente a partir de los percentiles
    P25, P50 y P75 calculados con _quicksort() y _calcular_percentil().
    Los bigotes se proyectan según el criterio de Tukey:
        bigote_inferior = P25 - 1.5 * IQR
        bigote_superior = P75 + 1.5 * IQR
    limitados al mínimo y máximo real de los datos del mes.

    Los outliers son puntos fuera del rango de los bigotes y se
    grafican individualmente como marcadores.

    Parámetros:
        df_curado       (DataFrame): datos limpios, índice DatetimeIndex
        columna         (str)      : variable a graficar
        nombre_estacion (str)      : etiqueta para el título
    """

    # obtener meses únicos en orden cronológico 
    meses = []
    for ts in df_curado.index:
        periodo = f"{ts.year}-{ts.month:02d}"
        if periodo not in meses:
            meses.append(periodo)

    # calcular estadísticos por mes 
    # Guardamos todo lo necesario para dibujar cada caja
    datos_por_mes = []

    for mes in meses:

        # filtrar filas del mes con bucle explícito
        mascara = []
        for ts in df_curado.index:
            mascara.append(f"{ts.year}-{ts.month:02d}" == mes)

        serie = []
        for v, m in zip(df_curado[columna], mascara):
            if m and v == v:   # m=True y no es NaN
                serie.append(float(v))

        if len(serie) < 4:
            continue

        # ordenar con quicksort
        ordenados = _quicksort(serie)

        # percentiles
        p25 = _calcular_percentil(ordenados, 25)
        p50 = _calcular_percentil(ordenados, 50)
        p75 = _calcular_percentil(ordenados, 75)
        iqr = p75 - p25

        # bigotes de Tukey: limitados al min/max real
        limite_inf = p25 - 1.5 * iqr
        limite_sup = p75 + 1.5 * iqr

        # bigote real = valor más extremo DENTRO del límite de Tukey
        bigote_inf = ordenados[0]   # empezar en el mínimo
        for v in ordenados:
            if v >= limite_inf:
                bigote_inf = v
                break

        bigote_sup = ordenados[-1]  # empezar en el máximo
        for v in reversed(ordenados):
            if v <= limite_sup:
                bigote_sup = v
                break

        # outliers: valores fuera de los bigotes reales
        outliers = []
        for v in ordenados:
            if v < bigote_inf or v > bigote_sup:
                outliers.append(v)

        datos_por_mes.append({
            'mes'       : mes,
            'p25'       : p25,
            'p50'       : p50,
            'p75'       : p75,
            'iqr'       : iqr,
            'bigote_inf': bigote_inf,
            'bigote_sup': bigote_sup,
            'outliers'  : outliers,
            'n'         : len(serie),
        })

    n_meses = len(datos_por_mes)
    if n_meses == 0:
        print("Sin datos suficientes para graficar.")
        return

    # RENDERIZADO CON MATPLOTLIB 
    fig, ax = plt.subplots(figsize=(max(14, n_meses * 0.85), 6))

    # Paleta de colores alternada por año
    def color_mes(mes_str):
        anio = int(mes_str[:4])
        return "#1565C0" if anio == 2025 else "#6A1B9A"

    for i, d in enumerate(datos_por_mes):

        x     = i + 1          # posición en el eje x
        ancho = 0.5            # ancho de la caja
        color = color_mes(d['mes'])

        # caja (P25 a P75) 
        ax.add_patch(plt.Rectangle(
            (x - ancho / 2, d['p25']),   # esquina inferior izquierda
            ancho,                        # ancho
            d['p75'] - d['p25'],          # alto = IQR
            linewidth=1.5,
            edgecolor=color,
            facecolor=color,
            alpha=0.25,
            zorder=2,
        ))

        # línea de mediana (P50) 
        ax.plot(
            [x - ancho / 2, x + ancho / 2],
            [d['p50'], d['p50']],
            color=color, linewidth=2.5, zorder=3,
        )

        # bigote inferior (línea vertical) 
        ax.plot(
            [x, x],
            [d['bigote_inf'], d['p25']],
            color=color, linewidth=1.2,
            linestyle="-", zorder=2,
        )

        # bigote superior (línea vertical) 
        ax.plot(
            [x, x],
            [d['p75'], d['bigote_sup']],
            color=color, linewidth=1.2,
            linestyle="-", zorder=2,
        )

        # tapas de los bigotes (líneas horizontales) 
        semi = ancho * 0.35
        ax.plot(
            [x - semi, x + semi],
            [d['bigote_inf'], d['bigote_inf']],
            color=color, linewidth=1.2, zorder=2,
        )
        ax.plot(
            [x - semi, x + semi],
            [d['bigote_sup'], d['bigote_sup']],
            color=color, linewidth=1.2, zorder=2,
        )

        # outliers 
        for ov in d['outliers']:
            ax.plot(x, ov, marker="o", markersize=3,
                    color=color, alpha=0.5, zorder=4)

        # etiqueta n bajo cada caja 
        ax.text(x, d['bigote_inf'] - 0.4, f"n={d['n']}",
                ha="center", va="top", fontsize=6.5, color="#555555")

    # eje x: etiquetas de mes 
    posiciones  = list(range(1, n_meses + 1))
    etiquetas_x = [d['mes'] for d in datos_por_mes]
    ax.set_xticks(posiciones)
    ax.set_xticklabels(etiquetas_x, rotation=45, ha="right", fontsize=9)

    # leyenda manual de años 
    from matplotlib.patches import Patch
    leyenda = [
        Patch(facecolor="#1565C0", alpha=0.5, label="2025"),
        Patch(facecolor="#6A1B9A", alpha=0.5, label="2026"),
    ]
    ax.legend(handles=leyenda, fontsize=10, loc="upper right")

    ax.set_ylabel(columna, fontsize=11)
    ax.set_title(
        f"Diagrama de Caja y Bigotes Mensual — {columna}\n"
        f"Estación {nombre_estacion}  |  Bigotes: criterio de Rango Intercuartílico - IQR",
        fontsize=12, fontweight="bold",
    )
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_xlim(0.3, n_meses + 0.7)

    plt.tight_layout()
    plt.show()

# FUNCIÓN PARA GRAFICAR UNA ROSA DE LOS VIENTOS POLAR CON DIRECCIONES CARDINALES PARSEADAS A ÁNGULOS
def graficar_rosa_vientos(df_curado, nombre_estacion="Estación"):
    """
    Genera una Rosa de los Vientos polar para la estación dada,
    replicando el gráfico distintivo del dashboard WeatherLink.

    Algoritmo:
      1. Parsea las cadenas cardinales (N, NNE, NE...) a ángulos en
         grados mediante una tabla de mapeo de 16 rumbos de 22.5° c/u.
      2. Convierte los ángulos a radianes para el eje polar.
      3. Cuenta la frecuencia de registros por sector.
      4. Proyecta barras en subplot polar con Norte en el cenit y
         sentido horario, usando ax.bar() con valores ya calculados.

    El parseo y conteo se realizan con bucles explícitos — sin
    pd.cut(), np.histogram() ni funciones de caja negra.

    Parámetros:
        df_curado       (DataFrame): datos limpios, índice DatetimeIndex
        nombre_estacion (str)      : etiqueta para el título
    """

    # 1. TABLA DE MAPEO: rumbo cardinal - grados azimutales 
    # 16 rumbos equidistantes de 22.5° comenzando en Norte (0°)
    # y avanzando en sentido horario.
    TABLA_RUMBOS = {
        'N'  :   0.0,
        'NNE':  22.5,
        'NE' :  45.0,
        'ENE':  67.5,
        'E'  :  90.0,
        'ESE': 112.5,
        'SE' : 135.0,
        'SSE': 157.5,
        'S'  : 180.0,
        'SSW': 202.5,
        'SW' : 225.0,
        'WSW': 247.5,
        'W'  : 270.0,
        'WNW': 292.5,
        'NW' : 315.0,
        'NNW': 337.5,
    }

    # Orden de los 16 rumbos en sentido horario para el eje polar
    ORDEN_RUMBOS = [
        'N','NNE','NE','ENE',
        'E','ESE','SE','SSE',
        'S','SSW','SW','WSW',
        'W','WNW','NW','NNW',
    ]

    # 2. CONTEO DE FRECUENCIAS POR SECTOR 
    # Inicializar contadores en 0 para cada rumbo
    frecuencias = {}
    for rumbo in ORDEN_RUMBOS:
        frecuencias[rumbo] = 0

    total_validos = 0

    for v in df_curado['Prevailing Wind Dir']:
        # omitir NaN
        if v != v:
            continue
        rumbo = str(v).strip().upper()
        if rumbo in frecuencias:
            frecuencias[rumbo] += 1
            total_validos += 1

    if total_validos == 0:
        print("Sin datos de dirección de viento para graficar.")
        return

    # 3. CONVERTIR A RADIANES 
    # Para que Norte quede en el cenit y el sentido sea horario,
    # usamos la transformación:
    #     theta = (grados_azimutales) * π / 180

    PI = 3.141592653589793

    angulos_rad = []
    valores_freq = []
    etiquetas    = []

    for rumbo in ORDEN_RUMBOS:
        grados = TABLA_RUMBOS[rumbo]
        theta  = (grados) * PI / 180.0
        angulos_rad.append(theta)
        valores_freq.append(frecuencias[rumbo])
        etiquetas.append(rumbo)

    # 4. CALCULAR PORCENTAJES PARA LAS ETIQUETAS 
    porcentajes = []
    for f in valores_freq:
        porcentajes.append(f / total_validos * 100.0)

    # 5. ANCHO DE CADA SECTOR EN RADIANES 
    # 16 sectores equidistantes → 360° / 16 = 22.5° por sector
    # Con un pequeño gap entre barras (factor 0.85)
    ancho_sector = (2.0 * PI / 16) * 0.85

    # 6. PALETA DE COLORES por intensidad de frecuencia 
    freq_max = 0
    for f in valores_freq:
        if f > freq_max:
            freq_max = f

    # Gradiente de azul claro a azul oscuro proporcional a frecuencia
    colores = []
    for f in valores_freq:
        intensidad = f / freq_max if freq_max > 0 else 0
        # RGB: de (0.6, 0.8, 1.0) azul claro a (0.05, 0.3, 0.7) azul oscuro
        r = 0.6  - 0.55 * intensidad
        g = 0.8  - 0.50 * intensidad
        b = 1.0  - 0.30 * intensidad
        colores.append((r, g, b))

    # RENDERIZADO CON MATPLOTLIB 
    fig = plt.figure(figsize=(9, 9))
    ax  = fig.add_subplot(111, projection='polar')

    # Dibujar barras con ax.bar() — recibe ángulos y frecuencias
    # ya calculados, no datos crudos
    ax.bar(
        angulos_rad,
        valores_freq,
        width=ancho_sector,
        color=colores,
        edgecolor='white',
        linewidth=0.6,
        alpha=0.92,
    )

    # Norte en el cenit, sentido horario 
    ax.set_theta_zero_location('N')   # Norte arriba
    ax.set_theta_direction(-1)        # sentido horario

    # Etiquetas de los 16 rumbos en el perímetro 
    angulos_etiq = []
    for rumbo in ORDEN_RUMBOS:
        grados = TABLA_RUMBOS[rumbo]
        angulos_etiq.append(grados * PI / 180.0)

    ax.set_xticks(angulos_etiq)
    ax.set_xticklabels(ORDEN_RUMBOS, fontsize=9)

    # Etiquetas radiales (frecuencia absoluta) 
    ax.set_rlabel_position(112.5)   # colocar etiquetas en ESE
    ax.tick_params(axis='y', labelsize=8)

    # Anotación del rumbo predominante 
    indice_max = 0
    for i in range(len(valores_freq)):
        if valores_freq[i] > valores_freq[indice_max]:
            indice_max = i

    rumbo_predominante = ORDEN_RUMBOS[indice_max]
    freq_predominante = valores_freq[indice_max]
    pct_predominante = porcentajes[indice_max]

    ax.set_title(
        f"Rosa de los Vientos — Estación {nombre_estacion}\n"
        f"Dirección predominante: {rumbo_predominante}  "
        f"({freq_predominante:,} registros — {pct_predominante:.1f}%)\n"
        f"Total registros válidos: {total_validos:,}",
        fontsize=12, fontweight="bold", pad=20,
    )

    ax.grid(True, linestyle='--', alpha=0.4)

    plt.tight_layout()
    plt.show()

# Funciones Fase 4
# FUNCIÓN PARA ALINEAR TEMPORALMENTE LOS DATAFRAMES DE AMBAS ESTACIONES CONSERVANDO SOLO LOS TIMESTAMPS COINCIDENTES
def alinear_estaciones(df_ues_curado, df_eep_curado):
   
    """
    Sincroniza temporalmente los DataFrames de ambas estaciones
    conservando únicamente los timestamps exactamente coincidentes
    (inner join por índice).

    UES muestrea cada 15 min y EEP cada 5 min, por lo que los
    timestamps comunes son los registros de EEP que coinciden con
    las marcas de UES (:00, :15, :30, :45).

    Parámetros:
        df_ues_curado (DataFrame): datos curados de 7GT-UES
        df_eep_curado (DataFrame): datos curados de 7GT-EEP

    Retorna:
        df_ues_alin (DataFrame): UES filtrado a timestamps comunes
        df_eep_alin (DataFrame): EEP filtrado a timestamps comunes
    """

    # Encontrar timestamps comunes iterando sobre el índice menor
    # (más eficiente que comparar todos contra todos)
    idx_ues = set(df_ues_curado.index)
    idx_eep = set(df_eep_curado.index)

    # Intersección manual
    comunes = []
    for ts in df_ues_curado.index:
        if ts in idx_eep:
            comunes.append(ts)

    # Ordenar cronológicamente
    comunes = _quicksort(comunes)

    # Filtrar ambos DataFrames a los timestamps comunes
    df_ues_alin = df_ues_curado[df_ues_curado.index.isin(comunes)]
    df_eep_alin = df_eep_curado[df_eep_curado.index.isin(comunes)]

    print(f"\n{'='*55}")
    print(f"  ALINEACIÓN TEMPORAL INTER-ESTACIONAL")
    print(f"{'='*55}")
    print(f"  UES original : {len(df_ues_curado):>7} registros")
    print(f"  EEP original : {len(df_eep_curado):>7} registros")
    print(f"  Comunes      : {len(comunes):>7} timestamps sincronizados")
    print(f"  Desde : {comunes[0]}")
    print(f"  Hasta : {comunes[-1]}")
    print(f"{'='*55}\n")

    return df_ues_alin, df_eep_alin


# FUNCIÓN PARA CALCULAR EL COEFICIENTE DE CORRELACIÓN DE PEARSON ENTRE LAS DOS SERIES NUMÉRICAS
def calcular_pearson(serie_x, serie_y):
    """
    Calcula el Coeficiente de Correlación de Pearson entre dos series
    numéricas del mismo tamaño, implementado desde cero con bucles.

    Parámetros:
        serie_x (np.array): primera variable (ej. presión UES)
        serie_y (np.array): segunda variable (ej. presión EEP)

    Retorna:
        r (float): coeficiente entre -1.0 y 1.0
        n (int)  : número de pares válidos usados
    """

    # emparejar y limpiar NaN simultáneamente 
    # Solo se usan pares donde AMBOS valores son válidos
    pares_x = []
    pares_y = []

    for vx, vy in zip(serie_x, serie_y):
        if vx == vx and vy == vy:   # ninguno es NaN
            pares_x.append(float(vx))
            pares_y.append(float(vy))

    n = len(pares_x)

    if n < 2:
        return float('nan'), n

    # 1. MEDIAS 
    suma_x = 0.0
    suma_y = 0.0
    for i in range(n):
        suma_x += pares_x[i]
        suma_y += pares_y[i]

    media_x = suma_x / n
    media_y = suma_y / n

    # 2. NUMERADOR: covarianza 
    numerador = 0.0
    for i in range(n):
        numerador += (pares_x[i] - media_x) * (pares_y[i] - media_y)

    # 3. DENOMINADOR: producto de desviaciones 
    suma_cuad_x = 0.0
    suma_cuad_y = 0.0
    for i in range(n):
        dx = pares_x[i] - media_x
        dy = pares_y[i] - media_y
        suma_cuad_x += dx * dx
        suma_cuad_y += dy * dy

    # Raíz cuadrada con método implementado previamente
    denominador = raiz_cuadrada(suma_cuad_x) * raiz_cuadrada(suma_cuad_y)

    if denominador == 0.0:
        return float('nan'), n

    r = numerador / denominador

    return r, n

# FUNCIÓN PARA CALCULAR CORRELACIONES INTER-ESTACIONALES ENTRE LAS MISMAS VARIABLES DE AMBAS ESTACIONES ALINEADAS
def calcular_correlaciones_interestacional(df_ues_alin, df_eep_alin):
    """
    Calcula el coeficiente de Pearson entre las mismas variables de
    ambas estaciones alineadas temporalmente, para todas las columnas
    del catálogo continuo.

    Imprime una tabla resumen interpretando el nivel de correlación:
        |r| >= 0.90 → Muy alta
        |r| >= 0.70 → Alta
        |r| >= 0.50 → Moderada
        |r| >= 0.30 → Baja
        |r| <  0.30 → Muy baja o nula

    Parámetros:
        df_ues_alin (DataFrame): UES alineado
        df_eep_alin (DataFrame): EEP alineado

    Retorna:
        correlaciones (dict): {columna: {'r': float, 'n': int}}
    """

    correlaciones = {}

    print(f"\n{'='*75}")
    print(f"  CORRELACIÓN DE PEARSON — 7GT-UES vs 7GT-EEP")
    print(f"{'='*75}")
    print(f"  {'Variable':<45} {'r':>8}  {'n':>7}  {'Interpretación'}")
    print(f"  {'-'*71}")

    for columna in COLUMNAS_CONTINUAS:

        # verificar que la columna exista en ambas estaciones
        if columna not in df_ues_alin.columns:
            continue
        if columna not in df_eep_alin.columns:
            continue

        serie_ues = np.array(df_ues_alin[columna], dtype=float)
        serie_eep = np.array(df_eep_alin[columna], dtype=float)

        r, n = calcular_pearson(serie_ues, serie_eep)

        if r != r:   # NaN
            continue

        correlaciones[columna] = {'r': r, 'n': n}

        # Interpretación cualitativa
        r_abs = r if r >= 0 else -r
        if r_abs >= 0.90:
            interpretacion = "Muy alta"
        elif r_abs >= 0.70:
            interpretacion = "Alta"
        elif r_abs >= 0.50:
            interpretacion = "Moderada"
        elif r_abs >= 0.30:
            interpretacion = "Baja"
        else:
            interpretacion = "Muy baja / nula"

        signo = "+" if r >= 0 else "-"
        print(f"  {columna:<45} {r:>+8.4f}  {n:>7,}  {interpretacion}")

    print(f"{'='*75}\n")

    return correlaciones

# FUNCIÓN PARA GRAFICAR UN DIAGRAMA DE DISPERSIÓN ENTRE LAS MISMAS VARIABLES DE AMBAS ESTACIONES, MOSTRANDO EL COEFICIENTE r CALCULADO
def graficar_dispersion_pearson(df_ues_alin, df_eep_alin, columna,correlaciones):
    """
    Genera un gráfico de dispersión (scatter) entre la misma variable
    de ambas estaciones, mostrando el coeficiente r calculado.

    Útil para validar visualmente la correlación numérica.

    Parámetros:
        df_ues_alin   (DataFrame): UES alineado
        df_eep_alin   (DataFrame): EEP alineado
        columna       (str)      : variable a graficar
        correlaciones (dict)     : salida de calcular_correlaciones_...()
    """

    if columna not in correlaciones:
        print(f"  Columna '{columna}' no encontrada en correlaciones.")
        return

    # Extraer pares válidos
    pares_x = []
    pares_y = []
    for vx, vy in zip(df_ues_alin[columna], df_eep_alin[columna]):
        if vx == vx and vy == vy:
            pares_x.append(float(vx))
            pares_y.append(float(vy))

    r = correlaciones[columna]['r']
    n = correlaciones[columna]['n']

    fig, ax = plt.subplots(figsize=(7, 6))

    ax.scatter(pares_x, pares_y,
               alpha=0.08, s=3,
               color="#1565C0", zorder=2)

    # Línea de tendencia manual (regresión lineal desde cero)
    suma_x = 0.0
    suma_y = 0.0
    for v in pares_x: suma_x += v
    for v in pares_y: suma_y += v
    mx = suma_x / n
    my = suma_y / n

    num = 0.0
    den = 0.0
    for i in range(n):
        dx = pares_x[i] - mx
        num += dx * (pares_y[i] - my)
        den += dx * dx

    pendiente   = num / den if den != 0 else 0.0
    intercepto  = my - pendiente * mx

    # Dibujar línea de tendencia entre min y max de x
    x_min = pares_x[0]
    x_max = pares_x[0]
    for v in pares_x:
        if v < x_min: x_min = v
        if v > x_max: x_max = v

    ax.plot(
        [x_min, x_max],
        [pendiente * x_min + intercepto,
         pendiente * x_max + intercepto],
        color="#E53935", linewidth=1.8,
        linestyle="--", label=f"Tendencia lineal",
        zorder=3,
    )

    ax.set_xlabel(f"{columna}  —  7GT-UES", fontsize=10)
    ax.set_ylabel(f"{columna}  —  7GT-EEP", fontsize=10)
    ax.set_title(
        f"Dispersión inter-estacional — {columna}\n"
        f"r de Pearson = {r:+.4f}  |  n = {n:,}",
        fontsize=12, fontweight="bold",
    )
    ax.legend(fontsize=9)
    ax.grid(linestyle="--", alpha=0.35)

    plt.tight_layout()
    plt.show()