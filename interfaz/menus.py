'''Menús de exploración, equipo, mochila y servicios de Kanto (Gen III).

Gestiona la interacción en consola para el PC de Bill, la Tienda y Mochila,
las zonas seguras/pueblos, el desafío de gimnasio y el mapa de rutas de
Kanto, delegando las mecánicas a `sistemas/` y `mundo/`.
'''

import random
import time
from interfaz.mensajes import ajustar_ancho, imprimir_con_retraso
from interfaz.resumen_pokemon import ficha_pokemon
from modelos.entrenador import EntrenadorNPC, LiderGimnasio
from modelos.objeto import OBJETOS
from modelos.pokemon import Pokemon
from mundo.localizaciones import CentroPokemon, TiendaPokemon
from mundo.rutas import RUTAS
from sistemas.combate import combatir_entrenador, combatir_salvaje
from sistemas.efectos import ESTADOS_INFO
from sistemas.encuentros import explorar_ruta


def _extraer_especie_pool(entrada) -> str | None:
    '''Obtiene el nombre de especie desde una entrada de `ruta['pool']`.

    Soporta tanto el formato `{"especie": ..., "peso": ...}` como un `str`.

    Args:
        entrada: Elemento de `ruta["pool"]`.

    Returns:
        str | None: Nombre de la especie o `None` si no es válido.
    '''
    if isinstance(entrada, dict):
        especie = entrada.get("especie")
        return especie.strip() if isinstance(especie, str) and especie.strip() else None
    if isinstance(entrada, str) and entrada.strip():
        return entrada.strip()
    return None


def _elegir_especie_npc(pool: list) -> str:
    '''Elige una especie del `pool` de una ruta respetando su `peso` si existe.

    Args:
        pool (list): Lista de especies de la ruta.

    Returns:
        str: Nombre de la especie elegida para el NPC.
    '''
    especies = []
    pesos = []

    for entrada in pool:
        especie = _extraer_especie_pool(entrada)
        if especie:
            especies.append(especie)
            peso = entrada.get("peso", 1) if isinstance(entrada, dict) else 1
            pesos.append(max(0.0, float(peso)))

    if not especies:
        return "Pidgey"
    if any(p > 0 for p in pesos):
        return random.choices(especies, weights=pesos, k=1)[0]
    return random.choice(especies)


def _etiqueta_estado_poke(pokemon) -> str:
    '''Devuelve una etiqueta corta de estado (ej. `[DEB]`, `[PAR]`) o cadena vacía.

    Args:
        pokemon: Instancia de `Pokemon`.

    Returns:
        str: Etiqueta formateada para mostrar junto a PS o nivel.
    '''
    if pokemon.salud_actual <= 0:
        return " [DEB]"

    estado = getattr(pokemon, "estado_alterado", None)
    if estado and estado in ESTADOS_INFO:
        info = ESTADOS_INFO[estado]
        codigo = info.get("etiqueta") or info.get("codigo") or estado.upper()[:4]
        return f" [{codigo}]"
    return ""


