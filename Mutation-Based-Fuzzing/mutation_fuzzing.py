import time
from pathlib import Path

from mutator import cargar_tableros, generar_mutacion
from validator import es_tablero_valido
from runner import BoardRunner, PASS, FAIL, UNRESOLVED

# Ruta al directorio donde se almacenan los resultados del fuzzing.
RUTA_RESULTADOS = Path (__file__).resolve ().parent / "results"

# Ruta al archivo que contiene únicamente los tableros inválidos generados.
RUTA_TABLEROS_MUTADOS = RUTA_RESULTADOS / "mutated_boards.txt"

# Ruta al archivo que contiene información detallada de cada mutación.
RUTA_RESULTADOS_MUTACIONES = RUTA_RESULTADOS / "mutation_results.txt"

# Ruta al archivo que contiene los resultados de todas las ejecuciones.
RUTA_RESULTADOS_EJECUCION = RUTA_RESULTADOS / "results.txt"

# Ruta al archivo donde se almacenan las ejecuciones fallidas.
RUTA_FALLOS = RUTA_RESULTADOS / "failures.txt"

# Ruta al archivo donde se almacenan únicamente las ejecuciones no resueltas.
RUTA_NO_RESUELTOS = RUTA_RESULTADOS / "unresolved.txt"

# Ruta al archivo que contiene el reporte general del fuzzing.
RUTA_REPORTE = RUTA_RESULTADOS / "fuzzing_results.txt"

# Cantidad máxima de intentos permitidos por cada mutación inválida.
MAX_INTENTOS_POR_MUTACION = 100

def generar_tableros_invalidos (tableros_validos, cantidad):
    """
    Genera una cantidad determinada de tableros inválidos mediante
    mutaciones aleatorias sobre tableros válidos.

    Se selecciona aleatoriamente una semilla y se aplica una mutación
    utilizando el mutador. Luego, se utiliza el validador para descartar
    aquellas mutaciones que continúen representando tableros válidos.

    El proceso se repite hasta alcanzar la cantidad solicitada de
    tableros inválidos o superar el límite máximo de intentos.

    Parameters
    ----------
    tableros_validos : list [str]
        Lista de cadenas que representan tableros válidos utilizados
        como semillas para las mutaciones.

    cantidad : int
        Cantidad de tableros inválidos que se desea generar.

    Returns
    -------
    list [tuple [str, str, str]]
        Lista de tuplas que contienen el tablero original, el tablero
        mutado y el tipo de mutación aplicada.

    Raises
    ------
    TypeError
        Si la cantidad solicitada no es un entero.
    ValueError
        Si la cantidad solicitada no es positiva o no hay semillas válidas.
    RuntimeError
        Si no se logra generar la cantidad solicitada de tableros inválidos
        dentro del límite máximo de intentos.
    """

    # Se verifica que la cantidad solicitada sea un entero.
    if not isinstance (cantidad, int) or isinstance (cantidad, bool):
        raise TypeError ("La cantidad de mutaciones debe ser un entero.")

    # Se verifica que la cantidad solicitada sea positiva.
    if cantidad <= 0:
        raise ValueError ("La cantidad de mutaciones debe ser positiva.")

    # Se verifica que existan semillas disponibles para mutar.
    if not tableros_validos:
        raise ValueError ("No hay tableros válidos disponibles para mutar.")

    # Se almacena cada tablero inválido generado junto con su información.
    tableros_invalidos = []

    # Se contabilizan los intentos realizados durante la generación.
    intentos = 0

    # Se establece un límite para evitar que el proceso quede indefinidamente intentando mutar.
    max_intentos = cantidad * MAX_INTENTOS_POR_MUTACION

    while len (tableros_invalidos) < cantidad and intentos < max_intentos:

        # Se genera una mutación aleatoria a partir de una semilla válida.
        original, mutado, tipo_mutacion = generar_mutacion (tableros_validos)

        # Se contabiliza el intento realizado.
        intentos += 1

        # Se descartan las mutaciones que continúen siendo válidas.
        if es_tablero_valido (mutado):
            continue

        # Se conserva la mutación inválida junto con su información.
        tableros_invalidos.append ((original, mutado, tipo_mutacion))

    # Se verifica si se logró generar la cantidad solicitada.
    if len (tableros_invalidos) < cantidad:
        raise RuntimeError (
            "No se logró generar la cantidad solicitada de tableros "
            f"inválidos. Generados: {len (tableros_invalidos)}. "
            f"Solicitados: {cantidad}. Intentos realizados: {intentos}."
        )

    return tableros_invalidos

