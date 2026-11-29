'''Definición de rutas y zonas explorables de Kanto para Gen III.

Cada elemento de `RUTAS` representa una zona de exploración con:
  - `nombre` (str): Nombre de la ruta o lugar.
  - `niveles` (tuple[int, int]): Rango base `(mínimo, máximo)` de nivel.
  - `variacion_nivel` (int): Margen adicional de variación de nivel en la zona.
  - `peso_ruta` (int): Peso relativo de la ruta para selección o progresión.
  - `mensaje` (str): Texto narrativo al entrar a la zona.
  - `pool` (list[dict]): Especies disponibles con su `"especie"` y `"peso"` de aparición.
'''

# ============================================================
# KANTO — ZONAS EXPLORABLES, PESOS Y VARIACIÓN DE NIVEL
# ============================================================

RUTAS = [
    {
        "nombre": "Ruta 1 - Pueblo Paleta",
        "niveles": (2, 5),
        "variacion_nivel": 0,  # Zona inicial controlada (Nv. 2 a 5)
        "peso_ruta": 100,
        "mensaje": "\n🚶 Caminando en la hierba baja de la Ruta 1...\n",
        "pool": [
            # En Ruta 1 de FRLG, Pidgey y Rattata son los encuentros habituales
            {"especie": "Pidgey", "peso": 55},
            {"especie": "Rattata", "peso": 45},
        ],
    },
    {
        "nombre": "Bosque Verde",
        "niveles": (3, 7),
        "variacion_nivel": 1,  # Pequeña variación de ±1 nivel en encuentros destacados
        "peso_ruta": 90,
        "mensaje": "\n🌲 Adentrándote entre los árboles del Bosque Verde...\n",
        "pool": [
            {"especie": "Caterpie", "peso": 28},
            {"especie": "Weedle", "peso": 28},
            {"especie": "Metapod", "peso": 14},
            {"especie": "Kakuna", "peso": 14},
            {"especie": "Pidgey", "peso": 8},
            {"especie": "Rattata", "peso": 5},
            # Pikachu es el encuentro icónico de baja probabilidad en el Bosque Verde
            {"especie": "Pikachu", "peso": 3},
        ],
    },
    {
        "nombre": "Monte Moon (cueva)",
        "niveles": (10, 16),
        "variacion_nivel": 1,
        "peso_ruta": 75,
        "mensaje": "\n🌙 Tus pasos resuenan en la oscuridad del Monte Moon...\n",
        "pool": [
            {"especie": "Zubat", "peso": 35},
            {"especie": "Geodude", "peso": 25},
            {"especie": "Paras", "peso": 15},
            {"especie": "Sandshrew", "peso": 12},
            {"especie": "Jigglypuff", "peso": 8},
            # Clefairy es un encuentro raro emblemático del Monte Moon
            {"especie": "Clefairy", "peso": 5},
        ],
    },
    {
        "nombre": "Praderas de Kanto (Rutas 5-8)",
        "niveles": (10, 18),
        "variacion_nivel": 1,
        "peso_ruta": 70,
        "mensaje": "\n🌾 Cruzando las amplias praderas entre ciudades...\n",
        "pool": [
            {"especie": "Pidgeotto", "peso": 16},
            {"especie": "Oddish", "peso": 12},
            {"especie": "Bellsprout", "peso": 12},
            {"especie": "Meowth", "peso": 10},
            {"especie": "Mankey", "peso": 10},
            {"especie": "Ekans", "peso": 8},
            {"especie": "Nidoran♀", "peso": 7},
            {"especie": "Nidoran♂", "peso": 7},
            {"especie": "Venonat", "peso": 6},
            {"especie": "Growlithe", "peso": 3},
            {"especie": "Vulpix", "peso": 3},
            {"especie": "Abra", "peso": 1},  # Muy escurridizo/raro en pradera
        ],
    },
    {
        "nombre": "Costa Marina (Rutas 12-19)",
        "niveles": (14, 22),
        "variacion_nivel": 2,
        "peso_ruta": 65,
        "mensaje": "\n🌊 Cruzando las corrientes de la costa...\n",
        "pool": [
            {"especie": "Tentacool", "peso": 22},
            {"especie": "Magikarp", "peso": 18},
            {"especie": "Horsea", "peso": 11},
            {"especie": "Goldeen", "peso": 11},
            {"especie": "Krabby", "peso": 10},
            {"especie": "Psyduck", "peso": 7},
            {"especie": "Poliwag", "peso": 6},
            {"especie": "Shellder", "peso": 5},
            {"especie": "Slowpoke", "peso": 4},
            {"especie": "Seel", "peso": 3},
            {"especie": "Staryu", "peso": 2},
        ],
    },
    {
        "nombre": "Túnel Roca (cueva)",
        "niveles": (16, 24),
        "variacion_nivel": 2,
        "peso_ruta": 55,
        "mensaje": "\n🔦 Avanzas a ciegas por el Túnel Roca...\n",
        "pool": [
            {"especie": "Zubat", "peso": 28},
            {"especie": "Geodude", "peso": 26},
            {"especie": "Machop", "peso": 16},
            {"especie": "Onix", "peso": 14},
            {"especie": "Golbat", "peso": 10},
            {"especie": "Graveler", "peso": 6},
        ],
    },
    {
        "nombre": "Central de Energía",
        "niveles": (18, 25),
        "variacion_nivel": 2,
        "peso_ruta": 50,
        "mensaje": "\n⚡ Las chispas saltan por la abandonada Central de Energía...\n",
        "pool": [
            {"especie": "Magnemite", "peso": 25},
            {"especie": "Voltorb", "peso": 25},
            {"especie": "Pikachu", "peso": 18},
            {"especie": "Electrode", "peso": 12},
            {"especie": "Magneton", "peso": 11},
            {"especie": "Electabuzz", "peso": 9},
        ],
    },
    {
        "nombre": "Torre Pokémon",
        "niveles": (18, 25),
        "variacion_nivel": 1,
        "peso_ruta": 50,
        "mensaje": "\n👻 Un escalofrío te recorre al subir por la Torre Pokémon...\n",
        "pool": [
            {"especie": "Gastly", "peso": 45},
            {"especie": "Cubone", "peso": 25},
            {"especie": "Drowzee", "peso": 18},
            {"especie": "Haunter", "peso": 12},
        ],
    },
    {
        "nombre": "Mansión Pokémon",
        "niveles": (22, 30),
        "variacion_nivel": 2,
        "peso_ruta": 40,
        "mensaje": "\n🔥 Recorres las ruinas calcinadas de la Mansión Pokémon...\n",
        "pool": [
            {"especie": "Koffing", "peso": 22},
            {"especie": "Grimer", "peso": 22},
            {"especie": "Ponyta", "peso": 16},
            {"especie": "Growlithe", "peso": 11},
            {"especie": "Vulpix", "peso": 11},
            {"especie": "Weezing", "peso": 7},
            {"especie": "Muk", "peso": 7},
            {"especie": "Magmar", "peso": 4},
        ],
    },
    {
        "nombre": "Camino Victoria (cueva)",
        "niveles": (30, 38),
        "variacion_nivel": 2,
        "peso_ruta": 25,
        "mensaje": "\n⛰️ Subes el peligroso Camino Victoria...\n",
        "pool": [
            {"especie": "Golbat", "peso": 20},
            {"especie": "Onix", "peso": 18},
            {"especie": "Machoke", "peso": 14},
            {"especie": "Marowak", "peso": 12},
            {"especie": "Arbok", "peso": 11},
            {"especie": "Primeape", "peso": 10},
            {"especie": "Dugtrio", "peso": 5},
            {"especie": "Golem", "peso": 4},
        ],
    },
    {
        "nombre": "Meseta Índigo (Liga Pokémon)",
        "niveles": (38, 45),
        "variacion_nivel": 3,
        "peso_ruta": 10,
        "mensaje": "\n🏆 ¡Llegando a la Meseta épica de la Liga Pokémon!\n",
        "pool": [
            {"especie": "Arcanine", "peso": 10},
            {"especie": "Gyarados", "peso": 10},
            {"especie": "Nidoking", "peso": 9},
            {"especie": "Nidoqueen", "peso": 9},
            {"especie": "Machamp", "peso": 8},
            {"especie": "Rhydon", "peso": 8},
            {"especie": "Starmie", "peso": 8},
            {"especie": "Ninetales", "peso": 8},
            {"especie": "Alakazam", "peso": 6},
            {"especie": "Gengar", "peso": 6},
            {"especie": "Lapras", "peso": 5},
            {"especie": "Snorlax", "peso": 4},
            {"especie": "Charizard", "peso": 3},
            {"especie": "Blastoise", "peso": 3},
            {"especie": "Venusaur", "peso": 3},
            {"especie": "Dragonite", "peso": 2},
        ],
    },
]