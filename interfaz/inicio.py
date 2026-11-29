'''Interfaz de consola para el arranque y el menú principal (Gen III).

Gestiona la pantalla inicial, el resumen del entrenador y el menú principal
al estilo de Pokémon Rojo Fuego y Verde Hoja en Kanto, la selección de un
Pokémon del equipo para ver su ficha y las notificaciones del bucle principal.
'''

import time
from interfaz.mensajes import ajustar_ancho, ancho_visual, imprimir_con_retraso
from sistemas.efectos import ESTADOS_INFO

# Anchos interiores estándar para los marcos de inicio y menú principal
_ANCHO_PORTADA = 52
_ANCHO_MENU = 56


def _ajustar_fila(texto: str, ancho: int) -> str:
    '''Ajusta una línea al ancho visual exacto del recuadro sin romper bordes.

    Si el texto supera `ancho` columnas visuales, lo recorta añadiendo `…` y
    luego aplica `ajustar_ancho` para completar el relleno exacto.

    Args:
        texto: Contenido de la fila a ubicar dentro del marco.
        ancho: Ancho interior objetivo en columnas visuales.

    Returns:
        str: Fila lista para colocarse entre `║` y `║`.
    '''
    if ancho_visual(texto) > ancho:
        if ancho <= 1:
            return ajustar_ancho(texto[:1], ancho)
        recortado = ""
        limite = max(0, ancho - 1)
        for ch in texto:
            if ancho_visual(recortado + ch) > limite:
                break
            recortado += ch
        texto = recortado + "…"

    return ajustar_ancho(texto, ancho)


def pedir_opcion_inicio() -> int:
    '''Muestra la portada inicial y devuelve `1` (Continuar) o `2` (Nueva partida).

    Returns:
        int: `1` para continuar la partida guardada; `2` para iniciar una nueva.
    '''
    print("\n" + " ╔" + "═" * _ANCHO_PORTADA + "╗")
    print(
        f" ║{_ajustar_fila('  🔥 POOKÉMON · ROJO FUEGO / VERDE HOJA 🌿', _ANCHO_PORTADA)}║"
    )
    print(
        f" ║{_ajustar_fila('     Edición Terminal · Región de Kanto (Gen III)', _ANCHO_PORTADA)}║"
    )
    print(" ╠" + "═" * _ANCHO_PORTADA + "╣")
    print(f" ║{_ajustar_fila('  [1] 📂 Continuar Partida', _ANCHO_PORTADA)}║")
    print(f" ║{_ajustar_fila('  [2] ✨ Nueva Partida', _ANCHO_PORTADA)}║")
    print(" ╚" + "═" * _ANCHO_PORTADA + "╝")

    while True:
        try:
            opcion = int(input("\n 👉 Selecciona una opción (1 o 2): ").strip())
            if opcion in (1, 2):
                return opcion
            print(" ❌ Por favor, selecciona 1 o 2.")
        except ValueError:
            print(" ❌ Introduce un número válido.")


def pedir_opcion_menu_principal(nombre_entrenador: str, equipo, mochila) -> int:
    '''Muestra el resumen del jugador y devuelve la opción elegida (`1` a `6`).

    Args:
        nombre_entrenador: Nombre del entrenador en partida.
        equipo: Instancia de `Equipo` con los Pokémon activos y del PC.
        mochila: Instancia de `Mochila` con saldo y objetos.

    Returns:
        int: Opción seleccionada entre `1` y `6`.
    '''
    time.sleep(0.4)

    # Evita IndexError si la lista de Pokémon activos estuviera vacía en un caso borde
    lider = equipo.pokemon[0] if getattr(equipo, "pokemon", None) else None
    limite = getattr(equipo, "LIMITE", 6)
    cantidad = len(getattr(equipo, "pokemon", []))
    dinero = getattr(mochila, "dinero", 0)

    if lider is not None:
        estado = (
            f" [{lider.estado_alterado.upper()}]"
            if getattr(lider, "estado_alterado", None)
            else ""
        )
        linea_lider = (
            f"  ⭐ LÍDER: {lider.nombre_visible} · Nv.{lider.nivel} · "
            f"❤️ {lider.salud_actual}/{lider.salud_maxima}{estado}"
        )
    else:
        linea_lider = "  ⭐ LÍDER: Sin Pokémon activos"

    linea_estado = f"  💰 SALDO: {dinero} ₽    │  🎒 EQUIPO: {cantidad}/{limite}"

    print("\n" + " ╔" + "═" * _ANCHO_MENU + "╗")
    print(
        f" ║{_ajustar_fila(f'  🙎 ENTRENADOR: {nombre_entrenador}', _ANCHO_MENU)}║"
    )
    print(f" ║{_ajustar_fila(linea_lider, _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila(linea_estado, _ANCHO_MENU)}║")
    print(" ╠" + "═" * _ANCHO_MENU + "╣")
    print(f" ║{_ajustar_fila('  [1] 🗺️  Explorar Rutas de Kanto', _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila('  [2] 🏘️  Ir al Pueblo (Centro, PC y Tienda)', _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila('  [3] 📊 POKÉMON', _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila('  [4] 🎒 Mochila (Objetos y Evolución)', _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila('  [5] 💾 Guardar Partida', _ANCHO_MENU)}║")
    print(f" ║{_ajustar_fila('  [6] 🚪 Salir del Juego', _ANCHO_MENU)}║")
    print(" ╚" + "═" * _ANCHO_MENU + "╝")

    while True:
        try:
            opcion = int(input("\n 👉 ¿Qué deseas hacer? (1-6): ").strip())
            # Validación alineada con las 6 opciones mostradas en pantalla
            if 1 <= opcion <= 6:
                return opcion
            print("\n ⚠️ Opción no válida. Elige del 1 al 6.")
        except ValueError:
            print("\n ⚠️ Por favor, introduce un número del 1 al 6.")