def guardar_resultados (tableros_invalidos):
    """
    Guarda los tableros inválidos generados y la información de cada
    mutación en archivos separados.

    El archivo mutated_boards.txt contiene únicamente las cadenas
    mutadas, una por línea, para facilitar su posterior procesamiento
    por el runner.

    El archivo mutation_results.txt contiene el número de prueba, el
    tipo de mutación, el tablero original y el tablero mutado.

    Parameters
    ----------
    tableros_invalidos : list [tuple [str, str, str]]
        Lista de tuplas que contienen el tablero original, el tablero
        mutado y el tipo de mutación aplicada.
    """

    # Se crea el directorio de resultados si todavía no existe.
    RUTA_RESULTADOS.mkdir (parents = True, exist_ok = True)

    # Se abre el archivo de tableros mutados en modo escritura.
    with open (RUTA_TABLEROS_MUTADOS, "w", encoding = "utf-8") as archivo:
        
        for _, mutado, _ in tableros_invalidos:

            # Se escribe únicamente la cadena mutada.
            archivo.write (mutado + "\n")

    # Se abre el archivo de resultados detallados en modo escritura.
    with open (RUTA_RESULTADOS_MUTACIONES, "w", encoding = "utf-8") as archivo:

        # Se registra la información de cada mutación generada.
        for numero_prueba, (original, mutado, tipo_mutacion) in enumerate (tableros_invalidos, start = 1):

            # Se registra el número de prueba, el tipo de mutación y las cadenas original y mutada.
            archivo.write (
                f"Prueba: {numero_prueba} | "
                f"Tipo: {tipo_mutacion} | "
                f"Original: {original} | "
                f"Mutado: {mutado}\n"
            )

