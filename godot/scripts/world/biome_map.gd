extends Sprite2D
## Patio Natural: una ISLA rodeada de costa y mar abierto. El claro del centro es un
## lienzo en blanco para que el jugador decore; hacia fuera hay sitios con carácter:
## bosque al noroeste, estanque al nordeste, prado florido al sudeste y sendas entre ellos.
##
## El mar no es adorno: la vista se sale del mapa por los bordes —en `starter_view()`
## la cámara queda pegada al canto derecho y asoma ~150 px— y eso antes era una banda
## negra. Ahora es agua, así que el límite del patio se lee como "esto es una isla"
## en vez de como un fallo.
##
## Se compone una vez a un solo ImageTexture (estático, barato), más un `Sprite2D`
## de agua profunda repetida detrás que cubre cualquier posición de cámara.

const T: int = 16
const COLS: int = 120  # 120×72 → 1920×1152 arte → ×2 = 3840×2304 mundo
const ROWS: int = 72
const DIR: String = "res://art/tiles/minish/"
const WCELL: float = 32.0  # px de mundo por celda (16 arte × 2 escala)

## Celdas de mar compuestas alrededor de la pradera. Solo tienen que dar para la
## orilla y el bajío: de ahí hacia fuera se encarga el mar repetido de detrás.
const MARGEN: int = 10
## Cuánto se sale la tierra del rect original, para que la costa no sea un
## rectángulo perfecto. SIEMPRE hacia fuera: hacia dentro se comería patio jugable.
const BULTO_MAX: int = 6
## Celdas de agua clara antes de pasar a la profunda.
const BAJIO: int = 3
## Cuánto se extiende el mar de fondo más allá del mapa. Múltiplo de WCELL para
## que no se vea la costura con el agua profunda de la textura compuesta.
## Generoso a propósito: el zoom del patio es dinámico (baja hasta ~0.25 en el
## último nivel, y el telón de nubes lo abre otro 26%), así que la vista llega
## mucho más lejos de lo que parece. Cuesta un quad y una textura de 16×16.
const MAR_EXTRA: float = 4096.0
## Zonas con carácter, en celdas. La elipse inscrita es la que cuenta.
const BOSQUE := Rect2(3, 3, 30, 19)
const PRADO := Rect2(78, 46, 36, 22)
## Sendas, en celdas. Empiezan fuera del claro inicial para no pisar lo que decore el jugador.
const SENDAS: Array = [
	[Vector2(74, 38), Vector2(83, 36), Vector2(90, 28), Vector2(96, 19)],
	[Vector2(45, 38), Vector2(33, 40), Vector2(22, 34), Vector2(12, 37), Vector2(-3, 35)],
	[Vector2(64, 45), Vector2(70, 52), Vector2(80, 53), Vector2(95, 57)],
]
const SHADER_BAJIO: String = "res://art/shaders/bajio.gdshader"

## Marcado durante _compose para el shader: R = celda de bajío, G = sombra de la hierba.
var _mascara_bajio: Image = null
var _senda: Dictionary = {}  ## celdas de camino


func _ready() -> void:
	add_to_group("biome_map")
	centered = false
	region_enabled = false
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scale = Vector2(2, 2)
	# La textura crece por los cuatro lados, así que el sprite arranca antes. Sin
	# compensarlo, la pradera se desplazaría respecto a la rejilla del juego.
	position = ZoneExpansionManager.map_rect().position - Vector2(MARGEN, MARGEN) * WCELL
	_trazar_sendas()
	texture = _compose()
	_animar_bajio()
	_crear_mar()


## Azar determinista 0..99 por celda. Con el hash de Godot: el casero de antes
## alineaba las flores en columnas.
func _h(x: int, y: int, s: int) -> int:
	return posmod(hash(Vector3i(x, y, s)), 100)


## Todo el patio es una pradera; devolvemos "meadow" en cualquier punto.
func biome_at_world(_pos: Vector2) -> String:
	return "meadow"


func _cells_to_rect(c0: int, r0: int, c1: int, r1: int) -> Rect2:
	var o: Vector2 = ZoneExpansionManager.map_rect().position
	return Rect2(o.x + c0 * WCELL, o.y + r0 * WCELL, (c1 - c0) * WCELL, (r1 - r0) * WCELL)


