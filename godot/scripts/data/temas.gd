class_name Temas
extends RefCounted
## El tema del escaparate: con las vitrinas a juego, se acerca otra gente y pide otras cosas.
## El primero de `cosas` es el que lo dibuja y se consigue desde el principio.

const T: Dictionary = {
	&"luna": {"nombre": "Luna", "viene": "gente de la noche",
		"cosas": [&"hierba_lunar", &"polvo_lunar", &"balsamo_lunar", &"incienso_espiritual", &"polvo_estrella", &"tinta_celestial",
			&"mapa_constelaciones", &"amuleto_constelacion", &"polvo_constelaciones", &"espada_astral", &"armadura_celestial", &"tomo_astral", &"ceniza_estelar"],
		"gente": [&"npc_elfo_oscuro", &"npc_vampiro", &"npc_hombre_lobo", &"npc_fantasma", &"npc_bardo", &"npc_esqueleto"]},
	&"fuego": {"nombre": "Fuego", "viene": "herreros, cocineros y algún diablillo",
		"cosas": [&"flor_sol", &"pergamino_fuego", &"ascua_dormida", &"calientamanos", &"fragmento_obsidiana", &"vidrio_obsidiana",
			&"martillo_obsidiana", &"nucleo_obsidiana", &"amuleto_fenix", &"corazon_magmatico", &"escudo_dragon", &"escama_dragon"],
		"gente": [&"npc_enano_forjador", &"npc_cocinero", &"npc_demonio_menor", &"npc_genio", &"npc_orco_mercenario"]},
	&"bosque": {"nombre": "Bosque", "viene": "quien vive entre árboles",
		"cosas": [&"ortiga_sombria", &"bellota_vieja", &"amuleto_bellota", &"pan_bellota", &"hoja_dorada", &"te_dorado", &"corona_otono",
			&"resina_encantada", &"raiz_mandragora", &"pasta_mandragora", &"arco_cazador", &"lanza_elfica", &"savia_ancestral"],
		"gente": [&"npc_druida", &"npc_elfo_bosque", &"npc_hada_visitante", &"npc_halfling", &"npc_aldeano"]},
	&"viaje": {"nombre": "Aventura", "viene": "quien tiene un dragón pendiente",
		"cosas": [&"mena_hierro", &"antidoto", &"pocion_curacion_menor", &"lingote_hierro", &"pocion_fuerza", &"pocion_resistencia", &"daga_encantada",
			&"mapa_tesoro", &"brujula_magica", &"botas_velocidad", &"brazalete_fuerza", &"pocion_curacion_mayor", &"escudo_bendecido", &"armadura_wyvern"],
		"gente": [&"npc_aventurero_novato", &"npc_aventurero_veterano", &"npc_caballero", &"npc_paladin", &"npc_pirata", &"npc_orco_mercenario"]},
	&"saber": {"nombre": "Saber", "viene": "gente con gafas y preguntas",
		"cosas": [&"agua_arcana", &"pergamino_blanco", &"tinta_arcana", &"pocion_mana", &"pergamino_hielo", &"pergamino_fuego", &"pergamino_rayo",
			&"pluma_grifo", &"libro_hechizos", &"anillo_sabiduria", &"casco_runico", &"tomo_astral", &"reloj_arena_tiempo"],
		"gente": [&"npc_mago_iniciado", &"npc_anciano_sabio", &"npc_periodista", &"npc_nino_curioso", &"npc_archimago", &"npc_inspector"]},
	&"joya": {"nombre": "Joyas", "viene": "la corte, y quien la sigue de cerca",
		"cosas": [&"cristal_cuarzo", &"cuarzo_purificado", &"fragmento_amatista", &"plata_pura", &"lingote_plata", &"oro_elfico", &"lingote_oro",
			&"anillo_sabiduria", &"talisman_suerte", &"amuleto_constelacion", &"corona_escarcha", &"corona_runica", &"lagrima_hada"],
		"gente": [&"npc_comerciante", &"npc_ladron", &"npc_princesa", &"npc_principe", &"npc_reina", &"npc_rey"]},
}


static func casa(tema: StringName, item: ItemData) -> bool:
	return tema != &"" and item != null and item.id in T[tema].cosas
