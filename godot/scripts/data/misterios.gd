class_name Misterios
extends RefCounted
## Clientes que no saben qué pedir: cuentan lo que les pasa y quien juega elige.
## `vale` = lo que lo arregla (con una basta). `pista` sale si se les pide que se expliquen.

const M: Dictionary = {
	&"mar": {"dice": "No duermo desde que oigo el mar. Vivo a tres días de la costa.",
		"pista": "Algo que calme. Si huele a noche, mejor.",
		"vale": [&"hierba_lunar", &"balsamo_lunar", &"incienso_espiritual", &"te_dorado", &"farol_cienaga"],
		"bien": "Huele a dormir. Ya ni me acuerdo de las olas."},
	&"frio": {"dice": "Tengo los pies fríos desde el martes. Del martes de hace un año.",
		"pista": "Calor. Del que sea: de sol, de brasa o de dragón.",
		"vale": [&"flor_sol", &"ascua_dormida", &"calientamanos", &"pergamino_fuego", &"amuleto_fenix", &"corazon_magmatico"],
		"bien": "¡Los noto! ¡Diez dedos! Bueno, nueve. Siempre fueron nueve."},
	&"sombra": {"dice": "Mi sombra llega tarde a todas partes. Ayer cené sin ella.",
		"pista": "O le das prisa a ella, o me consigues otra de repuesto.",
		"vale": [&"ortiga_sombria", &"pocion_velocidad", &"pergamino_celeridad", &"botas_velocidad", &"esencia_sombra", &"elixir_sombrio", &"capa_sombria"],
		"bien": "Mírala, qué puntual. Hasta saluda."},
	&"carta": {"dice": "Quiero escribirle a alguien y no me salen las palabras.",
		"pista": "A lo mejor el problema es con qué escribo. O en qué.",
		"vale": [&"pergamino_blanco", &"tinta_arcana", &"tinta_celestial", &"pluma_grifo"],
		"bien": "«Querida Ana.» ¡Ya llevo dos!"},
	&"sotano": {"dice": "En mi sótano hay una oscuridad que no se va con velas.",
		"pista": "Necesito una luz que no se apague de un soplido.",
		"vale": [&"flor_sol", &"farolillo_cienaga", &"farol_cienaga", &"linterna_eterna", &"esencia_luz", &"amuleto_proteccion"],
		"bien": "Ya veo el fondo. Había un sofá. ¡Tengo un sofá!"},
	&"visita": {"dice": "Mi suegra viene a comer. Quiero que por una vez sea una tarde bonita.",
		"pista": "Algo para poner en la mesa. De comer, de beber o de mirar.",
		"vale": [&"te_dorado", &"pan_bellota", &"infusion_escarcha", &"rosa_desierto", &"flor_sol", &"corona_otono"],
		"bien": "Con esto se queda hasta la cena. Ay. Se queda hasta la cena."},
	&"perdido": {"dice": "Me pierdo hasta en mi casa, y solo tiene un pasillo.",
		"pista": "Algo que sepa por dónde se va. O que lo brille por el suelo.",
		"vale": [&"polvo_lunar", &"amuleto_bellota", &"brujula_magica", &"carta_isla", &"mapa_tesoro", &"mapa_constelaciones", &"polvo_estrella"],
		"bien": "Entonces la puerta era… ¡esa! Gracias. Hasta ahora. No, por ahí no."},
	&"sopa": {"dice": "La sopa me ha mirado. Y luego me la he comido.",
		"pista": "La barriga. Es la barriga. Algo que cure, y pronto.",
		"vale": [&"antidoto", &"pocion_curacion_menor", &"pocion_curacion_mayor", &"elixir_vida", &"hierba_lunar"],
		"bien": "Ya no me habla. La sopa, digo."},
	&"tarro": {"dice": "Hay un tarro que no consigo abrir. Llevamos tres semanas.",
		"pista": "O más fuerza yo, o menos tarro él.",
		"vale": [&"aceite_bestia", &"pocion_fuerza", &"pocion_fuerza_mayor", &"brazalete_fuerza", &"martillo_obsidiana"],
		"bien": "¡Clac! Eran pepinillos. No me gustan los pepinillos."},
	&"llave": {"dice": "He cerrado la puerta con la llave dentro. Y a mi primo también.",
		"pista": "Entrar sin llave, o que la puerta deje de importar.",
		"vale": [&"llave_maestra", &"pergamino_teleport", &"daga_encantada", &"aceite_bestia", &"martillo_obsidiana"],
		"bien": "Abierta. Mi primo dice que estaba muy a gusto."},
	&"desvan": {"dice": "En el desván alguien suspira cada vez que me río.",
		"pista": "No quiero echarlo. Quiero que nos llevemos bien.",
		"vale": [&"esencia_espiritual", &"incienso_espiritual", &"polvo_espectro", &"baston_espiritual", &"amuleto_proteccion"],
		"bien": "Se ha reído él también. Da un poco más de miedo, pero qué ilusión."},
	&"lluvia": {"dice": "Cada vez que canto, llueve. Y el sábado canto al aire libre.",
		"pista": "Un poco de sol de bolsillo. O mandar yo en las nubes.",
		"vale": [&"flor_sol", &"esfera_vientos", &"cetro_tormenta", &"rayo_cristalizado", &"pergamino_rayo"],
		"bien": "La, la, la… ¡Ni una gota! ¡Vendré a cantarte!"},
	&"anillo": {"dice": "Voy a pedirle matrimonio, y no tengo nada que brille.",
		"pista": "Que brille. Con eso me vale: lo importante lo digo yo.",
		"vale": [&"cristal_cuarzo", &"cuarzo_purificado", &"fragmento_amatista", &"plata_pura", &"lingote_plata", &"oro_elfico", &"lingote_oro", &"polvo_estrella", &"anillo_sabiduria", &"lagrima_hada"],
		"bien": "Se ve mi cara en él. Estoy llorando. Qué bien me queda."},
	&"planta": {"dice": "Mi planta no crece. Y eso que le leo poesía.",
		"pista": "Más de beber y menos de leer, supongo.",
		"vale": [&"agua_arcana", &"savia_ancestral", &"polvo_hueso", &"flor_sol", &"esencia_luz"],
		"bien": "Ha echado una hoja. Le voy a leer el final."},
	&"examen": {"dice": "Mañana tengo examen, y lo que leo me sale por la otra oreja.",
		"pista": "Algo que ayude a pensar. O más tiempo, si tienes.",
		"vale": [&"pocion_mana", &"libro_hechizos", &"anillo_sabiduria", &"casco_runico", &"tomo_astral", &"reloj_arena_tiempo", &"pergamino_blanco"],
		"bien": "¡La capital de Nimbor es Nimbor! ¡Lo sabía!"},
	&"calor": {"dice": "Tengo tanto calor que anoche dormí en el pozo.",
		"pista": "Algo fresquito. Si cruje, mejor.",
		"vale": [&"agua_arcana", &"flor_hielo", &"infusion_escarcha", &"pergamino_hielo", &"corona_escarcha"],
		"bien": "Aaah. Devuelvo el pozo, entonces."},
	&"tostada": {"dice": "Se me ha caído la tostada siete veces. Siempre por el lado de la miel.",
		"pista": "Suerte. O que se pegue ella a mí y no al suelo.",
		"vale": [&"resina_encantada", &"amuleto_bellota", &"talisman_suerte", &"amuleto_fenix", &"pluma_grifo"],
		"bien": "Octava tostada… ¡De pie! ¡Ha caído de pie!"},
}

## Lo que dicen cuando no era eso. Lo pagan igual.
const NO_ERA: Array[String] = [
	"No era eso, pero me has hecho reír. Me lo quedo.",
	"Pues lo pondré en la repisa. Queda mejor que el problema.",
	"Sigue igual, pero ahora tengo esto. Salgo ganando.",
	"Mi madre preguntará para qué es. Le diré que es un secreto.",
]


## El misterio que se le puede arreglar hoy a alguien, o &"" si no hay ninguno.
static func uno(puede: Callable, menos: Array) -> StringName:
	var l: Array = M.keys().filter(func(m): return m not in menos and M[m].vale.any(puede))
	return &"" if l.is_empty() else l.pick_random()


static func acierta(m: StringName, item: ItemData) -> bool:
	return item != null and item.id in M[m].vale


## Partido por la mitad, para que el bocadillo no cruce media sala.
static func en_dos(t: String) -> String:
	if t.length() < 34:
		return t
	var k: int = t.find(" ", t.length() / 2)
	return t if k < 0 else t.left(k) + "\n" + t.substr(k + 1)
