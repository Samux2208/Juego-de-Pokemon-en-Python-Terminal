'''Generación de encuentros salvajes en rutas para Pokémon Gen III.

Selecciona una ruta de `mundo.rutas.RUTAS`, determina la especie y el nivel
dentro del rango de la zona y construye una instancia de `PokemonSalvaje`
con su rareza y ruta de origen.
'''

import random
from modelos.pokemon import PokemonSalvaje
from mundo.rutas import RUTAS

# Pesos por defecto para asignar rareza si no se define de otra forma (75% / 20% / 5%)
_PESOS_RAREZA_DEFECTO = (75, 20, 5)


def _seleccionar_especie_y_peso(pool) -> tuple[str, float | None]:
    '''Elige una especie desde el `pool` de una ruta y devuelve `(especie, peso_opcional)`.

    Soporta:
      - Lista de strings con nombres de especie: `["Pidgey", "Rattata"]`
      - Lista de tuplas/listas `(especie, peso)` o diccionarios `{"especie": ..., "peso": ...}`

    Args:
        pool: Colección no vacía de especies configuradas para la ruta.

    Returns:
        tuple[str, float | None]: Nombre de especie elegida y peso asociado (si existe).

    Raises:
        ValueError: Si el `pool` está vacío o tiene un formato inválido.
    '''
    if not pool:
        raise ValueError("El pool de especies de la ruta está vacío.")

    elementos = list(pool)
    primer = elementos[0]

    # Caso 1: lista simple de nombres de especie (ej. ["Pidgey", "Caterpie"])
    if isinstance(primer, str):
        return random.choice(elementos), None

    # Caso 2: lista de diccionarios con clave "especie" (y opcionalmente "peso")
    if isinstance(primer, dict):
        especies = [item["especie"] for item in elementos]
        pesos = [float(item.get("peso", 1)) for item in elementos]
        elegida = random.choices(especies, weights=pesos, k=1)[0]
        peso_elegido = next(
            (float(item.get("peso", 1)) for item in elementos if item["especie"] == elegida),
            None,
        )
        return elegida, peso_elegido

    # Caso 3: lista de tuplas/listas (especie, peso)
    if isinstance(primer, (tuple, list)) and len(primer) >= 2:
        especies = [item[0] for item in elementos]
        pesos = [float(item[1]) for item in elementos]
        elegida = random.choices(especies, weights=pesos, k=1)[0]
        peso_elegido = next(
            (float(item[1]) for item in elementos if item[0] == elegida),
            None,
        )
        return elegida, peso_elegido

    raise ValueError("Formato de 'pool' no soportado en la definición de la ruta.")


def _calcular_nivel_ruta(niveles, variacion_nivel: int = 0) -> int:
    '''Calcula un nivel aleatorio aplicando el rango de la ruta y su variación.'''
    nivel_min, nivel_max = niveles[0], niveles[1]
    bajo = max(1, min(100, min(int(nivel_min), int(nivel_max))))
    alto = max(1, min(100, max(int(nivel_min), int(nivel_max))))

    nivel_base = random.randint(bajo, alto)

    # Aplica una pequeña variación de nivel si la ruta la define
    var = max(0, int(variacion_nivel or 0))
    if var > 0:
        delta = random.randint(-var, var)
        nivel_base = max(1, min(100, nivel_base + delta))

    return nivel_base


def _determinar_rareza(peso_especie: float | None) -> str:
    '''Asigna una rareza válida de `PokemonSalvaje` según el peso o ponderación Gen III.

    Si el `pool` define pesos numéricos relativos, las especies con menor peso
    tienen mayor probabilidad de clasificarse como raras o muy raras; en caso
    contrario, aplica la distribución ponderada `75%` común, `20%` raro y `5%` muy raro.

    Args:
        peso_especie: Peso numérico de la especie en el pool, o `None`.

    Returns:
        str: Una de las rarezas en `PokemonSalvaje.RAREZAS_VALIDAS`.
    '''
    rarezas = PokemonSalvaje.RAREZAS_VALIDAS

    if peso_especie is not None and peso_especie > 0:
        # Si la especie tiene peso muy bajo relativo, favorecemos rarezas más altas
        if peso_especie <= 10:
            pesos = (20, 45, 35)
        elif peso_especie <= 25:
            pesos = (50, 35, 15)
        else:
            pesos = _PESOS_RAREZA_DEFECTO
        return random.choices(rarezas, weights=pesos, k=1)[0]

    return random.choices(rarezas, weights=_PESOS_RAREZA_DEFECTO, k=1)[0]


def explorar_ruta(numero_ruta: int):
    '''Genera un `PokemonSalvaje` aleatorio a partir de la ruta indicada.

    Args:
        numero_ruta (int): Índice humano de la ruta (entre `1` y `len(RUTAS)`).

    Returns:
        PokemonSalvaje | None: Instancia del Pokémon salvaje generado, o `None`
            si `numero_ruta` es inválido o está fuera de rango.
    '''
    # Descarta booleanos porque en Python `isinstance(True, int)` es True
    if isinstance(numero_ruta, bool) or not isinstance(numero_ruta, int):
        return None

    if not 1 <= numero_ruta <= len(RUTAS):
        return None

    # Convierte el índice humano (1..N) al índice de lista (0..N-1)
    ruta = RUTAS[numero_ruta - 1]

    especie, peso_especie = _seleccionar_especie_y_peso(ruta["pool"])
    nivel = _calcular_nivel_ruta(
    ruta["niveles"],
    variacion_nivel=ruta.get("variacion_nivel", 0),
    )
    rareza = _determinar_rareza(peso_especie)

    return PokemonSalvaje(
        especie,
        nivel,
        rareza=rareza,
        ruta=ruta["nombre"],
    )