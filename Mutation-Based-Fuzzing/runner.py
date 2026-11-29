import subprocess

PASS = "PASS"               # La ejecución terminó correctamente y las verificaciones pasaron.
FAIL = "FAIL"               # La ejecución detectó un error en la implementación.
UNRESOLVED = "UNRESOLVED"   # No se pudo determinar el resultado de la ejecución.

class Runner:
    """
    Clase base para ejecutar entradas contra un programa.
    """

    def run (self, entrada):
        raise NotImplementedError ("El método run debe ser implementado.")

class BoardRunner (Runner):
    """
    Runner para ejecutar pruebas sobre Board mediante Java.
    """

    def __init__ (self, timeout = 10):
        self.timeout = timeout

    def run (self, entrada):
        """
        Ejecuta el BoardMutationTestRunner de Java con la entrada proporcionada.

        Parameters
        ----------
        entrada : str
            Representación textual del tablero mutado.

        Returns
        -------
        tuple
            Estado de la ejecución y salida del programa.
        """

        comando = ["java", "-ea", "-cp", "../target/classes", "ar.edu.unrc.game2048.BoardMutationTestRunner"]

        try:
            resultado = subprocess.run (comando, input = entrada, capture_output = True, text = True, timeout = self.timeout)

            # Se eliminan espacios y saltos de línea externos.
            salida = resultado.stdout.strip ()
            error = resultado.stderr.strip ()
            
            # Se verifica si el programa terminó correctamente (rechazó la entrada inválida).
            if resultado.returncode == 0 and resultado.stdout.strip () == "PASS":
                return PASS, salida

            # Si Java terminó con errores, la prueba falló (aceptó la entrada inválida).
            if salida.startswith (FAIL):
                return FAIL, salida

            # Cualquier otro resultado no permite determinar el comportamiento.
            return UNRESOLVED, error + salida

        except subprocess.TimeoutExpired:
            return UNRESOLVED, "La ejecución excedió el tiempo límite."

        except OSError as error:
            return UNRESOLVED, str (error)