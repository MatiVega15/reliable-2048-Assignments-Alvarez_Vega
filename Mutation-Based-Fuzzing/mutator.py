import random
import re
from pathlib import Path

# Caracteres que pueden introducirse durante una mutación.
CARACTERES_MUTACION = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
    "-+."
    ",[]"
)

# Ruta al archivo que contiene los tableros generados por el fuzzing basado en gramáticas.
RUTA_SEMILLAS = (
    Path(__file__).resolve ().parent.parent
    / "Grammar-Based-Fuzzing"
    / "results"
    / "generated_boards.txt"
)

def cargar_tableros (ruta_archivo = RUTA_SEMILLAS):
    """
    Lee el archivo de resultados del fuzzing gramatical y extrae
    las cadenas correspondientes a los tableros válidos.

    Cada línea del archivo tiene un formato similar al siguiente:

        Prueba 1 [PASS]: [2,0,4,0,0,8,0,0,0,0,0,0,16,0,0,0]

    Se extrae únicamente la representación del tablero, descartando
    el número de prueba y el resultado del test.

    Parameters
    ----------
    ruta_archivo : Path o str
        Ruta al archivo que contiene los tableros generados.

    Returns
    -------
    list [str]
        Lista de cadenas que representan tableros válidos.

    Raises
    ------
    FileNotFoundError
        Si el archivo especificado no existe.
    """

    tableros = []

    ruta_archivo = Path (ruta_archivo)

    # Se abre el archivo en modo lectura.
    with open (ruta_archivo, "r", encoding = "utf-8") as archivo:

        for linea in archivo:

            # Se busca una cadena encerrada entre corchetes que aparezca después de ":".
            coincidencia = re.search (r":\s*(\[.*\])", linea)

            if coincidencia:
                tablero = coincidencia.group (1)

                # Se agrega el tablero extraído a la lista de semillas.
                tableros.append (tablero)

    return tableros

def insertar_caracter (tablero):
    """
    Inserta un carácter aleatorio en una posición aleatoria de la
    cadena que representa el tablero.

    La posición puede encontrarse entre los caracteres existentes
    o al principio o al final de la cadena.

    Parameters
    ----------
    tablero : str
        Representación textual del tablero original.

    Returns
    -------
    str
        Tablero resultante de la inserción.
    """

    # Se selecciona un carácter aleatorio del conjunto disponible.
    caracter = random.choice (CARACTERES_MUTACION)

    # Se selecciona una posición donde insertar el carácter.
    posicion = random.randint (0, len (tablero))

    # Se construye la nueva cadena.
    tablero_mutado = tablero [:posicion] + caracter + tablero [posicion:]

    return tablero_mutado

def eliminar_caracter (tablero):
    """
    Elimina un carácter aleatorio de la cadena que representa el tablero.

    Parameters
    ----------
    tablero : str
        Representación textual del tablero original.

    Returns
    -------
    str
        Tablero resultante de la eliminación.
    """

    # Si la cadena está vacía, no hay caracteres para eliminar.
    if not tablero:
        return tablero

    # Se selecciona una posición aleatoria dentro de la cadena.
    posicion = random.randint (0, len (tablero) - 1)

    # Se construye la nueva cadena.
    tablero_mutado = tablero [:posicion] + tablero [posicion + 1:]

    return tablero_mutado

def sustituir_caracter (tablero):
    """
    Reemplaza un carácter aleatorio de la cadena por otro carácter
    seleccionado aleatoriamente.

    El carácter nuevo será diferente del carácter original para
    garantizar que la cadena efectivamente cambie.

    Parameters
    ----------
    tablero : str
        Representación textual del tablero original.

    Returns
    -------
    str
        Tablero resultante de la sustitución.
    """

    # Si la cadena está vacía, no hay caracteres para sustituir.
    if not tablero:
        return tablero

    # Se selecciona la posición del carácter a modificar.
    posicion = random.randint (0, len (tablero) - 1)

    # Se obtiene el carácter original.
    caracter_original = tablero [posicion]

    # Se construye una lista de caracteres excluyendo el original.
    caracteres_disponibles = [caracter for caracter in CARACTERES_MUTACION if caracter != caracter_original]

    # Se selecciona el nuevo carácter aleatoriamente.
    caracter_nuevo = random.choice (caracteres_disponibles)

    # Se construye la nueva cadena.
    tablero_mutado = (tablero [:posicion] + caracter_nuevo + tablero [posicion + 1:])

    return tablero_mutado

def mutar_tablero (tablero):
    """
    Aplica una mutación aleatoria sobre un tablero.

    Las tres operaciones posibles tienen la misma
    probabilidad de ser seleccionadas.

    Parameters
    ----------
    tablero : str
        Representación textual del tablero original.

    Returns
    -------
    tuple [str, str]
        Una tupla con la cadena resultante de la mutación
        y el nombre de la operación aplicada.
    """

    # Se definen las operaciones de mutación disponibles.
    operaciones = [
        ("insercion", insertar_caracter),
        ("eliminacion", eliminar_caracter),
        ("sustitucion", sustituir_caracter),
    ]

    # Se selecciona una operación aleatoriamente.
    nombre_operacion, funcion_mutacion = random.choice (operaciones)

    # Se aplica la operación seleccionada al tablero.
    tablero_mutado = funcion_mutacion (tablero)

    return tablero_mutado, nombre_operacion

def generar_mutacion (tableros_validos):
    """
    Selecciona aleatoriamente un tablero válido y le aplica
    una mutación.

    Parameters
    ----------
    tableros_validos : list ([str])
        Lista de tableros válidos utilizados como semillas.

    Returns
    -------
    tuple [str, str, str]
        Una tupla con el tablero original seleccionado, el
        tablero mutado y el tipo de mutación aplicado.

    Raises
    ------
    ValueError
        Si la lista de tableros válidos está vacía.
    """

    # Se verifica que existan semillas para realizar la mutación.
    if not tableros_validos:
        raise ValueError ("No hay tableros válidos disponibles para mutar.")

    # Se selecciona una semilla aleatoriamente.
    tablero_original = random.choice (tableros_validos)

    # Se aplica una mutación a la semilla seleccionada.
    tablero_mutado, tipo_mutacion = mutar_tablero (tablero_original)

    return tablero_original, tablero_mutado, tipo_mutacion