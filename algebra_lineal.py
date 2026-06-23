"""
Universidad de El Salvador
Facultad de Ingneiería y Arquitectura
Análisis Numérico

Alumno: Sergio Alejandro Orellana García - OG24004

Clase AlgebraLineal para Parcial #2
El presente archivo contiene la implementación de la clase Matriz y la clase AlgebraLineal

Para Clase Matriz:
Atributos:
    - datos: valores de la matriz de datos (numpy array)
    - filas: cantidad de filas de la matriz
    - columnas: cantidad de columnas de la matriz
Métodos:
    Constructor: inicializa la matriz de datos a partir de una lista o con ceros

    Métodos de manejo de entradas de datos, impresión en pantalla y escritura de archivos:
    - actualizar_dimensiones: actualiza los atributos de filas y columnas
    - escribir_csv: método para escribir la matriz y opcionalmente un vector de resultados B en un archivo csv
    - leer_sistema_desdearchivo: método de clase para leer un sistema de ecuaciones desde un CSV o archivo de texto
    - leer_sistema_consola: método de clase para recibir un sistema de ecuaciones desde la línea de comandos
    - leer_matriz_consola: método de clase para recibir una matriz de datos desde la línea de comandos
    - leer_matriz_desdearchivo: método de clase para leer una matriz de datos desde un archivo CSV o de texto
    - imprimir: método para imprimir la matriz de datos en terminal

Para Clase AlgebraLineal:
Atributos:
    - matriz: instancia de la clase Matriz que contiene la matriz de datos A y el vector de términos independientes B
Métodos:
    Constructor: inicializa la clase con una matriz de datos y un vector de términos independientes (opcional)
    imprimir_resultado: método para imprimir resultados, considera 4 casos:
        1. Si el resultado es un vector (solución de un sistema)
        2. Si el resultado es una matriz (resultado de una operación entre matrices)
        3. Si el resultado es una tupla de dos matrices (resultado de una descomposición LU)
        4. Si el resultado es un número o escalar (resultado de una operación como el determinante)

    Métodos para resolver sistemas de ecuaciones
    - pivoteo_completo: método auxiliar para realizar pivoteo completo durante la eliminación gaussiana.
    - pivoteo_parcial: método auxiliar para realizar pivoteo parcial durante la eliminación gaussiana.
    - gauss_sin_pivote: método para resolver un sistema de ecuaciones utilizando eliminación gaussiana sin pivoteo
    - gauss_con_pivote: método para resolver un sistema de ecuaciones utilizando eliminación gaussiana con pivoteo completo
    - gauss_jordan_sin_pivote: método para resolver un sistema de ecuaciones utilizando eliminación gauss-jordan sin pivoteo
    - gauss_jordan_con_pivote: método para resolver un sistema de ecuaciones utilizando eliminación gauss-jordan con pivoteo completo
    - gauss_seidel_sin_pivote: método para resolver un sistema de ecuaciones utilizando el método iterativo de Gauss-Seidel sin pivoteo
    - gauss_seidel_con_pivote: método para resolver un sistema de ecuaciones utilizando el método iterativo de Gauss-Seidel con pivoteo parcial
    - descomposicion_LU: método que devuelve la descomposición LU de la matriz A
    - validacion_solucion: método para validar la solución de un sistema de ecuaciones, calculando el error relativo

    Métodos de álgebra lineal para operaciones entre matrices
    - suma: método para sumar dos matrices
    - resta: método para restar dos matrices
    - multiplicacion: método para multiplicar dos matrices
    - multiplicacion_polinomios: método para multiplicar dos polinomios representados como vectores de coeficientes
    - division_polinomios: método para dividir dos polinomios representados como vectores de coeficientes, devolviendo el cociente y el residuo
    - multiplicacion_hadamard: método para multiplicar dos matrices utilizando el producto de Hadamard
    - transpuesta: método para calcular la transpuesta de una matriz
    - inversa: método para calcular la inversa de una matriz utilizando la función inv de scipy
    - determinante: método para calcular el determinante de una matriz utilizando la función det



"""

import numpy as np
import matplotlib.pyplot as plt
import csv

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