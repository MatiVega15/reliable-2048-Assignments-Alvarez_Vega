from pathlib import Path

# Directorio donde se encuentra este módulo.
DIRECTORIO_MODULO = Path (__file__).resolve ().parent

# Directorio raíz de la actividad.
DIRECTORIO_ACTIVIDAD = DIRECTORIO_MODULO.parent

# Directorio que contiene los archivos fuente Java.
DIRECTORIO_SRC = DIRECTORIO_ACTIVIDAD / "src"

def leer_archivo_java (ruta_archivo):
    """
    Lee el contenido de un archivo fuente Java.

    Si se proporciona una ruta relativa, esta se interpreta
    respecto del directorio src del proyecto.

    Si se proporciona una ruta absoluta, se utiliza directamente.

    Parameters
    ----------
    ruta_archivo : str
        Ruta relativa o absoluta del archivo Java que se desea leer.

    Returns
    -------
    str
        Contenido textual del archivo Java.

    Raises
    ------
    ValueError
        Si la ruta no corresponde a un archivo con extensión .java.
    FileNotFoundError
        Si el archivo indicado no existe.
    IsADirectoryError
        Si la ruta corresponde a un directorio y no a un archivo.
    OSError
        Si ocurre un error durante la lectura del archivo.
    """

    # Se construye el objeto Path a partir de la ruta recibida.
    ruta = Path (ruta_archivo)

    # Si la ruta es relativa, se interpreta desde el directorio src.
    if not ruta.is_absolute ():
        ruta = DIRECTORIO_SRC / ruta

    # Se verifica que la ruta corresponda a un archivo Java.
    if ruta.suffix.lower () != ".java":
        raise ValueError ("El archivo indicado debe tener extensión .java.")

    # Se comprueba que el archivo exista.
    if not ruta.exists ():
        raise FileNotFoundError (f"No se encontró el archivo Java: {ruta}")

    # Se comprueba que la ruta no corresponda a un directorio.
    if not ruta.is_file ():
        raise IsADirectoryError (f"La ruta indicada no corresponde a un archivo: {ruta}")

    # Se lee el contenido usando UTF-8 como codificación.
    return ruta.read_text (encoding = "utf-8")