def gestionar_equipo(equipo) -> None:
    '''Muestra la interfaz del PC de Bill (Depositar, Sacar, Mover y Ver Ficha).

    Args:
        equipo: Instancia de `Equipo` con el equipo activo y la caja del PC.
    '''
    CentroPokemon.conectar_pc()

    while True:
        time.sleep(0.4)
        print("\n" + " ╔" + "═" * 54 + "╗")
        print(f" ║{ajustar_ancho('  💻 PC DE BILL · ALMACENAMIENTO KANTO', 54)}║")
        print(" ╠" + "═" * 54 + "╣")

        # Resumen del equipo activo actual
        cabecera_equipo = f"  🎒 EQUIPO ({len(equipo.pokemon)}/{equipo.LIMITE})"
        print(f" ║{ajustar_ancho(cabecera_equipo, 54)}║")

        for i, pokemon in enumerate(equipo.pokemon, start=1):
            lider = "⭐" if i == 1 else "🔴"
            est_txt = _etiqueta_estado_poke(pokemon)
            linea = (
                f"   [{i}] {lider} {pokemon.nombre_visible:<13} "
                f"Nv.{pokemon.nivel:<3} PS {pokemon.salud_actual:>3}/{pokemon.salud_maxima:<3}{est_txt}"
            )
            print(f" ║{ajustar_ancho(linea, 54)}║")

        print(" ╟" + "─" * 54 + "╢")
        cabecera_pc = f"  🖥️  CAJA PC: {len(equipo.pc):<3} Pokémon guardados"
        print(f" ║{ajustar_ancho(cabecera_pc, 54)}║")
        print(" ╠" + "═" * 54 + "╣")
        print(f" ║{ajustar_ancho('  [1] 📥 Dejar en PC      [2] 📤 Sacar del PC', 54)}║")
        print(f" ║{ajustar_ancho('  [3] 🔄 Mover orden      [4] 📊 Ver Ficha', 54)}║")
        print(f" ║{ajustar_ancho('  [X] 🔙 Desconectar PC', 54)}║")
        print(" ╚" + "═" * 54 + "╝")

        op = input(" 👉 Elige una opción de la PC: ").strip().lower()

        if op == "x":
            imprimir_con_retraso("\n 🔌 Desconectado del PC de Bill.\n")
            return

        # --- 1. DEJAR EN PC ---
        if op == "1":
            if len(equipo.pokemon) <= 1:
                print(" ⚠️  No puedes enviar tu último Pokémon al PC.")
                time.sleep(0.5)
                continue
            try:
                i = int(input("\n 📤 Número del Pokémon a enviar al PC: ")) - 1
            except ValueError:
                print(" ❌ Debes ingresar un número válido.")
                continue

            if equipo.enviar_al_pc(i):
                print(" ✅ Pokémon depositado en la Caja PC.")
            else:
                print(" ⚠️  Número fuera de rango.")

        # --- 2. SACAR DEL PC ---
        elif op == "2":
            if not equipo.pc:
                print(" 📭 La Caja del PC está vacía.")
                time.sleep(0.5)
                continue
            if len(equipo.pokemon) >= equipo.LIMITE:
                print(" ⚠️  Tu equipo ya está lleno (6/6). Deposita uno primero.")
                continue

            print("\n" + " ╔" + "═" * 54 + "╗")
            print(f" ║{ajustar_ancho('  🖥️  CAJA DEL PC · ELEGIR POKÉMON', 54)}║")
            print(" ╠" + "─" * 54 + "╣")

            for idx, p in enumerate(equipo.pc, start=1):
                est_txt = _etiqueta_estado_poke(p)
                fila_pc = (
                    f"  [{idx}] {p.nombre_visible:<14} Nv.{p.nivel:<3} "
                    f"PS {p.salud_actual:>3}/{p.salud_maxima:<3}{est_txt}"
                )
                print(f" ║{ajustar_ancho(fila_pc, 54)}║")

            print(" ╟" + "─" * 54 + "╢")
            print(f" ║{ajustar_ancho('  [X] 🔙 Cancelar', 54)}║")
            print(" ╚" + "═" * 54 + "╝")

            entrada = input("\n 📥 Número del Pokémon a sacar (o X): ").strip().lower()
            if entrada == "x":
                continue

            try:
                i = int(entrada) - 1
            except ValueError:
                print(" ❌ Debes ingresar un número válido.")
                continue

            if equipo.recuperar_del_pc(i):
                print(" ✅ Pokémon añadido a tu equipo.")
            else:
                print(" ⚠️  Número fuera de rango.")

        # --- 3. MOVER / REORDENAR POKÉMON ---
        elif op == "3":
            print("\n" + " ╔" + "═" * 54 + "╗")
            print(f" ║{ajustar_ancho('  🔄 MOVER POKÉMON', 54)}║")
            print(" ╠" + "─" * 54 + "╣")
            print(f" ║{ajustar_ancho('  [1] 🎒 En el Equipo   [2] 🖥️  En el PC   [X] 🔙 Volver', 54)}║")
            print(" ╚" + "═" * 54 + "╝")
            zona = input(" 👉 Elige ubicación: ").strip().lower()

            if zona == "x":
                continue

            if zona == "1":
                if len(equipo.pokemon) < 2:
                    print(" ⚠️  Necesitas al menos 2 Pokémon en el equipo para moverlos.")
                    continue
                try:
                    a = int(input(" 👉 Número del primer Pokémon: ")) - 1
                    b = int(input(" 👉 Número de la posición destino: ")) - 1
                except ValueError:
                    print(" ❌ Debes ingresar números válidos.")
                    continue

                if a == b:
                    print(" ⚠️  Elegiste la misma posición.")
                elif (a == 0 or b == 0) and (
                    (
                        a == 0
                        and 0 <= b < len(equipo.pokemon)
                        and equipo.pokemon[b].salud_actual <= 0
                    )
                    or (
                        b == 0
                        and 0 <= a < len(equipo.pokemon)
                        and equipo.pokemon[a].salud_actual <= 0
                    )
                ):
                    print(" 💀 No puedes dejar un Pokémon debilitado como líder (posición 1).")
                elif equipo.intercambiar_en_equipo(a, b):
                    print(" ✅ Posiciones del equipo actualizadas.")
                else:
                    print(" ⚠️  Números fuera de rango.")

            elif zona == "2":
                if len(equipo.pc) < 2:
                    print(" ⚠️  Necesitas al menos 2 Pokémon en el PC para reordenarlos.")
                    continue
                print("\n 🖥️  Pokémon en la Caja del PC:")
                for i, p in enumerate(equipo.pc, start=1):
                    print(f"  [{i}] {p.nombre_visible:<15} Nv.{p.nivel:<3}")
                try:
                    a = int(input(" 👉 Número del primer Pokémon: ")) - 1
                    b = int(input(" 👉 Número de la posición destino: ")) - 1
                except ValueError:
                    print(" ❌ Debes ingresar números válidos.")
                    continue

                if a == b:
                    print(" ⚠️  Elegiste la misma posición.")
                elif equipo.intercambiar_en_pc(a, b):
                    print(" ✅ Posiciones en el PC actualizadas.")
                else:
                    print(" ⚠️  Números fuera de rango.")
            else:
                print(" ⚠️  Ubicación no válida.")

        # --- 4. VER DATOS (FICHA DE 3 PÁGINAS) ---
        elif op == "4":
            print("\n 📊 ¿De dónde quieres ver los datos?  [1] 🎒 Equipo   [2] 🖥️  PC")
            zona = input(" 👉 Elige ubicación: ").strip()
            lista = (
                equipo.pokemon
                if zona == "1"
                else (equipo.pc if zona == "2" else None)
            )

            if not lista:
                print(" ⚠️  Ubicación inválida o sin Pokémon.")
                continue

            if zona == "2":
                print("\n 🖥️  Pokémon en la Caja del PC:")
                for i, p in enumerate(lista, start=1):
                    print(f"  [{i}] {p.nombre_visible:<15} Nv.{p.nivel:<3}")

            try:
                i = int(input(" 👉 Número del Pokémon para mostrar ficha: ")) - 1
            except ValueError:
                print(" ❌ Debes ingresar un número válido.")
                continue

            if 0 <= i < len(lista):
                ficha_pokemon(lista[i])
            else:
                print(" ⚠️  Número fuera de rango.")

        else:
            print(" ❌ Opción no válida. Elige entre 1 y 4, o X para desconectar.")


