import os
import requests
from dotenv import load_dotenv

# Carga las variables de entorno definidas en el archivo .env.
load_dotenv ()

# Configuración de acceso a OpenRouter.
API_KEY = os.getenv ("OPENROUTER_API_KEY")
MODEL = os.getenv ("OPENROUTER_MODEL")

# Endpoint de la API utilizado para generar respuestas de chat.
API_URL = "https://openrouter.ai/api/v1/chat/completions"

def consultar_llm (prompt):
    """
    Envía un prompt al modelo de lenguaje configurado en OpenRouter.

    Parameters
    ----------
    prompt : str
        Texto que se desea enviar al modelo.

    Returns
    -------
    str
        Contenido textual de la respuesta generada por el LLM.

    Raises
    ------
    ValueError
        Si no se encuentra la clave de API o el modelo configurado.
    requests.exceptions.RequestException
        Si ocurre un error durante la comunicación con OpenRouter.
    KeyError
        Si la respuesta recibida no contiene alguno de los campos esperados.
    IndexError
        Si la respuesta no contiene ninguna opción.
    """

    # Se verifica que exista la configuración necesaria.
    if not API_KEY:
        raise ValueError ("No se encontró OPENROUTER_API_KEY en el archivo .env.")

    if not MODEL:
        raise ValueError ("No se encontró OPENROUTER_MODEL en el archivo .env.")

    # Encabezados HTTP necesarios para autenticar la solicitud.
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Datos de la solicitud.
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}]
    }

    # Se envía la solicitud POST al endpoint de OpenRouter.
    response = requests.post (API_URL, headers = headers, json = payload, timeout = 60)

    # Se verifica si la solicitud fue rechazada por la API.
    if not response.ok:
        raise requests.exceptions.HTTPError (f"Error HTTP {response.status_code}: {response.text}")

    # Se convierte la respuesta JSON recibida en un diccionario.
    data = response.json ()

    # Se extrae y devuelve el contenido textual de la primera respuesta generada por el modelo.
    return data ["choices"] [0] ["message"] ["content"]