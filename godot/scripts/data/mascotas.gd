class_name Mascotas
## Las mascotas del refugio. El dibujo (mascota_<id>.png) sale de tools/personajes/criaturas.py
## con las mismas filas que el gato de la casa, así que todas saben hacer lo mismo.

## genio: lo que más le gusta hacer. trae: lo que puede aparecer por la mañana.
const M: Dictionary = {
	&"gato": {"nombre": "Canela", "especie": "El gato de la casa", "coste": 0, "voz": &"gato", "tono": 1.0,
		"genio": &"", "trae": [], "dice": "Estaba aquí antes que la tienda. La tienda es suya y te la presta."},
	&"ceniza": {"nombre": "Ceniza", "especie": "Gato gris", "coste": 800, "voz": &"gato", "tono": 0.88,
		"genio": &"dormir", "trae": [&"hierba_lunar", &"mena_hierro"], "dice": "Duerme donde más estorba, siempre con muy buena educación."},
	&"medianoche": {"nombre": "Medianoche", "especie": "Gato negro", "coste": 800, "voz": &"gato", "tono": 1.12,
		"genio": &"cazar", "trae": [&"hierba_lunar", &"cristal_cuarzo"], "dice": "Dicen que da suerte si se te cruza. Se te cruza muchísimo."},
	&"perro": {"nombre": "Bollo", "especie": "Cachorro", "coste": 2000, "voz": &"mascota_perro", "tono": 1.0,
		"genio": &"seguir", "trae": [&"madera_arcana", &"flor_sol"], "dice": "Trae palos. Alguno es madera arcana, y no sabe cuál."},
	&"conejo": {"nombre": "Nube", "especie": "Conejo de luna", "coste": 5000, "voz": &"mascota_suave", "tono": 1.25,
		"genio": &"jugar", "trae": [&"flor_sol", &"polvo_lunar"], "dice": "Salta más alto las noches claras. Nadie le ha explicado por qué."},
	&"zorro": {"nombre": "Brasa", "especie": "Zorro", "coste": 12000, "voz": &"mascota_suave", "tono": 0.95,
		"genio": &"cazar", "trae": [&"champinon_sangrante", &"raiz_mandragora"], "dice": "Conoce todos los atajos del bosque y no piensa contártelos."},
	&"mapache": {"nombre": "Tunante", "especie": "Mapache", "coste": 30000, "voz": &"mascota_suave", "tono": 0.75,
		"genio": &"lavarse", "trae": [&"resina_encantada", &"cristal_cuarzo"], "dice": "Lava todo lo que encuentra. También lo que no era suyo."},
	&"dragon": {"nombre": "Chispa", "especie": "Dragón de bolsillo", "coste": 150000, "voz": &"mascota_dragon", "tono": 1.0,
		"genio": &"dormir", "trae": [&"polvo_estrella", &"escama_dragon"], "dice": "Cabe en una tetera. Lo descubrió por su cuenta."},
}


static func hoja(id: StringName) -> Texture2D:
	return load("res://art/sprites/characters/%s.png" % ("cat_anim" if id == &"gato" else "mascota_%s" % id))


## Sentada y mirando al frente, para fichas y menús.
static func retrato(id: StringName) -> AtlasTexture:
	var a := AtlasTexture.new()
	a.atlas = hoja(id)
	a.region = Rect2(10, 7 * 64 + 6, 52, 52)
	return a


static var _trajes: Dictionary = {}

## Las animaciones del gato, recortadas de la hoja de otra mascota.
static func vestir(id: StringName, del_gato: SpriteFrames) -> SpriteFrames:
	if id == &"gato":
		return del_gato
	if not _trajes.has(id):
		var sf: SpriteFrames = del_gato.duplicate()
		for anim in sf.get_animation_names():
			for i in sf.get_frame_count(anim):
				var a: AtlasTexture = del_gato.get_frame_texture(anim, i).duplicate()
				a.atlas = hoja(id)
				sf.set_frame(anim, i, a, del_gato.get_frame_duration(anim, i))
		_trajes[id] = sf
	return _trajes[id]
