'''Consultas y fichas de Pokédex para Pokémon Gen III (Rojo Fuego / Verde Hoja).

Centraliza la lectura de la descripción oficial desde el catálogo JSON
(`DICCIONARIO_POKEMON`), la búsqueda de disponibilidad en iniciales o rutas
de Kanto (`INICIALES` y `RUTAS`) y la construcción de fichas de Pokédex.
'''

from config import INICIALES
from mundo.rutas import RUTAS
from servicios.catalogos import DICCIONARIO_POKEMON


def _extraer_especie_pool(entrada) -> str | None:
    '''Obtiene el nombre de especie desde una entrada de `ruta['pool']`.

    Soporta tanto el formato de diccionario `{"especie": ..., "peso": ...}`
    como cadenas de texto simples (`str`).

    Args:
        entrada: Elemento de `ruta["pool"]` (diccionario o cadena).

    Returns:
        str | None: Nombre de la especie sin espacios extremos, o `None` si no es válido.
    '''
    if isinstance(entrada, dict):
        especie = entrada.get("especie")
        return especie.strip() if isinstance(especie, str) and especie.strip() else None
    if isinstance(entrada, str) and entrada.strip():
        return entrada.strip()
    return None


def describir_disponibilidad(nombre: str) -> str:
    '''Devuelve un texto indicando dónde obtener o encontrar una especie en Kanto.

    Evalúa en orden:
      1. Si la especie forma parte de los iniciales (`INICIALES`).
      2. En qué rutas de `RUTAS` aparece dentro de su `pool`.
      3. Si no figura en ninguna ruta, lo reporta como evolución o caso especial.

    Args:
        nombre (str): Nombre clave de la especie Pokémon.

    Returns:
        str: Mensaje descriptivo sobre su disponibilidad en el juego.
    '''
    if not isinstance(nombre, str) or not nombre.strip():
        return "Especie no especificada."

    especie = nombre.strip()

    # 1. Comprueba si es uno de los iniciales entregados al comenzar
    iniciales = INICIALES.values() if isinstance(INICIALES, dict) else INICIALES
    if especie in iniciales:
        return "Pokémon inicial entregado al comenzar la aventura."

    # 2. Recorre las rutas y extrae la especie de cada entrada del pool
    rutas_encontradas = []
    for ruta in RUTAS:
        especies_ruta = {
            esp
            for entrada in ruta.get("pool", [])
            if (esp := _extraer_especie_pool(entrada)) is not None
        }
        if especie in especies_ruta:
            rutas_encontradas.append(ruta["nombre"])

    if rutas_encontradas:
        return "Se encuentra en: " + ", ".join(rutas_encontradas) + "."

    # 3. Si no es inicial ni aparece en ningún pool de ruta
    return "No aparece en rutas salvajes (evolución o Pokémon especial)."


def obtener_descripcion_pokemon(nombre: str) -> str:
    '''Obtiene la clave `'descripcion'` de la especie desde `DICCIONARIO_POKEMON`.

    Limpia saltos de línea o espacios múltiples para que el texto se adapte
    fácilmente a los cuadros de diálogo o notas en consola.

    Args:
        nombre (str): Nombre clave de la especie en `DICCIONARIO_POKEMON`.

    Returns:
        str: Descripción de la especie o un mensaje de respaldo si no existe.
    '''
    if not isinstance(nombre, str) or not nombre.strip():
        return "Sin descripción disponible."

    datos = DICCIONARIO_POKEMON.get(nombre.strip())
    if not isinstance(datos, dict):
        return "Especie sin registro en el catálogo de Pokédex."

    # Lee directamente la clave "descripcion" definida en cada JSON de especie
    descripcion = datos.get("descripcion")
    if isinstance(descripcion, str) and descripcion.strip():
        return " ".join(descripcion.split())

    return "Sin entrada descriptiva registrada para esta especie."


def construir_ficha_pokedex(nombre: str, datos_pokedex: dict | None = None) -> dict:
    '''Construye un diccionario con los datos de Pokédex de una especie.

    Combina la información base del catálogo JSON, la disponibilidad en Kanto
    y el estado de `'vistos'` / `'capturados'` de la partida actual.

    Args:
        nombre (str): Nombre clave de la especie Pokémon.
        datos_pokedex (dict | None): Diccionario opcional con listas `'vistos'`
            y `'capturados'` guardadas en la partida.

    Returns:
        dict: Estructura con número, tipos, descripción, disponibilidad y
            banderas de visto/capturado.
    '''
    datos = DICCIONARIO_POKEMON.get(nombre, {}) if isinstance(nombre, str) else {}
    vistos = set((datos_pokedex or {}).get("vistos", []))
    capturados = set((datos_pokedex or {}).get("capturados", []))

    return {
        "especie": nombre,
        "numero": datos.get("id"),
        "tipos": list(datos.get("tipos", [])),
        "descripcion": obtener_descripcion_pokemon(nombre),
        "disponibilidad": describir_disponibilidad(nombre),
        # Un Pokémon capturado también se considera visto en la Pokédex
        "visto": nombre in vistos or nombre in capturados,
        "capturado": nombre in capturados,
    }