def gestionar_mochila(equipo, mochila, en_tienda: bool = False) -> None:
    '''Muestra la interfaz de la Mochila o de la Tienda Pokémon en consola.

    Args:
        equipo (Equipo): Equipo activo del jugador.
        mochila (Mochila): Inventario y saldo (`dinero`) del entrenador.
        en_tienda (bool): Si es `True`, abre el modo compra; si es `False`,
            permite usar objetos de la mochila.
    '''
    while True:
        time.sleep(0.6)
        titulo = "🏪 TIENDA POKÉMON · KANTO" if en_tienda else "🎒 MOCHILA DEL ENTRENADOR"

        print("\n" + " ╔" + "═" * 52 + "╗")
        print(f" ║{ajustar_ancho(f'  {titulo}', 52)}║")
        print(" ╠" + "═" * 52 + "╣")
        print(f" ║{ajustar_ancho(f'  💰 Saldo: {mochila.dinero} ₽', 52)}║")
        print(" ╟" + "─" * 52 + "╢")

        items_actuales = mochila.listar()
        if not items_actuales:
            print(f" ║{ajustar_ancho('  📭 Tu mochila está vacía.', 52)}║")
        else:
            print(f" ║{ajustar_ancho('  📦 Objetos en mochila:', 52)}║")
            for i, (objeto, cantidad) in enumerate(items_actuales, start=1):
                fila_item = f"    [{i}] {objeto.nombre:<18} x{cantidad:<3}"
                print(f" ║{ajustar_ancho(fila_item, 52)}║")

        print(" ╚" + "═" * 52 + "╝")

        # --- MODO A: TIENDA POKÉMON ---
        if en_tienda:
            print("  [1] 🛒 Comprar objetos  |  [X] 🔙 Salir de la tienda")
            op = input("\n 👉 Elige una opción: ").strip().lower()

            if op == "x":
                return
            if op != "1":
                print(" ❌ Opción no válida. Elige 1 o X.")
                continue

            print("\n" + " ╔" + "═" * 52 + "╗")
            print(f" ║{ajustar_ancho('  🏪 CATÁLOGO DE LA TIENDA POKÉMON', 52)}║")
            print(" ╠" + "═" * 52 + "╣")
            print(f" ║{ajustar_ancho(f'  💰 Tu Saldo: {mochila.dinero} ₽', 52)}║")
            print(" ╟" + "─" * 52 + "╢")
            print(f" ║{ajustar_ancho('   Nº  │ ARTÍCULO             │ PRECIO', 52)}║")
            print(" ╟" + "─" * 52 + "╢")

            catalogo = list(OBJETOS.values())
            for i, objeto in enumerate(catalogo, start=1):
                estado_compra = "💲" if mochila.dinero >= objeto.precio else "🔒"
                fila_prod = (
                    f"  [{i:<2}] │ {objeto.nombre:<20} │ "
                    f"{estado_compra} {objeto.precio:>5} ₽"
                )
                print(f" ║{ajustar_ancho(fila_prod, 52)}║")

            print(" ╟" + "─" * 52 + "╢")
            print(f" ║{ajustar_ancho('  [X]  │ 🔙 Cancelar compra', 52)}║")
            print(" ╚" + "═" * 52 + "╝")

            op = input(" 👉 Elige un objeto: ").strip().lower()
            if op == "x":
                continue

            try:
                selec = int(op)
                if not 1 <= selec <= len(catalogo):
                    print(" ⚠️  Número de objeto fuera de rango.")
                    continue

                objeto_elegido = catalogo[selec - 1]
                if mochila.dinero < objeto_elegido.precio:
                    faltante = objeto_elegido.precio - mochila.dinero
                    print(
                        f" 💸 No tienes suficientes pokémonedas para {objeto_elegido.nombre} "
                        f"(cuesta {objeto_elegido.precio} ₽ y te faltan {faltante} ₽)."
                    )
                    continue

                max_unidades = mochila.dinero // objeto_elegido.precio
                cantidad = int(
                    input(
                        f" 🔢 ¿Cuántas unidades de {objeto_elegido.nombre} "
                        f"quieres? (Máx. {max_unidades}): "
                    )
                )
                TiendaPokemon.comprar(mochila, objeto_elegido.identificador, cantidad)
            except ValueError:
                print(" ❌ Debes ingresar un número válido.")
            continue

        # --- MODO B: MOCHILA FUERA DE COMBATE ---
        print("  [1] ✨ Usar un objeto  |  [X] 🔙 Cerrar mochila")
        op = input("\n 👉 Elige una opción: ").strip().lower()

        if op == "x":
            return
        if op != "1":
            print(" ❌ Opción no válida. Elige 1 o X.")
            continue

        disponibles = [(obj, count) for obj, count in items_actuales if count > 0]
        if not disponibles:
            print(" 📭 No tienes objetos disponibles para usar.")
            continue

        print("\n" + " ╔" + "═" * 48 + "╗")
        print(f" ║{ajustar_ancho('  🎒 USAR OBJETO DE MOCHILA', 48)}║")
        print(" ╠" + "═" * 48 + "╣")
        print(f" ║{ajustar_ancho('   Nº  │ OBJETO               │ CANTIDAD', 48)}║")
        print(" ╟" + "─" * 48 + "╢")

        for i, (objeto, cantidad) in enumerate(disponibles, start=1):
            fila_obj = f"  [{i:<2}] │ {objeto.nombre:<20} │ 📦 x{cantidad:<3}"
            print(f" ║{ajustar_ancho(fila_obj, 48)}║")

        print(" ╟" + "─" * 48 + "╢")
        print(f" ║{ajustar_ancho('  [X]  │ 🔙 Cancelar', 48)}║")
        print(" ╚" + "═" * 48 + "╝")

        op = input(" 👉 Elige un objeto: ").strip().lower()
        if op == "x":
            continue

        try:
            i = int(op)
            if not 1 <= i <= len(disponibles):
                print(" ⚠️  Número de objeto fuera de rango.")
                continue
            objeto = disponibles[i - 1][0]
        except ValueError:
            print(" ❌ Debes ingresar un número válido.")
            continue

        objetivo = None
        if objeto.requiere_objetivo:
            objetivo = _elegir_objetivo_mochila(equipo)
            if objetivo is None:
                continue

        consumido, _ = objeto.usar(
            {
                "equipo": equipo,
                "mochila": mochila,
                "objetivo": objetivo,
            }
        )
        if consumido:
            mochila.quitar(objeto.identificador)
        else:
            imprimir_con_retraso(f" ⚠️  No se pudo usar {objeto.nombre} en este momento.")