## El rectángulo que cabe dentro del estanque (para nenúfares y brillos).
func pond_world_rect() -> Rect2:
	var a := Vector2(93, 12)
	var b := Vector2(103, 18)
	return Rect2(_a_mundo(a), (b - a) * WCELL)


func _a_mundo(celda: Vector2) -> Vector2:
	return ZoneExpansionManager.map_rect().position + celda * WCELL


func celda_de(pos: Vector2) -> Vector2i:
	return Vector2i(((pos - ZoneExpansionManager.map_rect().position) / WCELL).floor())


func es_senda(pos: Vector2) -> bool:
	return _senda.has(celda_de(pos))


static func _en_elipse(c: Vector2, centro: Vector2, radio: Vector2) -> bool:
	return ((c - centro) / radio).length_squared() < 1.0


func _en_zona(col: int, row: int, zona: Rect2) -> bool:
	return _en_elipse(Vector2(col, row), zona.get_center(), zona.size * 0.5)


## Dos celdas de ancho, y una en las puntas, a lo largo de una curva por los puntos.
func _trazar_sendas() -> void:
	for puntos in SENDAS:
		var curva := Curve2D.new()
		for i in puntos.size():
			var tira: Vector2 = (puntos[mini(i + 1, puntos.size() - 1)] - puntos[maxi(i - 1, 0)]) / 6.0
			curva.add_point(puntos[i], -tira, tira)
		var largo: float = curva.get_baked_length()
		for paso in int(largo * 4.0):
			var p := Vector2i(curva.sample_baked(paso / 4.0).floor())
			_senda[p] = true
			if paso > 8 and paso < largo * 4.0 - 8:
				for d in [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.ONE]:
					_senda[p + d] = true


## Rect de dispersión: la pradera con margen. Deliberadamente NO incluye la costa:
## la fauna y los props no deben aparecer en la orilla ni flotando en el mar.
func biome_world_rect(_biome: String) -> Rect2:
	return _cells_to_rect(4, 4, COLS - 4, ROWS - 4)


## Cuánta sombra le toca a la hierba de esta celda (0..1), en ondas cruzadas. El shader lo
## interpola entre celdas y corta por la mitad: las manchas salen curvas, sin escalones.
func _umbra(col: int, row: int) -> float:
	if _en_zona(col, row, BOSQUE):
		return 0.75
	var a: float = sin(col / 6.0 + 2.0 * sin(row / 8.0)) + sin(row / 5.0 + 2.0 * sin(col / 9.0 + 1.0))
	return clampf(0.30 + a * 0.22, 0.0, 1.0)


## Columna del atlas `pradera` para una celda: casi todo hierba lisa o con briznas,
## y de vez en cuando una mata, flores, tréboles o una piedra.
func _variante(col: int, row: int) -> int:
	var v: int = _h(col, row, 11)
	# Las flores van en corros, no salpicadas: un prado uniforme se lee como ruido.
	if _en_zona(col, row, PRADO) and sin(col * 0.9 + sin(row * 0.7) * 2.0) + sin(row * 1.1 + col * 0.35) > 0.35 and v < 60:
		return 8 + v % 4
	if _en_zona(col, row, BOSQUE) and v < 40:
		return 3 if v < 16 else 6
	if v < 52:
		return 0
	if v < 70:
		return 1
	if v < 80:
		return 2
	if v < 88:
		return 3
	if v < 91:
		return 4
	if v < 94:
		return 5
	if v < 98:
		return 6
	return 7


## Cuánto sobresale la tierra en el punto `i` de una costa (1..BULTO_MAX), en ondas.
func _onda_costa(i: int, semilla: int) -> int:
	var k: float = (sin(i * 0.27 + semilla) + sin(i * 0.47 + semilla * 2.0) + 2.0) / 4.0
	return 1 + int(k * (BULTO_MAX - 0.01))


## La onda sin púas: ningún saliente de una sola celda.
func _bulto(i: int, semilla: int) -> int:
	return mini(_onda_costa(i, semilla),
			maxi(_onda_costa(i - 1, semilla), _onda_costa(i + 1, semilla)))


