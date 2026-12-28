class_name SunShadows
extends Node2D
## Sombras proyectadas del patio natural, que siguen al sol según la hora real.
##
## UN SOLO NODO las dibuja todas en un `_draw()`. La alternativa obvia —un
## Sprite2D de sombra por prop— metería ~84 nodos y sus draw calls en la escena
## más cargada del juego, justo lo que costó arreglar en el pase de rendimiento.
## Aquí el coste es una lista cacheada y un repintado solo cuando el sol se
## mueve de verdad, no cada frame.
##
## Lo que dibuja para cada prop:
##   - una sombra de contacto corta bajo la base, que nunca desaparece (si no,
##     de noche los árboles flotan);
##   - la sombra del sol: la SILUETA del propio sprite, tumbada desde el pie del
##     tronco. Se estira y gira con la hora y se apaga al anochecer.
##
## Se pinta opaco dentro de un CanvasGroup y la transparencia se da al conjunto:
## así dos sombras que se pisan no se oscurecen entre sí.

const GRUPO: StringName = &"sun_shadow"
const INTERVALO: float = 0.5      ## cada cuánto se consulta la hora
const EPSILON: float = 0.02       ## cuánto debe moverse el sol para repintar
const ALPHA: float = 0.42
const TINTA := Color(0.09, 0.06, 0.13)

var _props: Array = []  ## [[nodo, sprite, textura, pie, ancho_pie, ultima_pos], ...]
var _lienzo: Node2D = null
static var _pies: Dictionary = {}  ## textura -> [pie en píxeles, ancho del pie]
var _acum: float = 0.0
var _dir: Vector2 = Vector2.ZERO
var _largo: float = 0.0
var _fuerza: float = -1.0


func _ready() -> void:
	name = "SunShadows"
	# Decal de suelo: por debajo de todo lo que se ordena por Y.
	z_index = -2
	y_sort_enabled = false
	var grupo := CanvasGroup.new()
	grupo.self_modulate.a = ALPHA
	add_child(grupo)
	_lienzo = Node2D.new()
	_lienzo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_lienzo.draw.connect(_pintar)
	grupo.add_child(_lienzo)
	add_to_group("natural_visual")   # se oculta/enseña con la zona
	add_to_group("sun_shadows")      # para que BuildManager apunte lo que se planta
	await get_tree().process_frame
	_recolectar()


func _apuntar(n: Node2D) -> void:
	# El prop puede SER el sprite (scatter suelto) o llevarlo dentro (TreeNatural
	# es un Node2D con la copa de hijo).
	var s: Node2D = n if (n is Sprite2D or n is AnimatedSprite2D) else _primer_sprite(n)
	if s == null:
		return
	var t: Texture2D = null
	if s is Sprite2D:
		t = (s as Sprite2D).texture
	else:
		var sf: SpriteFrames = (s as AnimatedSprite2D).sprite_frames
		if sf != null and sf.get_frame_count(&"idle") > 0:
			t = sf.get_frame_texture(&"idle", 0)
	if t == null:
		return
	var pie: Array = _pie(t)
	_props.append([n, s, t, pie[0], pie[1], n.global_position])


## Dónde pisa el dibujo: centro y ancho de sus filas opacas de más abajo. El
## origen del nodo no sirve, porque está empujado para el orden en Y.
static func _pie(t: Texture2D) -> Array:
	if _pies.has(t):
		return _pies[t]
	var pie := Vector2(t.get_width() * 0.5, t.get_height())
	var ancho: float = t.get_width() * 0.4
	var img: Image = t.get_image()
	if img != null and not img.is_empty():
		if img.is_compressed():
			img.decompress()
		var r: Rect2i = img.get_used_rect()
		if r.has_area():
			var alto: int = maxi(1, r.size.y / 12)
			var base: Rect2i = img.get_region(
					Rect2i(0, r.end.y - alto, img.get_width(), alto)).get_used_rect()
			pie = Vector2(base.position.x + base.size.x * 0.5, r.end.y - alto * 0.5)
			ancho = base.size.x
	_pies[t] = [pie, ancho]
	return _pies[t]


func _primer_sprite(n: Node) -> Node2D:
	for c in n.get_children():
		if c is Sprite2D or c is AnimatedSprite2D:
			return c
	return null


func _recolectar() -> void:
	_props.clear()
	for n in get_tree().get_nodes_in_group(GRUPO):
		var nodo := n as Node2D
		if nodo != null:
			_apuntar(nodo)
	_lienzo.queue_redraw()


