#!/usr/bin/env python3
"""Fichas de lo que da la isla: ingredientes, recetas y pedidos. Reescribe siempre los mismos ficheros."""
import pathlib

D = pathlib.Path(__file__).resolve().parents[1] / "godot/data"
# id: nombre, descripción, categoría, valor, tier
ITEMS = {
    "bellota_vieja": ("Bellota Vieja", "Cayó de un roble que ya era viejo cuando se fundó la villa.", 0, 30, 2),
    "flor_hielo": ("Flor de Hielo", "Solo se abre en la cordillera, y no se derrite en la mano.", 0, 36, 2),
    "farolillo_cienaga": ("Farolillo de Ciénaga", "Una seta que alumbra lo justo para no pisarla.", 0, 34, 2),
    "rosa_desierto": ("Rosa del Desierto", "Arena que un día decidió ser flor.", 0, 38, 2),
    "hoja_dorada": ("Hoja que no Cae", "Lleva en su rama más otoños de los que nadie recuerda.", 0, 40, 3),
    "ascua_dormida": ("Ascua Dormida", "Parece carbón. Acércala al oído y ronca.", 0, 46, 3),
    "infusion_escarcha": ("Infusión de Escarcha", "Se bebe caliente y refresca. Nadie ha sabido explicarlo.", 2, 84, 2),
    "pan_bellota": ("Pan de Bellota", "Pesa como una piedra y sabe a otoño.", 2, 112, 2),
    "farol_cienaga": ("Farol de Ciénaga", "No necesita aceite, solo que le hables de vez en cuando.", 2, 160, 3),
    "reloj_sol": ("Reloj de Sol", "De noche también da la hora, pero la de otro sitio.", 2, 158, 3),
    "amuleto_bellota": ("Amuleto de Bellota", "Para no perderse en el bosque. O para perderse a gusto.", 2, 86, 2),
    "tinta_cienaga": ("Tinta que Brilla", "Lo que escribas se podrá leer a oscuras.", 1, 80, 2),
    "carta_isla": ("Carta de la Isla", "Tiene los cuatro rumbos y un dragón, por costumbre.", 2, 232, 3),
    "esfera_vientos": ("Esfera de los Cuatro Vientos", "Dentro nieva, llueve, sopla y hace sol. A la vez.", 2, 340, 4),
    "te_dorado": ("Té de Hoja Dorada", "Sabe a la última tarde de las vacaciones.", 2, 140, 3),
    "calientamanos": ("Calientamanos", "Un ascua en una jaulita. Pide que la lleven en brazos.", 2, 162, 3),
    "corona_otono": ("Corona de Otoño", "Quien la lleva camina más despacio, y no le importa.", 2, 178, 3),
    "lacre_ascua": ("Lacre que Ronronea", "Solo deja abrir la carta a quien va dirigida.", 2, 128, 3),
}
# salida: estación (1 caldero, 2 forja, 3 encantamiento, 4 escriba), segundos, ingredientes, descripción
RECETAS = {
    "infusion_escarcha": (1, 9, {"flor_hielo": 1, "hierba_lunar": 2}, "Flor de hielo infusionada con hierba lunar."),
    "pan_bellota": (1, 12, {"bellota_vieja": 2, "agua_arcana": 1}, "Harina de bellota y agua del pozo."),
    "farol_cienaga": (2, 14, {"farolillo_cienaga": 2, "lingote_hierro": 1}, "Setas de luz en una jaula de hierro."),
    "reloj_sol": (2, 14, {"rosa_desierto": 2, "madera_arcana": 2}, "Rosa del desierto tallada sobre madera."),
    "amuleto_bellota": (3, 10, {"bellota_vieja": 1, "cristal_cuarzo": 2}, "Una bellota con un cristal dentro."),
    "tinta_cienaga": (4, 9, {"farolillo_cienaga": 1, "agua_arcana": 2}, "Farolillos machacados en agua arcana."),
    "carta_isla": (4, 16, {"tinta_cienaga": 1, "rosa_desierto": 1, "pergamino_blanco": 1}, "Un mapa que se lee de noche."),
    "esfera_vientos": (3, 22, {"bellota_vieja": 1, "flor_hielo": 1, "farolillo_cienaga": 1, "rosa_desierto": 1},
                       "Un poco de cada rumbo de la isla."),
    "te_dorado": (1, 11, {"hoja_dorada": 2, "agua_arcana": 2}, "Hojas doradas en agua del pozo, sin que hierva."),
    "calientamanos": (2, 14, {"ascua_dormida": 1, "lingote_hierro": 2}, "Una jaula de hierro para un ascua dormida."),
    "corona_otono": (3, 14, {"hoja_dorada": 2, "ascua_dormida": 1}, "Hojas que no caen, prendidas con un ascua."),
    "lacre_ascua": (4, 10, {"ascua_dormida": 1, "resina_encantada": 1}, "Resina fundida sobre un ascua."),
}
# salida: quién lo pide, cantidad, reputación mínima
PEDIDOS = {
    "infusion_escarcha": ("Alguien con mucha fiebre", 2, 10), "pan_bellota": ("Merienda para la escuela", 2, 15),
    "farol_cienaga": ("El farolero de la villa", 1, 30), "reloj_sol": ("Quien siempre llega tarde", 1, 30),
    "amuleto_bellota": ("Una excursión al bosque", 2, 15), "tinta_cienaga": ("Un diario secreto", 2, 20),
    "carta_isla": ("Una exploradora impaciente", 1, 45), "esfera_vientos": ("La academia, con urgencia", 1, 80),
    "te_dorado": ("La tertulia de los jueves", 2, 35), "calientamanos": ("Los del turno de noche", 1, 40),
    "corona_otono": ("La fiesta de la cosecha", 1, 50), "lacre_ascua": ("Correspondencia delicada", 2, 35),
}
CAB = '[gd_resource type="Resource" script_class="{c}" load_steps={n} format=3]\n\n[ext_resource type="Script" path="res://scripts/data/{s}.gd" id="1"]\n'
item = lambda i, k: f'[ext_resource type="Resource" path="res://data/items/{i}.tres" id="{k}"]\n'


