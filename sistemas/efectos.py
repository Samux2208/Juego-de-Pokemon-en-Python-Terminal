'''Gestión de estados alterados y cambios de estadísticas en combate (Gen III).

Implementa las reglas de Tercera Generación (Rojo Fuego / Verde Hoja) para:
  - Estados persistentes: quemadura, parálisis, envenenamiento, sueño y congelación.
  - Estado volátil: confusión (2 a 5 turnos y autolesión física con potencia 40).
  - Modificadores de etapas (-6 a +6) y daño residual al final de la ronda.
'''

import random

# Etiquetas y nombres legibles en español para los 5 estados alterados principales
ESTADOS_INFO = {
    "burn": {"codigo": "🔥 QUEM", "nombre": "quemado"},
    "paralysis": {"codigo": "⚡ PAR", "nombre": "paralizado"},
    "poison": {"codigo": "☠️ ENV", "nombre": "envenenado"},
    "sleep": {"codigo": "💤 DOR", "nombre": "dormido"},
    "freeze": {"codigo": "❄️ CONG", "nombre": "congelado"},
}

# Mapeo de claves internas de estadísticas a nombres visibles en español
NOMBRES_STATS_ES = {
    "ataque": "Ataque",
    "defensa": "Defensa",
    "atq_esp": "Ataque Especial",
    "def_esp": "Defensa Especial",
    "velocidad": "Velocidad",
    "precision": "Precisión",
    "evasion": "Evasión",
}


