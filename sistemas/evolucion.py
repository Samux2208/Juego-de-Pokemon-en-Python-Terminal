'''Mecánica de evolución por nivel para Pokémon Gen III (Rojo Fuego / Verde Hoja).

Gestiona el cambio de especie, actualización de estadísticas/movimientos,
ajuste de PS actuales y comprobación de evoluciones simples o encadenadas
a partir de `EVOLUCIONES_NIVEL`.
'''

from datos.tipos_evoluciones import EVOLUCIONES_NIVEL
from servicios.catalogos import DICCIONARIO_POKEMON
from sistemas.estadisticas import generar_movimientos


def evolucionar_pokemon(pokemon, nueva_especie: str) -> str:
    '''Evoluciona un Pokémon a `nueva_especie`, ajusta PS y actualiza ataques.

    Args:
        pokemon: Instancia del Pokémon que va a evolucionar.
        nueva_especie: Nombre clave de la especie destino en `DICCIONARIO_POKEMON`.

    Returns:
        str: Mensaje narrativo confirmando la evolución.

    Raises:
        ValueError: Si `nueva_especie` no existe en `DICCIONARIO_POKEMON`.
    '''
    if nueva_especie not in DICCIONARIO_POKEMON:
        raise ValueError(f"Especie de evolución desconocida: {nueva_especie}")

    # Conserva el nombre visible previo (respeta apodos si los tuviera) y los PS máximos
    nombre_anterior = pokemon.nombre_visible
    salud_anterior = pokemon.salud_maxima
    pp_previos = {mov.nombre: mov.pp for mov in getattr(pokemon, "movimientos", [])}

    # Actualiza especie, tipos y estadísticas mediante el método encapsulado de Pokemon
    pokemon.cambiar_especie(nueva_especie)

    # Regenera movimientos para la nueva especie y conserva PP de ataques ya conocidos
    nuevos_movimientos = generar_movimientos(nueva_especie, pokemon.nivel)
    for mov in nuevos_movimientos:
        if mov.nombre in pp_previos:
            mov.pp = min(mov.pp_max, pp_previos[mov.nombre])
    pokemon.movimientos = nuevos_movimientos

    # Traslada la ganancia de PS máximos a la salud actual sin exceder el tope
    ganancia_ps = pokemon.salud_maxima - salud_anterior
    pokemon.salud_actual = min(
        pokemon.salud_maxima,
        max(0, pokemon.salud_actual + ganancia_ps),
    )

    return f"✨ ¡{nombre_anterior} evolucionó a {nueva_especie}!"


def verificar_evolucion_nivel(pokemon) -> list[str]:
    '''Comprueba si el Pokémon cumple el nivel para evolucionar (incluye cadenas).

    Evalúa `EVOLUCIONES_NIVEL` de forma iterativa para admitir evoluciones en
    cadena (por ejemplo, cuando un Pokémon sube varios niveles de golpe).

    Args:
        pokemon: Instancia del Pokémon a evaluar tras subir de nivel.

    Returns:
        list[str]: Lista de mensajes de evolución ocurridos (vacía si no evoluciona).
    '''
    eventos: list[str] = []

    if pokemon is None:
        return eventos

    # Consulta la evolución configurada para la especie actual: (nivel_minimo, especie_objetivo)
    evolucion = EVOLUCIONES_NIVEL.get(pokemon.especie)
    while evolucion and pokemon.nivel >= evolucion[0]:
        nivel_req, especie_destino = evolucion[0], evolucion[1]
        if pokemon.nivel < nivel_req:
            break
        eventos.append(evolucionar_pokemon(pokemon, especie_destino))
        # Revisa si la nueva especie también evoluciona al nivel actual
        evolucion = EVOLUCIONES_NIVEL.get(pokemon.especie)

    return eventos