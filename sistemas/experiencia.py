'''Gestión de experiencia, subidas de nivel y aprendizaje de ataques (Gen III).

Coordina el cálculo de puntos de experiencia al derrotar un rival, la progresión
de niveles hasta `NIVEL_MAXIMO`, el ajuste de PS/estadísticas, la evolución
delegada a `sistemas.evolucion` y la actualización de movimientos.
'''

from config import NIVEL_MAXIMO
from servicios.catalogos import DICCIONARIO_POKEMON
from sistemas.estadisticas import exp_para_nivel, generar_movimientos
from sistemas.evolucion import verificar_evolucion_nivel


def calcular_exp_ganada(rival, es_entrenador: bool = False) -> int:
    '''Calcula los puntos de experiencia ganados al debilitar a un rival.

    Aplica la fórmula base de Tercera Generación (`exp_base * nivel / 7`) y,
    cuando se trata de un entrenador en Rojo Fuego / Verde Hoja, aplica el
    multiplicador oficial de `1.5x`.

    Args:
        rival: Instancia del Pokémon derrotado.
        es_entrenador: `True` si el rival pertenece a un entrenador NPC;
            `False` si es un encuentro salvaje (por defecto `False`).

    Returns:
        int: Puntos de experiencia a otorgar (mínimo `1`).
    '''
    exp_base = DICCIONARIO_POKEMON[rival.especie]["exp_base"]
    multiplicador = 1.5 if es_entrenador else 1.0
    exp_total = int((exp_base * rival.nivel * multiplicador) / 7)
    return max(1, exp_total)


def comprobar_subida_nivel(pokemon) -> list[str]:
    '''Comprueba si la EXP acumulada permite subir de nivel y devuelve los eventos.

    Procesa subidas de nivel consecutivas hasta `NIVEL_MAXIMO`, actualiza la meta
    de experiencia para el siguiente nivel, recalcula estadísticas, verifica
    posibles evoluciones y notifica movimientos recién aprendidos.

    Args:
        pokemon: Instancia del Pokémon aliado que recibe la experiencia.

    Returns:
        list[str]: Lista de mensajes narrativos de nivel, estadísticas,
            evolución y nuevos movimientos.
    '''
    eventos: list[str] = []
    subio = False

    # Avanza nivel por nivel mientras alcance la EXP requerida y no supere el tope
    while (
        pokemon.exp_actual >= pokemon.exp_siguiente_nivel
        and pokemon.nivel < NIVEL_MAXIMO
    ):
        pokemon.nivel += 1
        subio = True
        siguiente_nivel = min(NIVEL_MAXIMO, pokemon.nivel + 1)
        pokemon.actualizar_exp_siguiente_nivel(exp_para_nivel(siguiente_nivel))
        eventos.append(f"🎉 ¡{pokemon.nombre_visible} subió al Nivel {pokemon.nivel}!")

    if subio:
        # Conserva los PS máximos anteriores para trasladar la ganancia real a PS actuales
        salud_anterior = pokemon.salud_maxima
        pokemon.recalcular_estadisticas()
        ganancia_ps = max(0, pokemon.salud_maxima - salud_anterior)
        pokemon.salud_actual = min(
            pokemon.salud_maxima, pokemon.salud_actual + ganancia_ps
        )
        eventos.append("📈 ¡Las estadísticas han aumentado!")

        # Registra los nombres de movimientos previos para detectar cuáles son nuevos
        conocidos = {m.nombre for m in pokemon.movimientos}
        pp_previos = {m.nombre: m.pp for m in pokemon.movimientos}

        # Delega la comprobación de evolución por nivel a sistemas/evolucion.py
        eventos.extend(verificar_evolucion_nivel(pokemon))

        # Genera el repertorio actualizado según la especie (ya evolucionada si aplicó) y nivel
        nuevos = generar_movimientos(pokemon.especie, pokemon.nivel)
        for mov in nuevos:
            if mov.nombre not in conocidos:
                eventos.append(f"📘 ¡{pokemon.nombre_visible} aprendió {mov.nombre}!")
            elif mov.nombre in pp_previos:
                # Conserva los PP restantes si el movimiento ya era conocido
                mov.pp = min(mov.pp_max, pp_previos[mov.nombre])

        pokemon.movimientos = nuevos

    return eventos