def evaluar_estado_pre_turno(pokemon) -> tuple[bool, list[str]]:
    '''Evalúa antes de actuar si un estado alterado o confusión impide moverse.

    Revisa en orden sueño, congelación, parálisis y el estado volátil de
    confusión según las mecánicas de Tercera Generación.

    Args:
        pokemon: Instancia del Pokémon que intenta ejecutar su acción en el turno.

    Returns:
        tuple[bool, list[str]]: `(puede_atacar, mensajes_narrativos)` donde
            `puede_atacar` indica si el Pokémon puede continuar con su movimiento.
    '''
    mensajes: list[str] = []
    estado = pokemon.estado_alterado

    # 1) Sueño: consume turnos restantes y despierta al agotarse
    if estado == "sleep":
        if pokemon.turnos_estado > 0:
            pokemon.turnos_estado -= 1
            mensajes.append(f"💤 {pokemon.nombre_visible} está dormido como un tronco.")
            return False, mensajes
        pokemon.estado_alterado = None
        mensajes.append(f"☀️ ¡{pokemon.nombre_visible} se despertó!")

    # 2) Congelación: 20 % de probabilidad de descongelarse al inicio del turno
    elif estado == "freeze":
        if random.random() < 0.20:
            pokemon.estado_alterado = None
            mensajes.append(f"🔥 ¡{pokemon.nombre_visible} se descongeló!")
        else:
            mensajes.append(
                f"❄️ {pokemon.nombre_visible} está congelado y no puede moverse."
            )
            return False, mensajes

    # 3) Parálisis: 25 % de probabilidad de no poder moverse durante el turno
    elif estado == "paralysis":
        if random.random() < 0.25:
            mensajes.append(
                f"⚡ ¡{pokemon.nombre_visible} está paralizado y no se puede mover!"
            )
            return False, mensajes

    # 4) Confusión (estado volátil): dura entre 2 y 5 turnos y tiene 50 % de autolesión
    if pokemon.confuso:
        if pokemon.turnos_confusion <= 0:
            pokemon.confuso = False
            mensajes.append(f"💫 ¡{pokemon.nombre_visible} ya no está confuso!")
        else:
            pokemon.turnos_confusion -= 1
            mensajes.append(f"💫 ¡{pokemon.nombre_visible} está confuso!")
            if random.random() < 0.50:
                # Daño por confusión: golpe físico sin tipo/STAB de potencia base 40
                factor_nivel = (2 * pokemon.nivel) // 5 + 2
                danio_auto = max(
                    1,
                    ((factor_nivel * pokemon.ataque * 40) // max(1, pokemon.defensa))
                    // 50
                    + 2,
                )
                pokemon.recibir_danio(danio_auto)
                mensajes.append(
                    f"💥 ¡Está tan confuso que se hirió a sí mismo! (-{danio_auto} PS)"
                )
                return False, mensajes

    return True, mensajes


def aplicar_efectos_movimiento(atacante, defensor, movimiento) -> list[str]:
    '''Aplica cambios de estadísticas y estados alterados tras impactar un movimiento.

    Args:
        atacante: Pokémon que ejecuta el movimiento.
        defensor: Pokémon objetivo del movimiento.
        movimiento: Instancia de `Movimiento` que acaba de impactar.

    Returns:
        list[str]: Lista de mensajes descriptivos con los efectos aplicados.
    '''
    mensajes: list[str] = []

    # 1) Modificadores de estadísticas (-6 a +6 etapas)
    if movimiento.cambios_stats:
        prob_stat = (
            movimiento.prob_stat
            if movimiento.prob_stat > 0
            else (100 if movimiento.categoria == "estado" else 0)
        )
        prob_stat = min(100, max(0, int(prob_stat)))

        if prob_stat > 0 and random.randint(1, 100) <= prob_stat:
            objetivo = atacante if movimiento.objetivo == "user" else defensor
            for cambio in movimiento.cambios_stats:
                stat = cambio["stat"]
                delta = cambio["niveles"]
                if isinstance(delta, bool) or not isinstance(delta, int):
                    continue

                variacion_real = objetivo.modificar_estado(stat, delta)
                nombre_stat = NOMBRES_STATS_ES.get(stat, stat)

                # Se usa `objetivo.nombre_visible` para reportar al afectado real
                if variacion_real == 0:
                    tope = "subir más" if delta > 0 else "bajar más"
                    mensajes.append(
                        f"🚫 ¡{nombre_stat} de {objetivo.nombre_visible} no puede {tope}!"
                    )
                else:
                    if delta > 0:
                        emoji = "⏫" if abs(delta) >= 2 else "🔺"
                        accion = "subió"
                    else:
                        emoji = "⏬" if abs(delta) >= 2 else "🔻"
                        accion = "bajó"

                    grado = " mucho" if abs(delta) >= 2 else ""
                    mensajes.append(
                        f"{emoji} ¡{nombre_stat} de {objetivo.nombre_visible} {accion}{grado}!"
                    )

    # 2) Estados alterados (volátil 'confusion' o estados principales en ESTADOS_INFO)
    efecto = movimiento.efecto_estado
    if efecto and efecto != "none":
        prob = (
            movimiento.prob_estado
            if movimiento.prob_estado > 0
            else (100 if movimiento.categoria == "estado" else 0)
        )
        prob = min(100, max(0, int(prob)))

        if prob > 0 and random.randint(1, 100) <= prob:
            if efecto == "confusion":
                if not defensor.confuso:
                    defensor.confuso = True
                    defensor.turnos_confusion = random.randint(2, 5)
                    mensajes.append(f"💫 ¡{defensor.nombre_visible} está confuso!")
                elif movimiento.categoria == "estado":
                    mensajes.append(f"⚠️ ¡{defensor.nombre_visible} ya está confuso!")
            elif efecto in ESTADOS_INFO:
                if defensor.aplicar_estado(efecto, movimiento.tipo):
                    mensajes.append(
                        f"✨ ¡{defensor.nombre_visible} quedó {ESTADOS_INFO[efecto]['nombre']}!"
                    )
                elif movimiento.categoria == "estado":
                    mensajes.append(f"⚠️ No afecta a {defensor.nombre_visible}...")

    return mensajes


def aplicar_danio_fin_turno(pokemon) -> list[str]:
    '''Aplica el daño residual al final de cada ronda por quemadura o veneno.

    En Gen III, ambos estados restan 1/8 de los PS máximos (mínimo 1 PS)
    si el Pokémon sigue consciente.

    Args:
        pokemon: Instancia del Pokémon en combate.

    Returns:
        list[str]: Lista con el mensaje del daño residual o vacía si no aplica.
    '''
    if pokemon.salud_actual <= 0:
        return []

    if pokemon.estado_alterado == "burn":
        danio = max(1, pokemon.salud_maxima // 8)
        pokemon.recibir_danio(danio)
        return [
            f"🔥 {pokemon.nombre_visible} se resiente de su quemadura (-{danio} PS)."
        ]

    if pokemon.estado_alterado == "poison":
        danio = max(1, pokemon.salud_maxima // 8)
        pokemon.recibir_danio(danio)
        return [
            f"☠️ El veneno resta PS a {pokemon.nombre_visible} (-{danio} PS)."
        ]

    return []