class_name CharShadow
## Sombra "blob" bajo los personajes: elipse generada en runtime
## (sin assets). Hace que los pies "pisen" el suelo en vez de flotar.

const GRUPO: StringName = &"char_shadow"
const BASE := Vector2(0, -2)
const PLANA := Color(0.05, 0.03, 0.08, 0.35)

static var _tex_cache: Texture2D = null


static func attach(body: Node2D, width: float = 22.0) -> void:
	if body == null or body.get_node_or_null("BlobShadow") != null:
		return
	# El cuerpo se queda en z=0 para que el y-sort lo ordene junto a árboles,
	# estaciones y demás props (poder caminar por detrás/delante). La sombra
	# igual queda debajo del personaje gracias a show_behind_parent.
	var s := Sprite2D.new()
	s.name = "BlobShadow"
	s.texture = _tex()
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	# textura 32x32 → escalar a elipse (ancho x ~40% de alto)
	s.scale = Vector2(width / 32.0, width * 0.42 / 32.0)
	s.modulate = PLANA
	s.position = BASE  # bajo los pies (los frames de walk llevan los pies ~3px más arriba)
	s.show_behind_parent = true
	s.z_index = -1
	# SunShadows la reorienta con el sol mientras el personaje esté en el patio.
	# Se guarda el ancho porque de la escala ya deformada no se puede recuperar.
	s.set_meta(&"ancho", width)
	s.add_to_group(GRUPO)
	body.add_child(s)


## Devuelve la sombra a su forma plana de interior.
static func aplanar(s: Sprite2D) -> void:
	var w: float = float(s.get_meta(&"ancho", 22.0))
	s.scale = Vector2(w / 32.0, w * 0.42 / 32.0)
	s.rotation = 0.0
	s.position = BASE
	s.modulate = PLANA


## La estira según el sol partiendo SIEMPRE del blob plano.
##
## Aquí no vale el método de los props (girar el óvalo hacia el sol). La sombra
## de un personaje ya está aplanada a 0.42 de alto para leerse como suelo; si
## además se gira, con el sol alto —que apunta casi recto hacia abajo— el óvalo
## de 22×9 queda de pie y se ve una barra vertical, no un cuerpo.
##
## En vez de girar, se estira cada eje por separado: a lo ancho con la
## componente horizontal del sol y, mucho menos (0.45), a lo alto con la
## vertical, que ya viene comprimida por la perspectiva cenital. Sin rotación,
## así que nunca puede quedarse de pie.
const APLANADO: float = 0.42
const FRENO_VERTICAL: float = 0.45


static func al_sol(s: Sprite2D, dir: Vector2, largo_mult: float, fuerza: float) -> void:
	var w: float = float(s.get_meta(&"ancho", 22.0))
	var ex: float = 1.0 + largo_mult * absf(dir.x)
	var ey: float = 1.0 + largo_mult * absf(dir.y) * FRENO_VERTICAL
	s.scale = Vector2(w * ex / 32.0, w * APLANADO * ey / 32.0)
	s.rotation = 0.0
	# El desplazamiento sigue al sol, con la Y comprimida igual que el óvalo:
	# así el extremo cercano se queda sobre los pies.
	s.position = BASE + Vector2(dir.x, dir.y * APLANADO) * w * largo_mult * 0.5
	s.modulate = Color(PLANA.r, PLANA.g, PLANA.b, lerpf(0.30, 0.46, fuerza))


## Disco de borde duro: con un degradado, la sombra era lo único borroso de la escena.
static func _tex() -> Texture2D:
	if _tex_cache != null:
		return _tex_cache
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			if Vector2(x - 15.5, y - 15.5).length() <= 16.0:
				img.set_pixel(x, y, Color.WHITE)
	_tex_cache = ImageTexture.create_from_image(img)
	return _tex_cache