def _elegir_objetivo_mochila(equipo):
    '''Permite elegir un Pokémon del equipo como objetivo de un objeto.

    Args:
        equipo (Equipo): Equipo activo del entrenador.

    Returns:
        Pokemon | None: Pokémon elegido o `None` si el equipo está vacío.
    '''
    if not equipo.pokemon:
        return None

    for indice, pokemon in enumerate(equipo.pokemon, start=1):
        estado = "💀" if pokemon.salud_actual <= 0 else "❤️"
        print(
            f" [{indice}] {estado} {pokemon.nombre_visible} "
            f"PS {pokemon.salud_actual}/{pokemon.salud_maxima}"
        )

    while True:
        entrada = input(" 👉 Elige el Pokémon objetivo: ").strip()
        if entrada.isdigit():
            indice = int(entrada) - 1
            if 0 <= indice < len(equipo.pokemon):
                return equipo.pokemon[indice]
        print(" ❌ Opción no válida.")


def zona_segura(equipo, mochila, nombre_entrenador: str = "Entrenador"):
    '''Muestra el menú de servicios del Pueblo (Centro, PC, Tienda, Mochila, Gimnasio).

    Args:
        equipo (Equipo): Equipo del entrenador.
        mochila (Mochila): Mochila y dinero del entrenador.
        nombre_entrenador (str): Nombre del entrenador.

    Returns:
        str | None: `"fin"` si se inicia el desafío del líder, o `None`.
    '''
    while True:
        print("\n" + " ╔" + "═" * 50 + "╗")
        print(f" ║{ajustar_ancho('  🏘️  PUEBLO DE KANTO · SERVICIOS', 50)}║")
        print(" ╠" + "═" * 50 + "╣")
        print(f" ║{ajustar_ancho('  [1] 🏥 Centro Pokémon (Curar equipo)', 50)}║")
        print(f" ║{ajustar_ancho('  [2] 💻 PC de Bill (Almacenamiento)', 50)}║")
        print(f" ║{ajustar_ancho('  [3] 🏪 Tienda Pokémon (Comprar)', 50)}║")
        print(f" ║{ajustar_ancho('  [4] 🎒 Mochila (Objetos y Evolución)', 50)}║")
        print(f" ║{ajustar_ancho('  [5] 🏅 Gimnasio Plateada · Brock', 50)}║")
        print(" ╟" + "─" * 50 + "╢")
        print(f" ║{ajustar_ancho('  [X] 🔙 Volver al menú principal', 50)}║")
        print(" ╚" + "═" * 50 + "╝")

        op = input(" 👉 ¿A dónde deseas ir?: ").strip().lower()

        if op == "1":
            CentroPokemon.curar(equipo)
        elif op == "2":
            gestionar_equipo(equipo)
        elif op == "3":
            gestionar_mochila(equipo, mochila, en_tienda=True)
        elif op == "4":
            gestionar_mochila(equipo, mochila)
        elif op == "5":
            desafiar_lider_gimnasio(nombre_entrenador, equipo, mochila)
            return "fin"
        elif op == "x":
            return
        else:
            print(" ❌ Opción no válida. Elige entre 1 y 5, o X.")