def main():
    for i, (n, d, c, v, t) in ITEMS.items():
        (D / f"items/{i}.tres").write_text(
            CAB.format(c="ItemData", n=3, s="item_data")
            + f'[ext_resource type="Texture2D" path="res://art/sprites/items/{i}.png" id="2"]\n\n[resource]\nscript = ExtResource("1")\n'
            f'icon = ExtResource("2")\nid = &"{i}"\ndisplay_name = "{n}"\ndescription = "{d}"\nmax_stack = 99\ncategory = {c}\nbase_value = {v}\ntier = {t}\n')
    for o, (e, s, ing, d) in RECETAS.items():
        k = len(ing)
        (D / f"recipes/craft_{o}.tres").write_text(
            CAB.format(c="RecipeData", n=k + 3, s="recipe_data") + "".join(item(i, j + 2) for j, i in enumerate(ing)) + item(o, k + 2)
            + f'\n[resource]\nscript = ExtResource("1")\nid = &"craft_{o}"\ndisplay_name = "{ITEMS[o][0]}"\ndescription = "{d}"\n'
            f'ingredients = Array[ItemData]([{", ".join(f"ExtResource(\"{j + 2}\")" for j in range(k))}])\n'
            f'ingredient_quantities = Array[int]({list(ing.values())})\noutput_item = ExtResource("{k + 2}")\noutput_quantity = 1\n'
            f'crafting_time = {s}.0\nrequired_station_type = {e}\nunlocked_by_default = false\ntier = {ITEMS[o][4]}\n')
    for o, (n, q, rep) in PEDIDOS.items():
        t = ITEMS[o][4]
        (D / f"orders/ord_{o}.tres").write_text(
            CAB.format(c="OrderData", n=3, s="order_data") + item(o, 2)
            + f'\n[resource]\nscript = ExtResource("1")\nid = &"ord_{o}"\ndisplay_name = "{n}"\nrequested_item = ExtResource("2")\n'
            f'requested_quantity = {q}\ncoin_reward = {int(ITEMS[o][3] * q * (1 + t * .3))}\nreputation_reward = {t}\ntime_limit = 0.0\ntier = {t}\nmin_reputation = {rep}\n')
    print(len(ITEMS), "objetos,", len(RECETAS), "recetas,", len(PEDIDOS), "pedidos")


if __name__ == "__main__":
    main()
