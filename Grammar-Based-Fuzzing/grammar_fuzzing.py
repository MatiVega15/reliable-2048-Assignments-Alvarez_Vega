import time
import os

from grammar import GRAMATICA
from grammar_fuzzer import GrammarFuzzer
from runner import BoardRunner, PASS, FAIL, UNRESOLVED

class GrammarFuzzing:
    """
    Orquestador del fuzzing basado en gramáticas para Board (String).

    Genera tableros aleatorios utilizando una gramática, ejecuta cada
    entrada contra la implementación de Java y registra los resultados.
    """

    def __init__ (self, cantidad_pruebas = 10000):

        # Se valida que la cantidad de pruebas sea un entero positivo.
        if not isinstance (cantidad_pruebas, int) or isinstance (cantidad_pruebas, bool):
            raise TypeError ("La cantidad de pruebas debe ser un entero.")

        if cantidad_pruebas <= 0:
            raise ValueError ("La cantidad de pruebas debe ser positiva.")
        
        # Se establece la cantidad de pruebas a ejecutar.
        self.cantidad_pruebas = cantidad_pruebas

        # Se inicializan el generador de tableros y el runner.
        self.fuzzer = GrammarFuzzer (GRAMATICA)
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
        Ejecuta la cantidad configurada de pruebas de fuzzing.
        """

        print ("Iniciando Grammar-Based Fuzzing...")
        print (f"Cantidad de pruebas: {self.cantidad_pruebas}")
        print ()

        # Se crea la carpeta de resultados si no existe.
        os.makedirs ("results", exist_ok = True)

        # Se registra el tiempo de inicio.
        tiempo_inicio = time.time ()

        # Se crea el archivo para registrar los tableros generados.
        with open ("results/generated_boards.txt", "w", encoding = "utf-8") as archivo:

            for i in range (self.cantidad_pruebas):

                # Se genera un tablero aleatorio a partir de la gramática.
                entrada = self.fuzzer.fuzz ()

                # Se ejecuta el tablero contra la implementación Java.
                estado, salida = self.runner.run (entrada)

                # Se registra la entrada generada y su resultado.
                archivo.write (f"Prueba {i + 1} [{estado}]: {entrada}\n")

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
        with open ("results/failures.txt", "w", encoding = "utf-8") as archivo:
            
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
        with open ("results/unresolved.txt", "w", encoding = "utf-8") as archivo:
                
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
        with open ("results/fuzzing_results.txt", "w", encoding = "utf-8") as archivo:

            archivo.write ("=============== REPORTE DE GRAMMAR-BASED FUZZING ===============\n\n")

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

            archivo.write ("\n================================================================\n") 
        
        print ("Los tableros generados fueron guardados en results/generated_boards.txt.")
        print ("El resumen fue guardado en results/fuzzing_results.txt.")              

if __name__ == "__main__":

    # Se crea el fuzzing con 10.000 pruebas y se inicia su ejecución.
    fuzzing = GrammarFuzzing (cantidad_pruebas = 10000)
    fuzzing.ejecutar ()