func _process(delta: float) -> void:
	# Mientras se arrastra, coloca o copia algo, hay que repintar CADA frame: el
	# lienzo guarda las sombras dibujadas, no las recalcula solo, así que si no
	# la sombra se queda clavada donde estaba el objeto. Solo pasa en modo obra.
	if BuildManager.is_move_active() or BuildManager.is_active() \
			or BuildManager.is_copy_active():
		_lienzo.queue_redraw()
	_acum += delta
	if _acum < INTERVALO:
		return
	_acum = 0.0
	var sol: Dictionary = CalendarManager.get_sun()
	var d: Vector2 = sol["dir"]
	var l: float = sol["largo"]
	var f: float = sol["fuerza"]
	# Los personajes SÍ se revisan siempre: andan, y al cruzar del taller al
	# patio su sombra tiene que pasar de plana a proyectada sin esperar a que
	# el sol se mueva (que tarda minutos).
	_actualizar_personajes(d, l, f)
	# Si algo desapareció (árbol talado, prop demolido) hay que repintar YA: si
	# no, su sombra se queda en el suelo hasta que el sol se mueva, y eso son
	# minutos.
	var purgados: bool = _purgar()
	var movidos: bool = _detectar_movimiento()
	# El sol viene del reloj del PC: se mueve despacio. Repintar los props solo
	# cuando el cambio se vería, no dos veces por segundo porque sí.
	if not purgados and not movidos and _fuerza >= 0.0 and d.distance_to(_dir) < EPSILON \
			and absf(l - _largo) < EPSILON and absf(f - _fuerza) < EPSILON:
		return
	_dir = d
	_largo = l
	_fuerza = f
	_lienzo.queue_redraw()


## Red de seguridad por si algo se mueve fuera del modo obra (un script que
## recoloca un prop, un save que lo reposiciona). El repintado en vivo del modo
## obra cubre el arrastre; esto cubre el resto, con medio segundo de margen.
func _detectar_movimiento() -> bool:
	var hubo: bool = false
	for p in _props:
		if not is_instance_valid(p[0]):
			continue
		var gp: Vector2 = (p[0] as Node2D).global_position
		if gp.distance_squared_to(p[5]) > 0.25:
			p[5] = gp
			hubo = true
	return hubo


## Quita de la lista lo que ya no existe. Devuelve true si quitó algo.
func _purgar() -> bool:
	var antes: int = _props.size()
	_props = _props.filter(func(p): return is_instance_valid(p[0]))
	return _props.size() != antes


## Protagonista, workers, clientes, transeúntes, gato y ogros. Su sombra ya es
## un Sprite2D hijo, así que sigue al personaje sola: aquí solo se le cambia la
## forma. Fuera del patio se deja plana, que en interiores no hay sol.
func _actualizar_personajes(d: Vector2, l: float, f: float) -> void:
	for n in get_tree().get_nodes_in_group(CharShadow.GRUPO):
		if not is_instance_valid(n):
			continue
		var s := n as Sprite2D
		if s == null:
			continue
		var duenio := s.get_parent() as Node2D
		if duenio == null:
			continue
		var en_patio: bool = GridManager.get_zone_type(
				GridManager.world_to_grid(duenio.global_position)) == GameEnums.ZoneType.NATURE
		if en_patio and f > 0.01:
			CharShadow.al_sol(s, d, l, f)
		else:
			CharShadow.aplanar(s)


func _pintar() -> void:
	var disco: Texture2D = CharShadow._tex()
	# Cuánto suelo cubre la sombra por cada unidad de altura del prop.
	var caida: Vector2 = _dir * (0.28 + 0.28 * _largo)
	for p in _props:
		# OJO al orden: is_instance_valid TIENE que ir antes de asignar a una
		# variable tipada. Asignar una instancia ya liberada a un `Node2D` lanza
		# "Trying to assign invalid previously freed instance" antes de que la
		# guarda llegue a ejecutarse. Salta al talar un árbol o demoler un prop.
		if not is_instance_valid(p[0]) or not is_instance_valid(p[1]):
			continue
		var s: Node2D = p[1]
		var tex: Texture2D = p[2]
		var pie: Vector2 = p[3]
		var esc: Vector2 = s.global_scale.abs()
		var esquina: Vector2 = s.offset - tex.get_size() * 0.5
		var suelo: Vector2 = _lienzo.to_local(s.global_position + (esquina + pie) * esc)

		# 1) Contacto: siempre, para que el prop no flote de noche.
		var w: float = maxf(12.0, p[4] * esc.x * 1.1)
		_lienzo.draw_set_transform(suelo, 0.0, Vector2(w / 32.0, minf(w * 0.4, 14.0) / 32.0))
		_lienzo.draw_texture(disco, Vector2(-16, -16), Color(TINTA, 0.75))

		# 2) Sol: la silueta tumbada. El pie no se mueve; lo que está más alto en
		# el dibujo cae más lejos en la dirección contraria al sol.
		if _fuerza > 0.01:
			_lienzo.draw_set_transform_matrix(
					Transform2D(Vector2(esc.x, 0), -caida * esc.y, suelo))
			_lienzo.draw_texture(tex, -pie, Color(TINTA, _fuerza))
	_lienzo.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Un prop nuevo (construido en runtime) se apunta con esto.
func registrar(nodo: Node2D) -> void:
	if nodo == null or not is_instance_valid(nodo):
		return
	if not nodo.is_in_group(GRUPO):
		nodo.add_to_group(GRUPO)
	_apuntar(nodo)
	_lienzo.queue_redraw()
