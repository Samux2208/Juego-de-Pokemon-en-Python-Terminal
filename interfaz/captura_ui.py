'''Pantallas y diálogos de consola para la captura de Pokémon (Gen III).

Separa toda la presentación visual (`print` e `imprimir_con_retraso`) y la
lectura de datos del usuario (`input`) de la lógica matemática de captura
ubicada en `sistemas/captura.py`.
'''

import time
from interfaz.mensajes import ajustar_ancho, imprimir_con_retraso


def mostrar_animacion_agitamientos(nombre_pokemon: str, agitamientos: int) -> None:
    '''Muestra la secuencia de sacudidas de la Poké Ball y el resultado.

    Args:
        nombre_pokemon: Nombre visible o especie del Pokémon objetivo.
        agitamientos: Número de agitamientos exitosos (0 a 4).
    '''
    imprimir_con_retraso(f"\n 🔴 ¡Lanzaste una Poké Ball a {nombre_pokemon}!\n")
    time.sleep(0.45)

    # En Gen III se muestran hasta 3 movimientos antes de confirmarse la captura
    for _ in range(min(3, agitamientos)):
        imprimir_con_retraso("    · La Poké Ball se agita...\n")
        time.sleep(0.65)

    if agitamientos < 4:
        mensajes_escape = [
            f" 💥 ¡Oh no! ¡{nombre_pokemon} se soltó de inmediato!",
            f" 💢 ¡Qué cerca! ¡Parecía que {nombre_pokemon} estaba atrapado!",
            f" ⚡ ¡Aaargh! ¡Por poco se queda dentro!",
            f" 🍃 ¡Uy! ¡{nombre_pokemon} se escapó justo al final!",
        ]
        imprimir_con_retraso(f"\n{mensajes_escape[agitamientos]}\n")
        time.sleep(0.5)
        return

    # Captura confirmada tras las 4 comprobaciones
    imprimir_con_retraso("    · ¡Clic! ✨\n")
    time.sleep(0.5)


def mostrar_resumen_captura(capturado, destino: str) -> None:
    '''Muestra un recuadro celebratorio al completar una captura con éxito.

    Args:
        capturado: Instancia del Pokémon ya capturado (`PokemonAtrapado`).
        destino: Texto descriptivo de dónde quedó guardado (equipo o PC).
    '''
    ancho = 56
    print("\n" + " ╔" + "═" * ancho + "╗")
    print(f" ║{ajustar_ancho('  🎉 ¡CAPTURA COMPLETADA! (ROJO FUEGO / VERDE HOJA)', ancho)}║")
    print(" ╠" + "─" * ancho + "╣")
    linea_pkmn = f"  🐾 {capturado.nombre_visible} ({capturado.especie})  │  Nv.{capturado.nivel}"
    linea_dest = f"  📍 Destino: {destino}"
    print(f" ║{ajustar_ancho(linea_pkmn, ancho)}║")
    print(f" ║{ajustar_ancho(linea_dest, ancho)}║")
    print(" ╚" + "═" * ancho + "╝")
    time.sleep(0.6)


def solicitar_apodo(especie: str) -> str | None:
    '''Pregunta si se desea asignar un apodo (1 a 15 caracteres) al capturado.

    Args:
        especie: Nombre de la especie atrapada.

    Returns:
        str | None: Apodo válido o `None` si el jugador decide no ponerlo.
    '''
    respuesta = (
        input(
            f"\n 🏷️  ¡Has atrapado a {especie}! ¿Quieres ponerle un apodo? [s/N]: "
        )
        .strip()
        .lower()
    )
    if respuesta != "s":
        return None

    apodo = input(" ✏️  Escribe un apodo (máx. 15 caracteres): ").strip()
    while not apodo or len(apodo) > 15:
        apodo = input(
            " ⚠️  Apodo inválido. Debe tener entre 1 y 15 caracteres: "
        ).strip()
    return apodo


def elegir_accion_equipo_lleno(equipo, capturado) -> tuple[str, int | None]:
    '''Solicita qué hacer cuando el equipo activo tiene 6/6 Pokémon.

    Args:
        equipo: Instancia de `Equipo` del jugador.
        capturado: Nuevo Pokémon capturado que no cabe en el equipo.

    Returns:
        tuple[str, int | None]: `("pc", None)` para enviar al PC de Bill, o
            `("reemplazar", indice_cero_basado)` para sustituir un miembro.
    '''
    ancho = 56
    print("\n" + " ╔" + "═" * ancho + "╗")
    print(f" ║{ajustar_ancho('  🎒 EQUIPO COMPLETO (6/6) — PC DE BILL', ancho)}║")
    print(" ╠" + "─" * ancho + "╣")
    print(
        f" ║{ajustar_ancho(f'  Nuevo: {capturado.nombre_visible} (Nv.{capturado.nivel})', ancho)}║"
    )
    print(" ╟" + "─" * ancho + "╢")
    print(f" ║{ajustar_ancho('  [1] 💻 Enviar al PC de Bill', ancho)}║")
    print(f" ║{ajustar_ancho('  [2] 🔄 Reemplazar a un Pokémon del equipo', ancho)}║")
    print(" ╚" + "═" * ancho + "╝")

    while True:
        op = input("\n 👉 Elige una opción (1 o 2): ").strip()
        if op == "1":
            return "pc", None

        if op == "2":
            print("\n 📋 Pokémon actuales en tu equipo:")
            for i, pokemon in enumerate(equipo.pokemon, start=1):
                print(
                    f"   [{i}] 🐾 {pokemon.nombre_visible:<14} "
                    f"Nv.{pokemon.nivel:<3} │ PS {pokemon.salud_actual}/{pokemon.salud_maxima}"
                )
            try:
                idx = (
                    int(input("\n 🔄 ¿A qué número del equipo deseas reemplazar?: ")) - 1
                )
            except ValueError:
                print(" ⚠️  Ingresa solo un número válido.")
                continue

            if 0 <= idx < len(equipo.pokemon):
                return "reemplazar", idx

            print(" ❌ Ese número está fuera de tu equipo.")
            continue

        print(" ❌ Opción no válida. Elige 1 o 2.")