'''Pantalla de Resumen / Datos de un Pokémon al estilo Gen III.

Implementa la ficha paginada de tres secciones inspirada en Pokémon Rojo Fuego
y Verde Hoja:
  - Página [1/3]: INFO. POKÉMON (nivel, nombre, especie, tipos, naturaleza y
    Notas del Entrenador con descripción de especie y ubicación).
  - Página [2/3]: HABIL. POKÉMON (PS, estadísticas de combate y barra de EXP).
  - Página [3/3]: MOV. CONOCIDOS (ataques, tipo, categoría, potencia,
    precisión y PP).
'''

from datos.tipos_evoluciones import nombre_tipo
from interfaz.mensajes import ajustar_ancho, ancho_visual, resumen_movimiento
from sistemas.estadisticas import NATURALEZAS, exp_para_nivel
from sistemas.pokedex import describir_disponibilidad, obtener_descripcion_pokemon

# Ancho interior estándar de la pantalla de resumen en consola
_ANCHO_RESUMEN = 58
_ANCHO_TEXTO_INTERNO = 52

_ETIQUETAS_STAT = {
    "vida": "PS",
    "ataque": "ATAQUE",
    "defensa": "DEFENSA",
    "atq_esp": "ATQ. ESP.",
    "def_esp": "DEF. ESP.",
    "velocidad": "VELOCIDAD",
}


def _envolver_texto_visual(texto: str, ancho_max: int) -> list[str]:
    '''Divide un texto en líneas respetando el ancho visual real en consola.

    Args:
        texto (str): Texto a envolver.
        ancho_max (int): Máximo de columnas visuales permitidas por línea.

    Returns:
        list[str]: Lista de líneas listas para imprimirse dentro de un marco.
    '''
    if not texto:
        return [""]

    lineas: list[str] = []
    for parrafo in texto.splitlines():
        parrafo_limpio = " ".join(parrafo.split())
        if not parrafo_limpio:
            lineas.append("")
            continue

        actual = ""
        for palabra in parrafo_limpio.split(" "):
            candidato = f"{actual} {palabra}" if actual else palabra
            if ancho_visual(candidato) <= ancho_max:
                actual = candidato
            else:
                if actual:
                    lineas.append(actual)
                # Si una sola palabra supera ancho_max, se corta por ancho visual
                if ancho_visual(palabra) > ancho_max:
                    trozo = ""
                    for ch in palabra:
                        if ancho_visual(trozo + ch) > ancho_max:
                            lineas.append(trozo)
                            trozo = ch
                        else:
                            trozo += ch
                    actual = trozo
                else:
                    actual = palabra

        if actual:
            lineas.append(actual)

    return lineas


def _formatear_naturaleza(naturaleza: str) -> str:
    '''Devuelve el nombre de la naturaleza junto a su efecto en Gen III.

    Args:
        naturaleza (str): Nombre de la naturaleza del Pokémon.

    Returns:
        str: Texto legible (ej. `'Firme [+ATAQUE / -ATQ. ESP.]'` o `'[Neutra]'`).
    '''
    sube, baja = NATURALEZAS.get(naturaleza, (None, None))
    if sube and baja:
        et_sube = _ETIQUETAS_STAT.get(sube, sube.upper())
        et_baja = _ETIQUETAS_STAT.get(baja, baja.upper())
        return f"{naturaleza} [+{et_sube} / -{et_baja}]"
    return f"{naturaleza} [Neutra]"


def _construir_barra_exp(pokemon, total_bloques: int = 10) -> str:
    '''Construye la barra visual de progreso de experiencia hacia el siguiente nivel.

    Args:
        pokemon: Instancia del Pokémon consultado.
        total_bloques (int): Cantidad total de bloques visuales de la barra.

    Returns:
        str: Barra compuesta por bloques llenos y vacíos.
    '''
    exp_base = exp_para_nivel(pokemon.nivel)
    exp_siguiente = getattr(pokemon, "exp_siguiente_nivel", exp_base + 1)
    exp_necesaria = max(1, exp_siguiente - exp_base)
    exp_progresada = max(0, pokemon.exp_actual - exp_base)

    proporcion = min(1.0, exp_progresada / exp_necesaria)
    bloques_llenos = int(proporcion * total_bloques)

    if exp_progresada > 0 and bloques_llenos == 0:
        bloques_llenos = 1

    bloques_llenos = min(total_bloques, max(0, bloques_llenos))
    return ("🟦" * bloques_llenos) + ("⬜" * (total_bloques - bloques_llenos))