def pedir_pokemon_ficha(pokemones: list):
    '''Permite elegir un Pokémon del equipo para ver su ficha o cancelar.

    Muestra un selector enmarcado al estilo Gen III con nivel, PS y estado
    alterado (si aplica) de cada miembro del equipo activo.

    Args:
        pokemones (list): Lista de Pokémon disponibles en el equipo activo.

    Returns:
        Pokemon | None: Pokémon elegido o `None` si se cancela o no hay lista.
    '''
    if not pokemones:
        return None
    if len(pokemones) == 1:
        return pokemones[0]

    ancho_ficha = 56

    while True:
        print("\n" + " ╔" + "═" * ancho_ficha + "╗")
        print(
            f" ║{_ajustar_fila('  📊 FICHA DE EQUIPO · ELIGE UN POKÉMON', ancho_ficha)}║"
        )
        print(" ╠" + "─" * ancho_ficha + "╣")

        for i, poke in enumerate(pokemones, start=1):
            estado_clave = getattr(poke, "estado_alterado", None)
            if poke.salud_actual <= 0:
                etiqueta_estado = " [DEB]"
            elif estado_clave:
                info = ESTADOS_INFO.get(estado_clave, {})
                etiqueta = (
                    info.get("etiqueta")
                    or info.get("codigo")
                    or estado_clave.upper()[:4]
                )
                etiqueta_estado = f" [{etiqueta}]"
            else:
                etiqueta_estado = ""

            linea_poke = (
                f"  [{i}] {poke.nombre_visible} · Nv.{poke.nivel} · "
                f"❤️ PS {poke.salud_actual}/{poke.salud_maxima}{etiqueta_estado}"
            )
            print(f" ║{_ajustar_fila(linea_poke, ancho_ficha)}║")

        print(" ╟" + "─" * ancho_ficha + "╢")
        print(f" ║{_ajustar_fila('  [X] 🔙 Cancelar y volver al menú', ancho_ficha)}║")
        print(" ╚" + "═" * ancho_ficha + "╝")

        seleccion = input("\n 👉 Elige un Pokémon: ").strip().lower()

        # Permite cancelar con X, 0 o palabras clave habituales
        if seleccion in ("x", "0", "cancelar", "volver", "salir"):
            return None

        if seleccion.isdigit():
            indice = int(seleccion) - 1
            if 0 <= indice < len(pokemones):
                return pokemones[indice]
            print(f" ⚠️  Elige un número entre 1 y {len(pokemones)}, o [X] para cancelar.")
            continue

        print(" ❌ Entrada no válida. Escribe el número del Pokémon o [X] para cancelar.")


def notificar_evento(evento: str, detalle: str = "") -> None:
    '''Muestra mensajes de estado del bucle principal en consola.

    Args:
        evento: Identificador del evento del bucle principal.
        detalle: Texto complementario opcional para avisos o errores.
    '''
    match evento:
        case "aviso_carga":
            imprimir_con_retraso(f"\n {detalle}\n")
        case "sin_partida":
            imprimir_con_retraso(
                "\n 📭 No hay partida guardada. Iniciando nueva aventura...\n"
            )
            time.sleep(1)
        case "equipo_debilitado":
            imprimir_con_retraso(
                "\n 💀 Todo tu equipo está debilitado. Visita primero el Centro Pokémon.\n"
            )
        case "guardado_ok":
            imprimir_con_retraso("\n 💾 ¡Partida guardada correctamente!\n")
        case "guardado_error":
            imprimir_con_retraso(f"\n ❌ No se pudo guardar la partida: {detalle}\n")
        case "salir":
            imprimir_con_retraso("\n 👋 ¡Gracias por jugar POOKÉMON! ¡Hasta pronto!\n")
        case _:
            if detalle:
                imprimir_con_retraso(f"\n {detalle}\n")