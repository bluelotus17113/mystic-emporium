class_name Peces
extends RefCounted
## Lo que vive en el estanque. `hora` y `estacion` vacías = siempre. `peso` = lo fácil que
## es dar con él; `fuerza` 0..1 = lo que tira; `deja` = lo que suelta antes de volver al agua.

const RECOMPENSA: StringName = &"deco_pecera"
const PARA_RECOMPENSA: int = 8

const P: Dictionary = {
	&"mojarra": {"nombre": "Mojarra de Charco", "peso": 26.0, "fuerza": 0.1, "cm": [6, 14], "deja": GameEnums.ResourceType.ARCANE_WATER,
		"texto": "Vive ahí desde siempre y no piensa mudarse."},
	&"tenca": {"nombre": "Tenca de Barro", "peso": 16.0, "fuerza": 0.25, "cm": [18, 40], "deja": GameEnums.ResourceType.SPIRIT_ESSENCE,
		"texto": "Sabe a barro, huele a barro y es feliz."},
	&"carpa": {"nombre": "Carpa Pensativa", "hora": &"dia", "peso": 18.0, "fuerza": 0.35, "cm": [30, 62], "deja": GameEnums.ResourceType.ARCANE_WATER,
		"texto": "Mira el corcho como si fuera una pregunta."},
	&"perca": {"nombre": "Perca Rayada", "hora": &"dia", "peso": 13.0, "fuerza": 0.45, "cm": [20, 38], "deja": GameEnums.ResourceType.AMETHYST_FRAGMENT,
		"texto": "Las rayas son cinco. Las cuenta cada mañana."},
	&"alba": {"nombre": "Pez Alba", "hora": &"alba", "peso": 20.0, "fuerza": 0.3, "cm": [14, 26], "deja": GameEnums.ResourceType.ARCANE_WATER,
		"texto": "Se levanta antes que el sol, para verlo llegar."},
	&"brasa": {"nombre": "Brasa de Tarde", "hora": &"ocaso", "peso": 20.0, "fuerza": 0.5, "cm": [16, 30], "deja": GameEnums.ResourceType.SPIRIT_ESSENCE,
		"texto": "Calienta el agua a su paso. Los demás le siguen."},
	&"farolito": {"nombre": "Farolito", "hora": &"noche", "peso": 17.0, "fuerza": 0.3, "cm": [6, 12], "deja": GameEnums.ResourceType.SPIRIT_ESSENCE,
		"texto": "Se encendió solo una noche y no ha querido apagarse."},
	&"luna": {"nombre": "Luna de Agua", "hora": &"noche", "peso": 13.0, "fuerza": 0.45, "cm": [22, 44], "deja": GameEnums.ResourceType.MOON_DUST,
		"texto": "Algunas noches hay dos lunas en el estanque. Una es esta."},
	&"anguila": {"nombre": "Anguila Bostezo", "hora": &"noche", "peso": 11.0, "fuerza": 0.65, "cm": [48, 96], "deja": GameEnums.ResourceType.MOON_DUST,
		"texto": "Si la miras mucho rato, bostezas tú también."},
	&"petalo": {"nombre": "Pétalo", "estacion": CalendarManager.Season.SPRING, "peso": 13.0, "fuerza": 0.25, "cm": [8, 17], "deja": GameEnums.ResourceType.ARCANE_WATER,
		"texto": "Nadie sabe si cae de los cerezos o sube del agua."},
	&"libelulo": {"nombre": "Libélulo", "estacion": CalendarManager.Season.SUMMER, "peso": 13.0, "fuerza": 0.55, "cm": [10, 20], "deja": GameEnums.ResourceType.SPIRIT_ESSENCE,
		"texto": "Está a un salto de cambiar de oficio."},
	&"hojarasca": {"nombre": "Hojarasca", "estacion": CalendarManager.Season.AUTUMN, "peso": 13.0, "fuerza": 0.35, "cm": [12, 28], "deja": GameEnums.ResourceType.SPIRIT_ESSENCE,
		"texto": "Flota como una hoja. Es una hoja con opiniones."},
	&"carambano": {"nombre": "Carámbano", "estacion": CalendarManager.Season.WINTER, "peso": 13.0, "fuerza": 0.55, "cm": [15, 33], "deja": GameEnums.ResourceType.AMETHYST_FRAGMENT,
		"texto": "Cruje al nadar. En abril no lo encuentra nadie."},
	&"abisal": {"nombre": "Don Hondo", "peso": 4.0, "fuerza": 0.7, "cm": [40, 75], "deja": GameEnums.ResourceType.ABYSSAL_SALT,
		"texto": "Sube una vez al mes, a por noticias."},
	&"estrella": {"nombre": "Fugaz", "hora": &"noche", "peso": 2.5, "fuerza": 0.8, "cm": [18, 32], "deja": GameEnums.ResourceType.STAR_ASH,
		"texto": "Cayó una vez y le gustó. Pide un deseo antes de soltarlo."},
	&"abuelo": {"nombre": "El Abuelo", "peso": 1.2, "fuerza": 0.95, "cm": [120, 190], "deja": GameEnums.ResourceType.ETERNAL_FROST,
		"texto": "Lleva aquí más que el estanque. Hoy te ha dejado ganar."},
}
const HORAS: Dictionary = {&"alba": "al amanecer", &"dia": "de día", &"ocaso": "al atardecer", &"noche": "de noche"}
const ESTACIONES: Array[String] = ["en primavera", "en verano", "en otoño", "en invierno"]


static func hora() -> StringName:
	var h: float = CalendarManager.time_of_day * 24.0
	if h < 5.0 or h >= 21.0:
		return &"noche"
	return &"alba" if h < 9.0 else &"dia" if h < 18.0 else &"ocaso"


static func esta(id: StringName) -> bool:
	return P[id].get("hora", hora()) == hora() and int(P[id].get("estacion", CalendarManager.current_season)) == CalendarManager.current_season


## El que pica ahora. Los que aún no conoces se dejan ver un poco más.
static func uno() -> StringName:
	var hay: Array = P.keys().filter(esta)
	var pesa := func(id): return P[id].peso * (1.0 if AlbumManager.peces.has(String(id)) else 1.5)
	var t: float = randf() * hay.reduce(func(s, id): return s + pesa.call(id), 0.0)
	for id in hay:
		t -= pesa.call(id)
		if t < 0.0:
			return id
	return hay.back()


static func icono(id: StringName) -> Texture2D:
	return load("res://art/sprites/items/pez_%s.png" % id)


static func cuando(id: StringName) -> String:
	var l: Array = []
	if P[id].has("hora"):
		l.append(HORAS[P[id].hora])
	if P[id].has("estacion"):
		l.append(ESTACIONES[P[id].estacion])
	return "Sale " + " y ".join(l) if not l.is_empty() else "Sale a cualquier hora" if P[id].peso > 10.0 else "Se deja ver muy poco"
