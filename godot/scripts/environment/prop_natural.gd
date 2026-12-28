class_name PropNatural
extends Node2D
## Props de suelo del Patio Natural: rocas, arbustos, setas, mojones, troncos y
## pacas. Son decorado, pero se apuntan al grid de construcción, así que se
## pueden mover, copiar y demoler con las herramientas normales — igual que los
## árboles y los faroles.
##
## Existe como clase propia (en vez de un Sprite2D suelto) para que el tamaño,
## la escala y la colisión de cada tipo vivan en UN sitio, y el prop que compras
## en el menú sea idéntico al que ya estaba en el patio.

## tipo -> [textura, escala, bloquea el paso, ancho del colisionador]
const TIPOS: Dictionary = {
	&"roca":    ["res://art/sprites/environment/biome_rock.png", 1.5, true, 0.55],
	&"arbusto": ["res://art/sprites/minish_objects/bush.png", 1.7, true, 0.5],
	&"seta":    ["res://art/sprites/minish_objects/mushroom_red.png", 1.4, false, 0.0],
	&"paja":    ["res://art/sprites/minish_objects/hay_bale.png", 1.7, true, 0.5],
	&"mojon":   ["res://art/sprites/environment/decoration_stone_cairn.png", 1.7, true, 0.5],
	&"tronco":  ["res://art/sprites/environment/decoration_fallen_log.png", 1.7, true, 0.5],
}
## Ficha del menú de construcción con la que se registra en el grid. La copia
## necesita un id que exista en el catálogo; cuatro reusan la decoración que ya
## había para no duplicar entradas en el menú.
const FICHA: Dictionary = {
	&"roca": &"deco_prop_roca",
	&"arbusto": &"deco_prop_arbusto",
	&"seta": &"deco_mushroom",
	&"paja": &"deco_haybale",
	&"mojon": &"deco_stone_cairn",
	&"tronco": &"deco_fallen_log",
}

@export var tipo: StringName = &"roca"


func _ready() -> void:
	var datos: Array = TIPOS.get(tipo, TIPOS[&"roca"])
	var tex: Texture2D = load(datos[0])
	if tex == null:
		return
	var k: float = datos[1]
	var s := Sprite2D.new()
	s.texture = tex
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2(k, k)
	s.offset = Vector2(0, -tex.get_height() * 0.5 + 4)
	if tipo == &"arbusto":
		s.material = SeasonFX.material_follaje(false)
	add_child(s)
	add_to_group("natural_visual")
	add_to_group(SunShadows.GRUPO)
	# Las setas no bloquean: son pequeñas y molesta chocar con ellas.
	if datos[2]:
		SolidBase.attach(self, Vector2(tex.get_width() * k * datos[3], 12.0),
				Vector2(0, -2))


static func ficha_de(t: StringName) -> StringName:
	return FICHA.get(t, &"")