## ¿Hay tierra en esta celda del lienzo ampliado? Las coordenadas llevan el margen
## incluido: (0,0) es la esquina de la textura, no la de la pradera.
func _es_tierra(cx: int, cy: int) -> bool:
	var col: int = cx - MARGEN
	var row: int = cy - MARGEN
	if col >= 0 and col < COLS and row >= 0 and row < ROWS:
		return not Estanque.es_celda(Vector2i(col, row))
	var fuera_x: int = maxi(0, maxi(-col, col - (COLS - 1)))
	var fuera_y: int = maxi(0, maxi(-row, row - (ROWS - 1)))
	# Ondas de baja frecuencia a lo largo de la costa, distintas en cada lado.
	var bx: int = _bulto(row, 31 if col < 0 else 32)
	var by: int = _bulto(col, 37 if row < 0 else 38)
	if fuera_x > 0 and fuera_y > 0:
		# Esquina redondeada: es lo que evita que la isla parezca una caja.
		return fuera_x + fuera_y <= mini(bx, by)
	if fuera_x > 0:
		return fuera_x <= bx
	return fuera_y <= by


## Distancia en celdas de una celda de agua a la tierra más cercana (tope BAJIO+2).
func _dist_a_tierra(cx: int, cy: int) -> int:
	for d in range(1, BAJIO + 2):
		for dx in range(-d, d + 1):
			for dy in range(-d, d + 1):
				if absi(dx) != d and absi(dy) != d:
					continue  # solo el anillo exterior de ese radio
				if _es_tierra(cx + dx, cy + dy):
					return d
	return BAJIO + 2


## Remata una celda contra otra zona. El atlas trae 4 cantos (N S E W), 4 esquinas
## (NE NW SE SW) y 4 rincones; cada cuarto de celda (8 px) elige el suyo según qué
## vecinos queden fuera, así que cualquier forma de costa o de mancha encaja.
## `dentro` recibe (cx, cy). Devuelve false si la celda no toca ningún borde.
func _rematar(out: Image, atlas: Image, cx: int, cy: int, dentro: Callable) -> bool:
	var m: int = T / 2
	var tocado: bool = false
	for qy in 2:
		for qx in 2:
			var fuera_v: bool = not dentro.call(cx, cy + qy * 2 - 1)
			var fuera_h: bool = not dentro.call(cx + qx * 2 - 1, cy)
			var pieza := Vector2i(-1, -1)
			if fuera_v and fuera_h:
				pieza = Vector2i(qy * 2 + (1 - qx), 1)
			elif fuera_v:
				pieza = Vector2i(qy, 0)
			elif fuera_h:
				pieza = Vector2i(3 - qx, 0)
			elif not dentro.call(cx + qx * 2 - 1, cy + qy * 2 - 1):
				pieza = Vector2i(qy * 2 + (1 - qx), 2)
			if pieza.x < 0:
				continue
			tocado = true
			var cuarto := Vector2i(qx, qy) * m
			out.blit_rect(atlas, Rect2i(pieza * T + cuarto, Vector2i(m, m)), Vector2i(cx, cy) * T + cuarto)
	return tocado


func _no_es_senda(cx: int, cy: int) -> bool:
	return not _senda.has(Vector2i(cx - MARGEN, cy - MARGEN))


