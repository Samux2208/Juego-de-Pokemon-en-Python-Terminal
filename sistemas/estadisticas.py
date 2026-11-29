'''Cálculos de estadísticas, naturalezas, efectividad y movimientos (Gen III).

Reúne las fórmulas y tablas de Tercera Generación (Rojo Fuego / Verde Hoja)
utilizadas por los modelos y sistemas de combate:
  - Las 25 naturalezas oficiales y selección aleatoria.
  - Multiplicadores por etapas de combate (-6 a +6) y efectividad de tipos.
  - Curva de experiencia por nivel, cálculo de PS/estadísticas y learnset.
'''

import copy
import random
from datos.tipos_evoluciones import CLAVES_STATS, TABLA_TIPOS
from servicios.catalogos import DICCIONARIO_MOVIMIENTOS, DICCIONARIO_POKEMON

# 25 naturalezas oficiales de Gen III: (estadistica_sube_10%, estadistica_baja_10%)
NATURALEZAS = {
    "Fuerte": (None, None),
    "Osada": ("defensa", "ataque"),
    "Modesta": ("atq_esp", "ataque"),
    "Serena": ("def_esp", "ataque"),
    "Miedosa": ("velocidad", "ataque"),
    "Huraña": ("ataque", "defensa"),
    "Dócil": (None, None),
    "Afable": ("atq_esp", "defensa"),
    "Amable": ("def_esp", "defensa"),
    "Activa": ("velocidad", "defensa"),
    "Firme": ("ataque", "atq_esp"),
    "Agitada": ("defensa", "atq_esp"),
    "Tímida": (None, None),
    "Cauta": ("def_esp", "atq_esp"),
    "Alegre": ("velocidad", "atq_esp"),
    "Pícara": ("ataque", "def_esp"),
    "Floja": ("defensa", "def_esp"),
    "Alocada": ("atq_esp", "def_esp"),
    "Rara": (None, None),
    "Ingenua": ("velocidad", "def_esp"),
    "Audaz": ("ataque", "velocidad"),
    "Plácida": ("defensa", "velocidad"),
    "Mansa": ("atq_esp", "velocidad"),
    "Grosera": ("def_esp", "velocidad"),
    "Seria": (None, None),
}


def naturaleza_aleatoria() -> str:
    '''Selecciona aleatoriamente una de las 25 naturalezas de Tercera Generación.

    Returns:
        str: Nombre de una naturaleza válida en `NATURALEZAS`.
    '''
    return random.choice(list(NATURALEZAS.keys()))


def multiplicador_etapa(etapa: int, es_precision_evasion: bool = False) -> float:
    '''Calcula el multiplicador oficial por etapas de combate (-6 a +6).

    En Gen III, las estadísticas normales usan base `2` mientras que precisión
    y evasión usan base `3`.

    Args:
        etapa: Nivel de modificación en combate (se acota automáticamente a `[-6, 6]`).
        es_precision_evasion: `True` si el cálculo corresponde a precisión o evasión;
            `False` para estadísticas estándar.

    Returns:
        float: Multiplicador resultante para aplicar sobre la estadística base.
    '''
    if isinstance(etapa, bool) or not isinstance(etapa, int):
        etapa = 0

    # Limita las etapas al rango oficial [-6, +6] de batalla
    etapa = max(-6, min(6, etapa))
    base = 3 if es_precision_evasion else 2

    if etapa >= 0:
        return (base + etapa) / base
    return base / (base + abs(etapa))


def efectividad_tipos(tipo_movimiento: str, tipos_defensor) -> float:
    '''Calcula el multiplicador elemental total de un movimiento contra el defensor.

    Multiplica la efectividad frente a cada tipo del defensor (soporta uno o dos
    tipos, devolviendo `0.0` si cualquiera de ellos es inmune).

    Args:
        tipo_movimiento: Tipo elemental del movimiento atacante (ej. `"fuego"`).
        tipos_defensor: Iterable con uno o dos tipos del Pokémon defensor.

    Returns:
        float: Multiplicador acumulado (ej. `0.0`, `0.25`, `0.5`, `1.0`, `2.0`, `4.0`).
    '''
    mult_total = 1.0
    mapa_ataque = TABLA_TIPOS.get(tipo_movimiento, {})

    for tipo_def in tipos_defensor:
        # Si no hay entrada explícita en la tabla, el enfrentamiento es neutro (1.0)
        mult_total *= mapa_ataque.get(tipo_def, 1.0)

    return mult_total


def exp_para_nivel(nivel: int) -> int:
    '''Calcula la experiencia acumulada requerida para alcanzar un nivel dado.

    Args:
        nivel: Nivel objetivo (entero >= 1).

    Returns:
        int: Puntos de experiencia acumulada necesarios para ese nivel.
    '''
    if isinstance(nivel, bool) or not isinstance(nivel, int):
        nivel = 1
    nivel_valido = max(1, min(100, nivel))
    return int((nivel_valido ** 3) * 0.8)


