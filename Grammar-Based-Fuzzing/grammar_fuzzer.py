import random
import re

from grammar import GRAMATICA

class GrammarFuzzer:
    """
    Fuzzer basado en gramáticas.

    Genera entradas seleccionando aleatoriamente producciones de una
    gramática y expandiendo sus símbolos no terminales hasta obtener
    una cadena completamente generada.

    Attributes
    ----------
    gramatica : dict
        Gramática utilizada para generar las entradas.
    simbolo_inicial : str
        Símbolo desde el cual comienza la generación.
    """

    def __init__ (self, gramatica, simbolo_inicial = "<tablero>"):
        """
        Inicializa el fuzzer con una gramática y un símbolo inicial.

        Parameters
        ----------
        gramatica : dict
            Diccionario que contiene los símbolos y sus producciones.
        simbolo_inicial : str
            Símbolo inicial de la gramática.

        Raises
        ------
        ValueError
            Si la gramática es nula, está vacía, el símbolo inicial
            no está definido o algún símbolo no tiene producciones.
        """

        # Se verifica que la gramática no sea nula ni esté vacía.
        if not gramatica:
            raise ValueError ("La gramática no puede ser nula ni estar vacía.")

        # Se verifica que el símbolo inicial exista en la gramática.
        if simbolo_inicial not in gramatica:
            raise ValueError ("El símbolo inicial no está definido en la gramática.")

        # Se verifica que todos los símbolos tengan producciones.
        for simbolo, producciones in gramatica.items ():
            if not producciones:
                raise ValueError (f"El símbolo {simbolo} no tiene producciones.")

        self.gramatica = gramatica
        self.simbolo_inicial = simbolo_inicial

    def fuzz (self):
        """
        Genera una entrada a partir del símbolo inicial.

        Se selecciona aleatoriamente un símbolo no terminal y una de sus
        producciones, reemplazándolo en la entrada. El proceso se repite
        hasta que no quedan símbolos no terminales pendientes de expandir.

        Returns
        -------
        str
            Cadena generada a partir de la gramática.
        """

        entrada = self.simbolo_inicial

        # Se buscan los símbolos no terminales presentes en la entrada.
        no_terminales = re.findall (r"<[^<>]+>", entrada)

        # Se continúa mientras existan símbolos pendientes de expandir.
        while no_terminales:

            # Se selecciona aleatoriamente un símbolo no terminal.
            simbolo = random.choice (no_terminales)

            # Se selecciona aleatoriamente una producción del símbolo.
            produccion = random.choice (self.gramatica [simbolo])

            # Se reemplaza el símbolo por la producción seleccionada.
            entrada = entrada.replace (simbolo, produccion, 1)

            # Se actualizan los símbolos no terminales de la entrada.
            no_terminales = re.findall (r"<[^<>]+>", entrada)

        return entrada