func _compose() -> ImageTexture:
	var cache: Dictionary = {}
	for n in ["pradera", "orilla", "hondo", "senda", "path", "water_0", "water_deep"]:
		var tex: Texture2D = load(DIR + n + ".png")
		if tex == null:
			push_error("BiomeMap: falta el tile " + n)
			return null
		var img: Image = tex.get_image()
		img.convert(Image.FORMAT_RGBA8)
		cache[n] = img
	var ancho: int = COLS + 2 * MARGEN
	var alto: int = ROWS + 2 * MARGEN
	var out := Image.create(ancho * T, alto * T, false, Image.FORMAT_RGBA8)
	# Un texel por celda: le dice al shader qué celdas son bajío. A esta resolución
	# ocupa unos 14 KB, frente a los ~57 MB de componer el mapa cuatro veces.
	_mascara_bajio = Image.create(ancho, alto, false, Image.FORMAT_RGBA8)
	var celda := Rect2i(0, 0, T, T)
	var es_hondo: Callable = func(x: int, y: int) -> bool: return _dist_a_tierra(x, y) > BAJIO and not Estanque.es_celda(Vector2i(x - MARGEN, y - MARGEN))
	for cy in alto:
		for cx in ancho:
			var pos := Vector2i(cx, cy) * T
			if _es_tierra(cx, cy):
				var v: int = _variante(cx - MARGEN, cy - MARGEN)
				out.blit_rect(cache["pradera"], Rect2i(v * T, 0, T, T), pos)
				if _senda.has(Vector2i(cx - MARGEN, cy - MARGEN)):
					out.blit_rect(cache["path"], celda, pos)
					_rematar(out, cache["orilla"], cx, cy, _es_tierra)
					continue
				_rematar(out, cache["senda"], cx, cy, _no_es_senda)
				# La orilla no lleva sombra: oscurecería la arena y la espuma.
				if not _rematar(out, cache["orilla"], cx, cy, _es_tierra):
					_mascara_bajio.set_pixel(cx, cy, Color(0.0, _umbra(cx - MARGEN, cy - MARGEN), 0.0))
			elif es_hondo.call(cx, cy):
				out.blit_rect(cache["water_deep"], celda, pos)
				_rematar(out, cache["hondo"], cx, cy, es_hondo)
			else:
				# Bajío: aquí va la calma; el oleaje lo pone el shader.
				out.blit_rect(cache["water_0"], celda, pos)
				_mascara_bajio.set_pixel(cx, cy, Color.RED)
	return ImageTexture.create_from_image(out)


## Pone en marcha el oleaje del bajío. El mapa se compone UNA vez y el shader
## sustituye solo las celdas de la máscara, sacando el píxel de un atlas con los
## cuatro fotogramas de agua. El mar profundo se queda quieto a propósito: rompe
## en la orilla y se calma al fondo, que es como se ve el agua de verdad.
func _animar_bajio() -> void:
	if _mascara_bajio == null or texture == null:
		return
	var sh: Shader = load(SHADER_BAJIO)
	if sh == null:
		return  # sin shader se queda el bajío estático, que ya está compuesto
	# Atlas 64×16 con water_0..3 en fila.
	var atlas := Image.create(T * 4, T, false, Image.FORMAT_RGBA8)
	for i in 4:
		var tex: Texture2D = load(DIR + "water_%d.png" % i)
		if tex == null:
			return
		var img: Image = tex.get_image()
		img.convert(Image.FORMAT_RGBA8)
		atlas.blit_rect(img, Rect2i(0, 0, T, T), Vector2i(i * T, 0))
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var marcas := ImageTexture.create_from_image(_mascara_bajio)
	mat.set_shader_parameter("mascara", marcas)
	mat.set_shader_parameter("sombra", marcas)
	mat.set_shader_parameter("fotogramas", ImageTexture.create_from_image(atlas))
	mat.set_shader_parameter("celdas", Vector2(COLS + 2 * MARGEN, ROWS + 2 * MARGEN))
	material = mat
	_mascara_bajio = null  # ya vive en la textura; soltamos la copia de CPU


## Mar abierto detrás de todo: una sola textura de agua profunda repetida. Cubre
## cualquier sitio al que llegue la cámara, así que por lejos que se vaya el
## jugador nunca vuelve a asomarse el fondo negro.
func _crear_mar() -> void:
	var tex: Texture2D = load(DIR + "water_deep.png")
	if tex == null:
		return
	var mar := Sprite2D.new()
	mar.name = "MarExterior"
	mar.texture = tex
	mar.centered = false
	mar.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	mar.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mar.scale = Vector2(2, 2)
	mar.z_index = z_index - 1
	var r: Rect2 = ZoneExpansionManager.map_rect().grow(MAR_EXTRA)
	mar.region_enabled = true
	mar.region_rect = Rect2(0, 0, r.size.x * 0.5, r.size.y * 0.5)  # ×0.5 por la escala
	mar.position = r.position
	# Sin esto el océano se vería también en el Taller y en Recepción: el
	# controlador de cámara enseña y esconde por este grupo.
	mar.add_to_group("natural_visual")
	mar.visible = visible
	get_parent().add_child.call_deferred(mar)