def calcular_estadisticas(
    base: dict,
    nivel: int,
    naturaleza: str = "Fuerte",
    ivs: dict | None = None,
    evs: dict | None = None,
) -> dict:
    '''Calcula PS y estadísticas de combate bajo la fórmula oficial de Gen III.

    Aplica los valores base de la especie, IVs (0–31), EVs (0–255) y el
    modificador de naturaleza (`+10 %` / `-10 %`) en las estadísticas no-PS.

    Args:
        base: Diccionario con los stats base de la especie (`CLAVES_STATS`).
        nivel: Nivel actual del Pokémon (`1` a `100`).
        naturaleza: Nombre de la naturaleza (por defecto `"Fuerte"`).
        ivs: Diccionario opcional de IVs por estadística (por defecto `15` en cada una).
        evs: Diccionario opcional de EVs por estadística (por defecto `0` en cada una).

    Returns:
        dict: Diccionario con las estadísticas calculadas para el nivel indicado.
    '''
    if isinstance(nivel, bool) or not isinstance(nivel, int):
        nivel = 1
    nivel_valido = max(1, min(100, nivel))

    # Se crean nuevos diccionarios si no se pasan para evitar mutaciones compartidas
    ivs_efectivos = {k: 15 for k in CLAVES_STATS}
    if isinstance(ivs, dict):
        for k in CLAVES_STATS:
            if k in ivs and not isinstance(ivs[k], bool) and isinstance(ivs[k], int):
                ivs_efectivos[k] = max(0, min(31, ivs[k]))

    evs_efectivos = {k: 0 for k in CLAVES_STATS}
    if isinstance(evs, dict):
        for k in CLAVES_STATS:
            if k in evs and not isinstance(evs[k], bool) and isinstance(evs[k], int):
                evs_efectivos[k] = max(0, min(255, evs[k]))

    sube, baja = NATURALEZAS.get(naturaleza, (None, None))
    stats: dict[str, int] = {}

    for clave in CLAVES_STATS:
        if clave == "vida":
            # Fórmula oficial de PS (HP) en Tercera Generación
            stats["vida"] = (
                (
                    (
                        2 * base["vida"]
                        + ivs_efectivos["vida"]
                        + (evs_efectivos["vida"] // 4)
                    )
                    * nivel_valido
                )
                // 100
            ) + nivel_valido + 10
        else:
            # Fórmula oficial de estadísticas estándar + modificador de naturaleza
            val = (
                (
                    (
                        2 * base[clave]
                        + ivs_efectivos[clave]
                        + (evs_efectivos[clave] // 4)
                    )
                    * nivel_valido
                )
                // 100
            ) + 5
            if clave == sube:
                val = int(val * 1.1)
            elif clave == baja:
                val = int(val * 0.9)
            stats[clave] = max(1, val)

    return stats


def generar_movimientos(especie: str, nivel: int) -> list:
    '''Genera hasta 4 instancias de `Movimiento` aprendidas hasta el nivel actual.

    Consulta el `learnset` por nivel de la especie en `DICCIONARIO_POKEMON`
    (o usa `movimientos` como respaldo) y devuelve copias independientes para
    que los PP de cada instancia no afecten al catálogo global.

    Args:
        especie: Nombre clave de la especie en `DICCIONARIO_POKEMON`.
        nivel: Nivel actual del Pokémon (`1` a `100`).

    Returns:
        list: Lista de hasta 4 objetos `Movimiento` listos para usar en combate.
    '''
    if isinstance(nivel, bool) or not isinstance(nivel, int):
        nivel = 1
    nivel_valido = max(1, min(100, nivel))

    datos = DICCIONARIO_POKEMON[especie]
    movimientos_por_nivel = datos.get("learnset", [])

    if movimientos_por_nivel:
        # Filtra movimientos desbloqueados hasta `nivel_valido` que existan en el catálogo
        aprendidos = [
            item["movimiento"]
            for item in movimientos_por_nivel
            if item.get("nivel", 1) <= nivel_valido
            and item.get("movimiento") in DICCIONARIO_MOVIMIENTOS
        ]
        unicos = list(dict.fromkeys(aprendidos))

        # Si aún no alcanza ningún movimiento por nivel, toma el primero disponible del learnset
        if not unicos:
            for item in movimientos_por_nivel:
                mov_nombre = item.get("movimiento")
                if mov_nombre in DICCIONARIO_MOVIMIENTOS:
                    unicos = [mov_nombre]
                    break

        ultimos_cuatro_nombres = unicos[-4:]
    else:
        # Respaldo cuando la especie solo define una lista plana de movimientos
        lista_completa = [
            m for m in datos.get("movimientos", []) if m in DICCIONARIO_MOVIMIENTOS
        ]
        cantidad_visible = max(1, 2 + nivel_valido // 7)
        ultimos_cuatro_nombres = lista_completa[:cantidad_visible][-4:]

    # Se usa copy.copy para que cada Pokémon tenga su propio contador de PP
    return [
        copy.copy(DICCIONARIO_MOVIMIENTOS[nombre])
        for nombre in ultimos_cuatro_nombres
    ]