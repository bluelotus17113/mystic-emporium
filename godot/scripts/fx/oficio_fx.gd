class_name OficioFx
extends Node2D
## Lo que se ve de una estación mientras fabrica: su propio movimiento, del color de lo
## que sale, y encima el dibujo del objeto con lo que lleva hecho.

const P: float = 2.0       ## un punto
const PASO: float = 0.05   ## se repinta a saltos, como el resto de animaciones
const BORDE := Color("2b1b35")
const RUNAS: Array = [["#.#", ".#.", "#.#"], ["###", "#.#", "#.."], [".#.", "###", ".#."], ["#..", "###", "..#"]]

static var _colores: Dictionary = {}

var alto: float = 40.0     ## dónde acaba el dibujo de la estación, hacia arriba
var _e: Workstation
var _t: float = 0.0
var _acum: float = 0.0


func _init(e: Workstation) -> void:
	_e = e
	z_index = 3
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func _process(delta: float) -> void:
	visible = _e._is_crafting
	_t += delta
	_acum += delta
	if visible and _acum >= PASO:
		_acum = 0.0
		queue_redraw()


## El color que más se nota del dibujo de un objeto.
static func color_de(i: ItemData) -> Color:
	if i == null or i.icon == null:
		return UIPalette.ARCANE
	if not _colores.has(i.id):
		var suma := Vector3.ZERO
		var peso: float = 0.001
		var im: Image = i.icon.get_image()
		if im.is_compressed():
			im.decompress()
		for y in range(0, im.get_height(), 2):
			for x in range(0, im.get_width(), 2):
				var c: Color = im.get_pixel(x, y)
				var w: float = c.a * c.s * c.s * c.v
				suma += Vector3(c.r, c.g, c.b) * w
				peso += w
		suma /= peso
		var sale := Color(suma.x, suma.y, suma.z)
		_colores[i.id] = Color.from_hsv(sale.h, clampf(sale.s, 0.35, 0.75), maxf(sale.v, 0.85))
	return _colores[i.id]


func _punto(x: float, y: float, c: Color, an: float = 1.0, al: float = 1.0) -> void:
	draw_rect(Rect2(Vector2(roundf(x / P), roundf(y / P)) * P, Vector2(an, al) * P), c)


## Entera casi todo el camino y se apaga al final.
static func _viva(k: float) -> float:
	return clampf((1.0 - k) * 4.0, 0.0, 1.0)


## Con su contorno, para que se vea sobre cualquier cosa.
func _luz(x: float, y: float, c: Color, an: float = 1.0, al: float = 1.0) -> void:
	_punto(x - P, y, Color(BORDE, c.a * 0.8), an + 2.0, al)
	_punto(x, y - P, Color(BORDE, c.a * 0.8), an, al + 2.0)
	_punto(x, y, c, an, al)


func _draw() -> void:
	if not _e._is_crafting or _e._current_recipe == null:
		return
	var item: ItemData = _e._current_recipe.output_item
	var c: Color = color_de(item)
	match _e.station_type:
		GameEnums.StationType.CAULDRON: _hervir(c)
		GameEnums.StationType.MYSTIC_FORGE: _chispas()
		GameEnums.StationType.SCRIBE_DESK: _paginas(c)
		GameEnums.StationType.ENCHANTING_TABLE: _runas(c)
		GameEnums.StationType.SUMMONING_CIRCLE: _columna(c)
		GameEnums.StationType.ASTRO_OBSERVATORY: _estrellas(c)
	if not Cartel.es_de(_e):
		_avance(item)


## El caldo se tiñe y sube a borbotones.
func _hervir(c: Color) -> void:
	for f in 5:
		var an: float = [8, 11, 12, 11, 8][f]
		_punto(-an * P * 0.5, -18 + f * P, Color(c, 0.55 + 0.12 * sin(_t * 5.0 + f)), an)
	for i in 8:
		var k: float = fposmod(_t * 0.55 + i * 0.381, 1.0)
		var g: float = 2.0 if k < 0.6 else 1.0
		_luz(sin(i * 2.4) * 14.0 + sin(_t * 3.0 + i) * 3.0, -18.0 - k * 34.0, Color(c.lightened(0.35), _viva(k)), g + 1.0, g + 1.0)


