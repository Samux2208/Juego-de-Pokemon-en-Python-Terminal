'''Utilidades visuales y de formato para la consola en Pokémon Gen III.

Proporciona escritura progresiva al estilo clásico de Rojo Fuego / Verde Hoja,
cálculo de ancho visual con emojis en terminal, formateo de movimientos y
visualización del panel de combate con barras de PS y estados alterados.
'''

import sys
import time
import unicodedata
from config import RETRASO_TEXTO
from datos.tipos_evoluciones import ICONOS_CATEGORIA, nombre_tipo
from sistemas.efectos import ESTADOS_INFO

# Ancho estándar interior de los recuadros de combate y tarjetas en consola
ANCHO_PANEL = 58


def imprimir_con_retraso(s: str, retraso: float | None = None) -> None:
    '''Imprime un texto carácter por carácter con una pausa configurable.

    Simula el ritmo de diálogo clásico de la consola Gen III vaciando `stdout`
    en cada carácter para que el efecto sea fluido.

    Args:
        s: Cadena de texto a mostrar en consola.
        retraso: Pausa en segundos entre caracteres; si es `None`, usa
            `RETRASO_TEXTO` desde `config.py`.
    '''
    pausa = RETRASO_TEXTO if retraso is None else max(0.0, float(retraso))
    for letra in s:
        sys.stdout.write(letra)
        sys.stdout.flush()
        if pausa > 0:
            time.sleep(pausa)


def ancho_visual(texto: str) -> int:
    '''Calcula el ancho real en columnas que ocupa un texto con emojis.

    Ignora caracteres combinados/modificadores invisibles y suma 2 columnas
    para caracteres anchos o emojis (`W` / `F` en East Asian Width).

    Args:
        texto: Cadena a medir.

    Returns:
        int: Número de columnas visuales ocupadas en terminal.
    '''
    ancho = 0
    for ch in texto:
        # Ignora marcas combinadas (Mn), selector de variación emoji (FE0F) y ZWJ (200D)
        if unicodedata.category(ch) == "Mn" or ord(ch) in (0xFE0F, 0x200D):
            continue
        # Los emojis y caracteres de ancho completo ocupan 2 columnas en la mayoría de consolas
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            ancho += 2
        else:
            ancho += 1
    return ancho


def ajustar_ancho(texto: str, ancho_objetivo: int) -> str:
    '''Rellena con espacios a la derecha según el ancho visual real del texto.

    Args:
        texto: Cadena base a alinear.
        ancho_objetivo: Ancho total deseado en columnas visuales.

    Returns:
        str: Texto con espacios de relleno hasta alcanzar `ancho_objetivo`.
    '''
    faltante = max(0, ancho_objetivo - ancho_visual(texto))
    return texto + (" " * faltante)


def _obtener_etiqueta_estado(estado_clave: str | None) -> str:
    '''Obtiene una etiqueta compacta para un estado alterado principal.

    Soporta tanto la clave `'codigo'` como `'etiqueta'` en `ESTADOS_INFO` para
    mantener compatibilidad entre módulos.

    Args:
        estado_clave: Identificador interno del estado (ej. `'burn'`, `'paralysis'`).

    Returns:
        str: Etiqueta formateada para mostrar junto al nivel, o cadena vacía.
    '''
    if not estado_clave:
        return ""

    info = ESTADOS_INFO.get(estado_clave)
    if isinstance(info, dict):
        etiqueta = info.get("etiqueta") or info.get("codigo")
        if etiqueta:
            return f"[{etiqueta}]"

    return f"[{estado_clave.upper()[:4]}]"


def resumen_movimiento(mov, prefijo: str = "▸") -> tuple[str, str]:
    '''Devuelve dos líneas de `ANCHO_PANEL` columnas con los datos de un movimiento.

    Diseñada para listados de combate y fichas/Pokédex al estilo Gen III:
      - Línea 1: selector (`▸` o `[1]`), nombre del ataque y tipo elemental.
      - Línea 2: categoría, potencia, precisión y PP actuales/máximos.

    Args:
        mov: Instancia de movimiento con atributos `nombre`, `tipo`,
            `categoria`, `potencia`, `precision`, `pp` y `pp_max`.
        prefijo: Marcador inicial de la línea (por defecto `"▸"`).

    Returns:
        tuple[str, str]: `(linea_1, linea_2)` ajustadas a 58 columnas.
    '''
    cat_str = ICONOS_CATEGORIA.get(mov.categoria, "💥 Fís")

    potencia = getattr(mov, "potencia", 0) or 0
    pot_str = f"{potencia:>3}" if potencia > 0 else " --"

    precision = getattr(mov, "precision", None)
    if precision is None or precision <= 0:
        prec_str = " --"
    else:
        prec_str = f"{int(precision):>3}"

    pp_actual = getattr(mov, "pp", 0)
    pp_maximo = getattr(mov, "pp_max", pp_actual)

    linea_1 = f" {prefijo:<3} {mov.nombre:<28} {nombre_tipo(mov.tipo)}"
    linea_2 = (
        f"     {cat_str} │ Pot {pot_str} │ Prec {prec_str} │ "
        f"PP {pp_actual:>2}/{pp_maximo:<2}"
    )

    return (
        ajustar_ancho(linea_1, ANCHO_PANEL),
        ajustar_ancho(linea_2, ANCHO_PANEL),
    )


def mostrar_barras(jugador, rival) -> None:
    '''Imprime en consola el panel de PS y estados de ambos combatientes.

    Muestra primero al Pokémon rival (arriba) y debajo al Pokémon del jugador,
    con su nivel, estado alterado (si tiene), barra de PS y conteo numérico.

    Args:
        jugador: Instancia del Pokémon activo del jugador.
        rival: Instancia del Pokémon rival en combate.
    '''
    est_rival = _obtener_etiqueta_estado(getattr(rival, "estado_alterado", None))
    est_jug = _obtener_etiqueta_estado(getattr(jugador, "estado_alterado", None))

    cab_rival = (
        f" 👾 {rival.nombre_visible:<16} Nv.{rival.nivel:<3} {est_rival}"
    )
    ps_rival = (
        f"    PS {rival.barra_de_vida} {rival.salud_actual:>3}/{rival.salud_maxima:<3}"
    )

    cab_jug = (
        f" 🔴 {jugador.nombre_visible:<16} Nv.{jugador.nivel:<3} {est_jug}"
    )
    ps_jug = (
        f"    PS {jugador.barra_de_vida} {jugador.salud_actual:>3}/{jugador.salud_maxima:<3}"
    )

    print("\n" + " ╔" + "═" * ANCHO_PANEL + "╗")
    print(f" ║{ajustar_ancho(cab_rival, ANCHO_PANEL)}║")
    print(f" ║{ajustar_ancho(ps_rival, ANCHO_PANEL)}║")
    print(" ╠" + "─" * ANCHO_PANEL + "╣")
    print(f" ║{ajustar_ancho(cab_jug, ANCHO_PANEL)}║")
    print(f" ║{ajustar_ancho(ps_jug, ANCHO_PANEL)}║")
    print(" ╚" + "═" * ANCHO_PANEL + "╝")
    time.sleep(.5)