class MutationFuzzing:
    """
    Orquestador del fuzzing basado en mutaciones para Board (String).

    Genera tableros inválidos a partir de semillas válidas, ejecuta cada
    entrada contra la implementación Java y registra los resultados.
    """

    def __init__ (self, cantidad_pruebas = 10000):

        # Se valida que la cantidad de pruebas sea un entero.
        if not isinstance (cantidad_pruebas, int) or isinstance (cantidad_pruebas, bool):
            raise TypeError ("La cantidad de pruebas debe ser un entero.")

        # Se verifica que la cantidad solicitada sea positiva.
        if cantidad_pruebas <= 0:
            raise ValueError ("La cantidad de pruebas debe ser positiva.")

        # Se establece la cantidad de pruebas a ejecutar.
        self.cantidad_pruebas = cantidad_pruebas

        # Se inicializa el runner encargado de ejecutar las pruebas Java.
        self.runner = BoardRunner ()

        # Se inicializan los contadores de resultados.
        self.pasadas = 0
        self.fallidas = 0
        self.no_resueltas = 0

        # Se inicializan las listas para almacenar entradas problemáticas.
        self.entradas_fallidas = []
        self.entradas_no_resueltas = []

    def ejecutar (self):
        """
        Ejecuta el proceso completo de mutation-based fuzzing.

        Genera las mutaciones inválidas, ejecuta cada entrada contra la
        implementación Java y registra los resultados obtenidos.
        """

        print ("Iniciando Mutation-Based Fuzzing...")
        print (f"Cantidad de pruebas: {self.cantidad_pruebas}")
        print ()

        # Se crea la carpeta de resultados si no existe.
        RUTA_RESULTADOS.mkdir (parents = True, exist_ok = True)

        # Se registra el tiempo de inicio.
        tiempo_inicio = time.time ()

        # Se cargan las semillas generadas por Grammar-Based Fuzzing.
        tableros_validos = cargar_tableros ()

        # Se verifica que se hayan cargado semillas válidas.
        if not tableros_validos:
            raise RuntimeError ("No se encontraron tableros válidos para mutar.")

        print (f"Tableros válidos cargados: {len (tableros_validos)}")
        print (f"Cantidad de mutaciones inválidas solicitadas: {self.cantidad_pruebas}")
        print ()

        # Se generan las mutaciones inválidas utilizando el mutador y el validador.
        tableros_invalidos = generar_tableros_invalidos (tableros_validos, self.cantidad_pruebas)

        # Se guardan las mutaciones generadas en los archivos de resultados.
        guardar_resultados (tableros_invalidos)

        # Se contabiliza la cantidad de mutaciones de cada tipo.
        cantidad_inserciones = sum (1 for _, _, tipo in tableros_invalidos if tipo == "insercion")
        cantidad_eliminaciones = sum (1 for _, _, tipo in tableros_invalidos if tipo == "eliminacion")
        cantidad_sustituciones = sum (1 for _, _, tipo in tableros_invalidos if tipo == "sustitucion")

        # Se informa el resumen de la generación realizada.
        print ("========== Generación de mutaciones finalizada ==========\n")
        print (f"Tableros inválidos generados: {len (tableros_invalidos)}")
        print (f"Inserciones: {cantidad_inserciones}")
        print (f"Eliminaciones: {cantidad_eliminaciones}")
        print (f"Sustituciones: {cantidad_sustituciones}")
        print ()

        # Se abre el archivo donde se registran las ejecuciones.
        with open (RUTA_RESULTADOS_EJECUCION, "w", encoding = "utf-8") as archivo:

            # Se ejecuta cada tablero mutado contra la implementación Java.
            for i, (_, entrada, tipo_mutacion) in enumerate (tableros_invalidos):

                # Se ejecuta el tablero mutado mediante el runner.
                estado, salida = self.runner.run (entrada)

                # Se registra el resultado de la prueba y su mutación.
                archivo.write (f"Prueba {i + 1} [{estado}] [{tipo_mutacion}]: {entrada}\n")

                # Se contabiliza el resultado de la ejecución.
                if estado == PASS:
                    self.pasadas += 1

                elif estado == FAIL:
                    self.fallidas += 1
                    self.entradas_fallidas.append ((entrada, salida))

                elif estado == UNRESOLVED:
                    self.no_resueltas += 1
                    self.entradas_no_resueltas.append ((entrada, salida))

                # Se muestra el progreso cada 1000 pruebas.
                if (i + 1) % 1000 == 0:
                    print (f"Pruebas ejecutadas: {i + 1}/{self.cantidad_pruebas}")

        # Se calcula el tiempo total transcurrido.
        tiempo_fin = time.time ()
        tiempo_total = tiempo_fin - tiempo_inicio

        # Se muestran y guardan los resultados obtenidos.
        self.mostrar_resultados (tiempo_total)
        self.guardar_fallos ()
        self.guardar_no_resueltas ()
        self.guardar_reporte (tiempo_total)

    def mostrar_resultados (self, tiempo_total):
        """
        Muestra un resumen de los resultados obtenidos.
        """

        # Se imprime el encabezado del resumen.
        print ("\n========== RESULTADOS DEL FUZZING ==========")

        # Se muestran las cantidades de pruebas según su resultado.
        print (f"Total de pruebas: {self.cantidad_pruebas}")
        print (f"PASS: {self.pasadas}")
        print (f"FAIL: {self.fallidas}")
        print (f"UNRESOLVED: {self.no_resueltas}")

        # Se informa el tiempo total de ejecución.
        print (f"Tiempo total: {tiempo_total:.2f} segundos.")

        # Se calcula y muestra la velocidad de ejecución si el tiempo es positivo.
        if tiempo_total > 0:
            pruebas_por_segundo = self.cantidad_pruebas / tiempo_total
            print (f"Velocidad: {pruebas_por_segundo:.2f} pruebas/segundo.")

        # Se informa si se encontraron fallos.
        if self.fallidas == 0:
            print ("No se encontraron fallos.")
        else:
            print (f"Se encontraron {self.fallidas} fallos.")

        # Se informa si hubo ejecuciones sin resolver.
        if self.no_resueltas == 0:
            print ("No hubo ejecuciones sin resolver.")
        else:
            print (f"Hubo {self.no_resueltas} ejecuciones sin resolver.")

        print ("============================================")

    def guardar_fallos (self):
        """
        Guarda las entradas que provocaron fallos.
        """

        # Se crea o sobrescribe el archivo donde se registrarán los fallos.
        with open (RUTA_FALLOS, "w", encoding = "utf-8") as archivo:
            
            # Se escribe cada entrada fallida junto con su salida correspondiente.
            for entrada, salida in self.entradas_fallidas:

                archivo.write ("Entrada:\n")
                archivo.write (entrada + "\n")

                archivo.write ("Salida:\n")
                archivo.write (salida + "\n")

                archivo.write ("-" * 50 + "\n")

        print ("\nLos fallos fueron guardados en results/failures.txt.")

    def guardar_no_resueltas (self):
        """
        Guarda las entradas cuya ejecución no pudo resolverse.
        """
    
        # Se crea o sobrescribe el archivo de ejecuciones no resueltas.
        with open (RUTA_NO_RESUELTOS, "w", encoding = "utf-8") as archivo:
                
            # Se escribe cada entrada no resuelta junto con su salida correspondiente.
            for entrada, salida in self.entradas_no_resueltas:
    
                archivo.write ("Entrada:\n")
                archivo.write (entrada + "\n")
    
                archivo.write ("Salida:\n")
                archivo.write (salida + "\n")
    
                archivo.write ("-" * 50 + "\n")
    
        print ("Las ejecuciones no resueltas fueron guardadas en results/unresolved.txt.")

    def guardar_reporte (self, tiempo_total):
        
        # Se genera un reporte con el resumen de la ejecución.
        with open (RUTA_REPORTE, "w", encoding = "utf-8") as archivo:

            archivo.write ("=============== REPORTE DE MUTATION-BASED FUZZING ===============\n\n")

            archivo.write (f"Total de pruebas: {self.cantidad_pruebas}\n")
            archivo.write (f"PASS: {self.pasadas}\n")
            archivo.write (f"FAIL: {self.fallidas}\n")
            archivo.write (f"UNRESOLVED: {self.no_resueltas}\n")

            archivo.write (f"\nTiempo total: {tiempo_total:.2f} segundos.\n")

            if tiempo_total > 0:
                velocidad = self.cantidad_pruebas / tiempo_total
                archivo.write (f"Velocidad: {velocidad:.2f} pruebas/segundo.\n")

            archivo.write ("\nConclusión:\n")

            if self.fallidas == 0 and self.no_resueltas == 0:
                archivo.write ("Todas las pruebas fueron superadas. No se detectaron fallos.\n")
            else:
                archivo.write ("Se detectaron ejecuciones problemáticas. Se deben analizar los archivos failures.txt y unresolved.txt.\n")

            archivo.write ("\n=================================================================\n") 
        
        print ("Los tableros mutados fueron guardados en results/mutated_boards.txt.")
        print ("Los resultados de las mutaciones fueron guardados en results/mutation_results.txt")
        print ("Los resultados de las ejecuciones fueron guardados en results/results.txt")
        print ("El resumen fue guardado en results/fuzzing_results.txt.")              

if __name__ == "__main__":

    # Se crea el fuzzing con 10.000 pruebas y se inicia su ejecución.
    fuzzing = MutationFuzzing (cantidad_pruebas = 10000)
    fuzzing.ejecutar ()