def desafiar_lider_gimnasio(nombre_entrenador: str, equipo, mochila) -> bool:
    '''Inicia el combate contra Brock en el Gimnasio Plateada.

    Args:
        nombre_entrenador (str): Nombre del entrenador jugador.
        equipo (Equipo): Equipo activo del jugador.
        mochila (Mochila): Mochila del jugador.

    Returns:
        bool: Resultado del combate contra el líder.
    '''
    lider = LiderGimnasio(
        nombre="Brock",
        equipo=[Pokemon("Geodude", 3)],
        gimnasio="Gimnasio Plateada",
        medalla="Medalla Roca",
    )
    return combatir_entrenador(equipo, mochila, lider, nombre_entrenador)


def menu_rutas(nombre_entrenador: str, equipo, mochila) -> None:
    '''Muestra el mapa de rutas de Kanto y lanza encuentros salvajes o de NPC.

    Args:
        nombre_entrenador (str): Nombre del entrenador.
        equipo (Equipo): Equipo activo del jugador.
        mochila (Mochila): Mochila del jugador.
    '''
    if not any(p.salud_actual > 0 for p in equipo.pokemon):
        print("\n 💀 Todos tus Pokémon están debilitados. ¡Visita el Centro Pokémon!")
        return

    while True:
        print("\n" + " ╔" + "═" * 58 + "╗")
        print(f" ║{ajustar_ancho('  🗺️  MAPA DE KANTO · RUTAS Y ZONAS (GEN III)', 58)}║")
        print(" ╠" + "═" * 58 + "╣")
        print(f" ║{ajustar_ancho('   Nº  │ DESTINO / ZONA                   │ NIVELES', 58)}║")
        print(" ╟" + "─" * 58 + "╢")

        for i, ruta in enumerate(RUTAS, start=1):
            nivel_min, nivel_max = ruta["niveles"]
            nombre_ruta = ruta["nombre"]
            nombre_lower = nombre_ruta.lower()

            if "bosque" in nombre_lower:
                icono = "🌲"
            elif "cueva" in nombre_lower or "monte" in nombre_lower or "túnel" in nombre_lower:
                icono = "⛰️ "
            elif "mar" in nombre_lower or "isla" in nombre_lower or "espuma" in nombre_lower:
                icono = "🌊"
            elif "torre" in nombre_lower or "mansión" in nombre_lower or "central" in nombre_lower:
                icono = "🏛️ "
            elif "calle" in nombre_lower or "liga" in nombre_lower:
                icono = "🏆"
            else:
                icono = "🌿"

            zona_col = ajustar_ancho(f"{icono} {nombre_ruta}", 32)
            fila_ruta = f"  [{i:>2}] │ {zona_col} │ Nv. {nivel_min:>2}-{nivel_max:>2}"
            print(f" ║{ajustar_ancho(fila_ruta, 58)}║")

        print(" ╟" + "─" * 58 + "╢")
        print(f" ║{ajustar_ancho('  [X]  │ 🔙 Guardar el Mapa y volver', 58)}║")
        print(" ╚" + "═" * 58 + "╝")

        op_ruta = input(" 🧭 ¿A qué destino de Kanto deseas viajar?: ").strip().lower()
        if op_ruta == "x":
            return

        if not op_ruta.isdigit() or not 1 <= int(op_ruta) <= len(RUTAS):
            print(" ⚠️  Destino incorrecto. Elige una opción del mapa.")
            continue

        num_ruta = int(op_ruta)
        ruta = RUTAS[num_ruta - 1]
        imprimir_con_retraso(ruta["mensaje"])
        time.sleep(0.4)

        # 25 % de probabilidad de encuentro con Entrenador NPC; 75 % salvaje
        if random.random() < 0.25:
            especie_npc = _elegir_especie_npc(ruta.get("pool", []))
            nivel_min, nivel_max = ruta["niveles"]
            nivel_npc = random.randint(int(nivel_min), int(nivel_max))
            npc = EntrenadorNPC(
                random.choice(("Joven", "Cazabichos", "Entrenadora", "Montañero")),
                [Pokemon(especie_npc, nivel_npc)],
                recompensa=random.randint(300, 900) + nivel_npc * 20,
            )
            combatir_entrenador(equipo, mochila, npc, nombre_entrenador)
        else:
            salvaje = explorar_ruta(num_ruta)
            combatir_salvaje(equipo, mochila, salvaje, nombre_entrenador)
        return