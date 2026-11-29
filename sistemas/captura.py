'''Mecánica de captura de Pokémon salvajes para Pokémon Gen III.

Calcula la probabilidad oficial de Tercera Generación (Rojo Fuego / Verde Hoja),
construye la instancia de `PokemonAtrapado` y actualiza el `Equipo` (activo o PC)
delegando la presentación y entradas de usuario a `interfaz.captura_ui`.
'''

import copy
import random
from interfaz.captura_ui import (
    elegir_accion_equipo_lleno,
    mostrar_animacion_agitamientos,
    mostrar_resumen_captura,
    solicitar_apodo,
)
from modelos.pokemon import PokemonAtrapado
from servicios.catalogos import DICCIONARIO_POKEMON

# Multiplicadores oficiales de estado alterado en Gen III para el valor 'a'
_BONUS_ESTADO_CAPTURA = {
    "sleep": 1.5,
    "freeze": 1.5,
    "paralysis": 1.25,
    "burn": 1.25,
    "poison": 1.25,
}


def _gestionar_captura(
    salvaje,
    equipo,
    mochila,
    bonus_ball: float = 1.0,
    nombre_entrenador: str = "Entrenador",
) -> bool:
    '''Gestiona un intento de captura contra un Pokémon salvaje con reglas Gen III.

    Args:
        salvaje: Instancia de `PokemonSalvaje` objetivo de la captura.
        equipo: Instancia de `Equipo` del jugador.
        mochila: Instancia de `Mochila` del jugador.
        bonus_ball: Multiplicador de la Poké Ball utilizada (por defecto `1.0`).
        nombre_entrenador: Nombre del entrenador que captura al Pokémon.

    Returns:
        bool: `True` si el Pokémon fue capturado; `False` si se liberó.
    '''
    ratio_especie = DICCIONARIO_POKEMON[salvaje.especie]["ratio_captura"]
    ps_max = max(1, salvaje.salud_maxima)
    ps_act = max(1, salvaje.salud_actual)

    estado = getattr(salvaje, "estado_alterado", None)
    bonus_estado = _BONUS_ESTADO_CAPTURA.get(estado, 1.0)

    # Fórmula oficial de Gen III para el valor modificado 'a'
    a = int(
        (((3 * ps_max - 2 * ps_act) * ratio_especie * bonus_ball) / (3 * ps_max))
        * bonus_estado
    )
    a = max(1, a)

    if a >= 255:
        agitamientos = 4
    else:
        b = int(1048560 / ((16711680 / a) ** 0.25))
        agitamientos = 0
        for _ in range(4):
            if random.randint(0, 65535) < b:
                agitamientos += 1
            else:
                break

    nombre_pkmn = getattr(salvaje, "nombre_visible", salvaje.especie)
    mostrar_animacion_agitamientos(nombre_pkmn, agitamientos)

    if agitamientos < 4:
        return False

    apodo = solicitar_apodo(salvaje.especie)

    # Conserva la naturaleza original del salvaje para mantener sus estadísticas Gen III
    capturado = PokemonAtrapado(
        salvaje.especie,
        salvaje.nivel,
        naturaleza=getattr(salvaje, "naturaleza", None),
        entrenador=nombre_entrenador,
        apodo=apodo,
        ruta=getattr(salvaje, "ruta", None),
    )
    capturado.salud_actual = salvaje.salud_actual
    capturado.exp_actual = salvaje.exp_actual
    capturado.estado_alterado = getattr(salvaje, "estado_alterado", None)
    capturado.turnos_estado = getattr(salvaje, "turnos_estado", 0)
    if getattr(salvaje, "movimientos", None):
        capturado.movimientos = copy.deepcopy(salvaje.movimientos)

    if equipo.agregar(capturado):
        mostrar_resumen_captura(capturado, "Equipo activo")
        return True

    while True:
        accion, indice = elegir_accion_equipo_lleno(equipo, capturado)
        if accion == "pc":
            equipo.almacenar_en_pc(capturado)
            mostrar_resumen_captura(capturado, "Sistema de Almacenamiento (PC de Bill)")
            return True
        if accion == "reemplazar" and indice is not None:
            reemplazado = equipo.pokemon[indice]
            if equipo.reemplazar(indice, capturado):
                mostrar_resumen_captura(
                    capturado,
                    f"Equipo (posición #{indice + 1}; {reemplazado.nombre_visible} pasó al PC)",
                )
                return True