## Un golpe por segundo sobre el yunque.
func _chispas() -> void:
	var k: float = fposmod(_t, 1.0)
	if k < 0.15:
		_luz(18, 30, Color("fffbe0"), 8, 2)
	for i in 10:
		var v := Vector2(sin(i * 2.7 + floorf(_t)) * 44.0, -58.0 - 26.0 * absf(cos(i * 1.9)))
		var p: Vector2 = Vector2(26, 30) + v * k + Vector2(0, 95.0 * k * k)
		if k < 0.75:
			var c := Color("fff0a0").lerp(Color("ff7a30"), k / 0.75)
			if i % 2 == 0:
				_luz(p.x, p.y, c, 2.0, 2.0)
			else:
				_punto(p.x, p.y, c)
	for i in 4:   # y el hogar respira
		var h: float = fposmod(_t * 0.6 + i * 0.25, 1.0)
		_punto(sin(i * 3.1 + _t) * 9.0, 12.0 - h * 24.0, Color(1.0, 0.62, 0.25, 1.0 - h))


## Hojas que se levantan de la mesa, dando la vuelta.
func _paginas(c: Color) -> void:
	for i in 4:
		var k: float = fposmod(_t * 0.32 + i * 0.25, 1.0)
		var an: float = maxf(1.0, roundf(5.0 * absf(cos(_t * 2.2 + i * 1.3))))
		var x: float = sin(_t * 1.1 + i * 1.7) * 16.0
		var y: float = -8.0 - k * 38.0
		_luz(x - an, y, Color(Color("f6e4c0"), _viva(k)), an, 6)
		if an >= 4.0:
			for r in 2:
				_punto(x - an + P, y + (1 + r * 2) * P, Color(c.darkened(0.35), _viva(k)), an - 2.0)


## Runas en corro sobre el libro.
func _runas(c: Color) -> void:
	for i in 5:
		var a: float = _t * 1.3 + i * TAU / 5.0
		var delante: float = 0.5 + 0.5 * sin(a)
		var p := Vector2(cos(a) * 32.0, -14.0 + sin(a) * 12.0 - 3.0 * sin(_t * 2.0 + i))
		var r: Array = RUNAS[i % RUNAS.size()]
		_punto(p.x - 2 * P, p.y - 2 * P, Color(BORDE, 0.25 + 0.55 * delante), 5, 5)
		for f in 3:
			for q in 3:
				if r[f][q] == "#":
					_punto(p.x + (q - 1) * P, p.y + (f - 1) * P, Color(c.lightened(0.55), 0.4 + 0.6 * delante))


## El círculo se levanta en hilos de luz.
func _columna(c: Color) -> void:
	for i in 12:
		var a: float = i * TAU / 12.0
		var k: float = fposmod(_t * 0.7 + i * 0.27, 1.0)
		var p := Vector2(cos(a) * 24.0, 2.0 + sin(a) * 10.0)
		_luz(p.x, p.y - k * 44.0, Color(c.lightened(0.45), _viva(k)), 1.0, 2.0 + 3.0 * (1.0 - k))


## Estrellas que bajan hasta la boca del telescopio.
func _estrellas(c: Color) -> void:
	for i in 6:
		var k: float = fposmod(_t * 0.4 + i / 6.0, 1.0)
		var de := Vector2(20, -52) + Vector2.from_angle(-PI * (0.12 + 0.15 * i)) * 42.0
		var p: Vector2 = de.lerp(Vector2(20, -52), k * k)
		var col := Color(c.lightened(0.45), minf(1.0, k * 4.0))
		_luz(p.x, p.y, col, 2.0, 2.0)
		if fposmod(_t * 2.0 + i, 2.0) < 1.0:
			for d in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				_punto(p.x + d.x * P * 1.5 + 1.0, p.y + d.y * P * 1.5 + 1.0, Color(col, col.a * 0.8))


func _avance(item: ItemData) -> void:
	var y: float = -alto - 38.0
	if item != null and item.icon != null:
		draw_texture_rect(item.en_mundo(), Rect2(-16, y - 2 + roundf(sin(_t * 2.0)), 32, 32), false)
	draw_rect(Rect2(-14, y + 30, 28, 8), BORDE)
	var hecho: float = clampf(_e._craft_timer / maxf(_e._total_craft_time(), 0.01), 0.0, 1.0)
	draw_rect(Rect2(-12, y + 32, roundf(12.0 * hecho) * 2.0, 4), [UIPalette.ARCANE, UIPalette.OK, UIPalette.GOLD][_e.calidad])