def ficha_pokemon(pokemon) -> None:
    '''Muestra la pantalla de resumen paginada (3 páginas) de un Pokémon.

    Permite navegar entre Datos/Notas del Entrenador, Estadísticas/EXP y
    Movimientos Conocidos usando `[A]`, `[D]` o `[ENTER]`, y salir con `[X]`.

    Args:
        pokemon: Instancia de `Pokemon` a inspeccionar.
    '''
    # Obtiene descripción de la especie desde el catálogo JSON y ubicación en Kanto
    descripcion_especie = obtener_descripcion_pokemon(pokemon.nombre)
    ubicacion_especie = describir_disponibilidad(pokemon.nombre)
    texto_notas = f"> {descripcion_especie}\n> {ubicacion_especie}".strip()
    lineas_notas = _envolver_texto_visual(texto_notas, _ANCHO_TEXTO_INTERNO)

    barra_visual_exp = _construir_barra_exp(pokemon, total_bloques=10)
    info_nat = _formatear_naturaleza(pokemon.naturaleza)
    tipos_str = " / ".join(nombre_tipo(t) for t in pokemon._tipos)

    pagina_actual = 1

    while True:
        print("\n" + " ╔" + "═" * _ANCHO_RESUMEN + "╗")

        if pagina_actual == 1:
            # --- PÁGINA 1: INFO. POKÉMON Y NOTAS DEL ENTRENADOR ---
            print(
                f" ║{ajustar_ancho(' 📋 INFO. POKÉMON                          PÁGINA [1/3]', _ANCHO_RESUMEN)}║"
            )
            print(" ╠" + "═" * _ANCHO_RESUMEN + "╣")

            fila_id = (
                f"  Nv.{pokemon.nivel:<3}  {pokemon.nombre_visible:<18} "
                f"Esp. {pokemon.nombre}"
            )
            print(f" ║{ajustar_ancho(fila_id, _ANCHO_RESUMEN)}║")
            print(f" ║{ajustar_ancho(f'  TIPO: {tipos_str}', _ANCHO_RESUMEN)}║")
            print(f" ║{ajustar_ancho(f'  NATURALEZA: {info_nat}', _ANCHO_RESUMEN)}║")

            print(" ╟" + "─" * _ANCHO_RESUMEN + "╢")
            print(f" ║{ajustar_ancho(' 📝 NOTAS DEL ENTRENADOR', _ANCHO_RESUMEN)}║")

            for linea in lineas_notas:
                print(
                    f" ║{ajustar_ancho(f'  {linea}', _ANCHO_RESUMEN)}║"
                )

            print(" ╚" + "═" * _ANCHO_RESUMEN + "╝")

        elif pagina_actual == 2:
            # --- PÁGINA 2: HABIL. POKÉMON (ESTADÍSTICAS Y EXP) ---
            print(
                f" ║{ajustar_ancho(' 📊 HABIL. POKÉMON                         PÁGINA [2/3]', _ANCHO_RESUMEN)}║"
            )
            print(" ╠" + "═" * _ANCHO_RESUMEN + "╣")
            print(
                f" ║{ajustar_ancho(f'  Nv.{pokemon.nivel:<3}  {pokemon.nombre_visible}', _ANCHO_RESUMEN)}║"
            )

            fila_ps = (
                f"  ❤️  PS {pokemon.barra_de_vida} "
                f"{pokemon.salud_actual:>3}/{pokemon.salud_maxima:<3}"
            )
            print(f" ║{ajustar_ancho(fila_ps, _ANCHO_RESUMEN)}║")

            print(" ╟" + "─" * _ANCHO_RESUMEN + "╢")
            fila_atk = (
                f"  ⚔️  ATAQUE    {pokemon.ataque:<12} "
                f"🛡️  DEFENSA    {pokemon.defensa:<10}"
            )
            fila_spa = (
                f"  🔮 ATQ. ESP. {pokemon.ataque_especial:<12} "
                f"🔰 DEF. ESP.  {pokemon.defensa_especial:<10}"
            )
            fila_vel = f"  💨 VELOCIDAD {pokemon.velocidad}"
            print(f" ║{ajustar_ancho(fila_atk, _ANCHO_RESUMEN)}║")
            print(f" ║{ajustar_ancho(fila_spa, _ANCHO_RESUMEN)}║")
            print(f" ║{ajustar_ancho(fila_vel, _ANCHO_RESUMEN)}║")

            print(" ╟" + "─" * _ANCHO_RESUMEN + "╢")
            fila_exp_barra = f"  ✨ EXPERIENCIA   EXP {barra_visual_exp}"
            fila_exp_nums = (
                f"     PUNTOS.EXP {pokemon.exp_actual:<9} "
                f"SIG. NIVEL: {pokemon.exp_siguiente_nivel}"
            )
            print(f" ║{ajustar_ancho(fila_exp_barra, _ANCHO_RESUMEN)}║")
            print(f" ║{ajustar_ancho(fila_exp_nums, _ANCHO_RESUMEN)}║")
            print(" ╚" + "═" * _ANCHO_RESUMEN + "╝")

        else:
            # --- PÁGINA 3: MOV. CONOCIDOS ---
            print(
                f" ║{ajustar_ancho(' ⚔️  MOV. CONOCIDOS                        PÁGINA [3/3]', _ANCHO_RESUMEN)}║"
            )
            print(" ╠" + "═" * _ANCHO_RESUMEN + "╣")
            print(
                f" ║{ajustar_ancho(f'  Nv.{pokemon.nivel:<3}  {pokemon.nombre_visible}', _ANCHO_RESUMEN)}║"
            )
            print(" ╟" + "─" * _ANCHO_RESUMEN + "╢")

            for i, mov in enumerate(pokemon.movimientos):
                l1, l2 = resumen_movimiento(mov)
                print(f" ║{l1}║")
                print(f" ║{l2}║")
                if i < len(pokemon.movimientos) - 1:
                    print(" ║" + " ·" * 29 + "║")

            print(" ╚" + "═" * _ANCHO_RESUMEN + "╝")

        # Barra de navegación unificada para las 3 páginas
        print("     [A] ◀ Anterior  |  [D] Siguiente ▶  |  [X] 🔙 Salir\n")
        op = input(" 👉 Selecciona una opción: ").strip().lower()

        if op == "x":
            break
        if op == "a":
            # Retrocede cíclicamente: 1 -> 3 -> 2 -> 1
            pagina_actual = (pagina_actual - 2) % 3 + 1
        else:
            # Avanza cíclicamente con ENTER o D: 1 -> 2 -> 3 -> 1
            pagina_actual = (pagina_actual % 3) + 1