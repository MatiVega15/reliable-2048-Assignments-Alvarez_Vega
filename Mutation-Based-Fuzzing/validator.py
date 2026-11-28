import re

# Cantidad de celdas que debe contener un tablero.
CANTIDAD_CELDAS = 16

# Límites de los valores representables por un entero de Java.
MIN_INT = -2147483648
MAX_INT = 2147483647

def es_entero_valido (token):
    """
    Verifica si una cadena representa un entero válido de Java.

    El formato aceptado corresponde al utilizado por Integer.parseInt:
    puede contener un signo positivo o negativo opcional, seguido de
    uno o más dígitos decimales.

    Además, el valor representado debe encontrarse dentro del rango
    permitido para un entero de 32 bits con signo.

    Parameters
    ----------
    token : str
        Cadena que representa el valor de una celda.

    Returns
    -------
    bool
        True si la cadena representa un entero válido de Java,
        False en caso contrario.
    """

    # Se eliminan los espacios en blanco al principio y al final.
    token = token.strip ()

    # Se verifica que el token tenga un formato de entero válido.
    if not re.fullmatch (r"[+-]?[0-9]+", token):
        return False

    # Se convierte el token a un entero para verificar su rango.
    valor = int (token)

    # Se verifica que el valor pueda representarse como un int en Java.
    return MIN_INT <= valor <= MAX_INT

def es_potencia_de_dos (valor):
    """
    Verifica si un valor positivo es una potencia de dos.

    Se utiliza una operación bitwise para determinar si el número
    contiene un único bit encendido en su representación binaria.
    
    Parameters
    ----------
    valor : int
        Valor que se desea verificar.

    Returns
    -------
    bool
        True si el valor es una potencia de dos positiva,
        False en caso contrario.
    """

    return valor > 0 and (valor & (valor - 1)) == 0

def es_valor_celda_valido (token):
    """
    Verifica si un token representa un valor permitido para una celda.

    Una celda puede estar vacía, representada por el valor 0, o contener
    una potencia de dos positiva.

    Parameters
    ----------
    token : str
        Cadena que representa el valor de una celda.

    Returns
    -------
    bool
        True si el valor es válido para una celda,
        False en caso contrario.
    """

    # Primero se verifica que el token represente un entero válido.
    if not es_entero_valido (token):
        return False

    # Se convierte el token a un entero.
    valor = int (token.strip ())

    # Las celdas vacías se representan mediante el valor cero.
    if valor == 0:
        return True

    # Los valores restantes deben ser potencias de dos positivas.
    return es_potencia_de_dos (valor)

def es_tablero_valido (tablero):
    """
    Verifica si una cadena representa un tablero válido de 2048.

    Se comprueba que la cadena tenga el formato esperado por el
    constructor Board (String):

        - La cadena no debe ser nula.
        - Debe comenzar con '[' y terminar con ']'.
        - Debe contener exactamente 16 valores separados por comas.
        - Cada valor debe representar un entero válido de Java.
        - Cada valor debe ser 0 o una potencia de dos positiva.

    Parameters
    ----------
    tablero : str
        Cadena que representa el tablero que se desea validar.

    Returns
    -------
    bool
        True si el tablero es válido, False en caso contrario.
    """

    # Se verifica que la cadena no sea nula.
    if tablero is None:
        return False

    # Se eliminan los espacios en blanco al principio y al final.
    tablero = tablero.strip ()

    # Se verifica que la cadena tenga los delimitadores esperados.
    if not tablero.startswith ("[") or not tablero.endswith ("]"):
        return False

    # Se extrae el contenido delimitado por los corchetes.
    contenido = tablero [1:-1]

    # Se separan los valores utilizando la coma como delimitador.
    valores = contenido.split (",")

    # Se verifica que el tablero contenga exactamente 16 celdas.
    if len (valores) != CANTIDAD_CELDAS:
        return False

    # Se verifica que todos los valores corresponden a celdas válidas.
    for valor in valores:
        if not es_valor_celda_valido (valor):
            return False

    return True