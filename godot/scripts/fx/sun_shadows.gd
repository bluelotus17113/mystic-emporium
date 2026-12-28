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
##   - encima, la sombra del sol: se estira y gira con la hora y se apaga al
##     anochecer.

const GRUPO: StringName = &"sun_shadow"
const INTERVALO: float = 0.5      ## cada cuánto se consulta la hora
const EPSILON: float = 0.02       ## cuánto debe moverse el sol para repintar
const CONTACTO_ALPHA: float = 0.30
const SOL_ALPHA: float = 0.50
const ANCHO_CONTACTO: float = 0.32   ## respecto al ancho del sprite: la base
const ANCHO_SOL: float = 0.60        ## ancho COMPLETO del ovalo de sombra
const TINTA := Color(0.09, 0.06, 0.13)

var _props: Array = []  ## [[nodo, ancho_contacto, ancho_sol, ultima_pos], ...]
var _tex: GradientTexture2D = null
var _acum: float = 0.0
var _dir: Vector2 = Vector2.ZERO
var _largo: float = 0.0
var _fuerza: float = -1.0


func _ready() -> void:
	name = "SunShadows"
	# Decal de suelo: por debajo de todo lo que se ordena por Y.
	z_index = -2
	y_sort_enabled = false
	_tex = _blob()
	add_to_group("natural_visual")   # se oculta/enseña con la zona
	add_to_group("sun_shadows")      # para que BuildManager apunte lo que se planta
	await get_tree().process_frame
	_recolectar()


## Ancho y alto visibles del prop, ya con su escala aplicada.
func _medidas(n: Node2D) -> Vector2:
	# El prop puede SER el sprite (scatter suelto) o llevarlo dentro (TreeNatural
	# es un Node2D con la copa de hijo). Si solo se mira el nodo raiz, los
	# arboles caen al tamaño de reserva y su sombra se queda en un punto.
	var s: Node2D = n if (n is Sprite2D or n is AnimatedSprite2D) else _primer_sprite(n)
	if s == null:
		return Vector2(24, 24)
	var t: Texture2D = null
	if s is Sprite2D:
		t = (s as Sprite2D).texture
	else:
		var sf: SpriteFrames = (s as AnimatedSprite2D).sprite_frames
		if sf != null and sf.get_frame_count(&"idle") > 0:
			t = sf.get_frame_texture(&"idle", 0)
	if t == null:
		return Vector2(24, 24)
	var esc: Vector2 = s.scale * (Vector2.ONE if s == n else n.scale)
	return Vector2(t.get_width() * absf(esc.x), t.get_height() * absf(esc.y))


func _primer_sprite(n: Node) -> Node2D:
	for c in n.get_children():
		if c is Sprite2D or c is AnimatedSprite2D:
			return c
	return null


func _recolectar() -> void:
	_props.clear()
	for n in get_tree().get_nodes_in_group(GRUPO):
		var nodo := n as Node2D
		if nodo == null:
			continue
		var m: Vector2 = _medidas(nodo)
		# El ancho de la sombra sale del tronco/base, no de la copa: una copa
		# ancha con tronco fino no proyecta un óvalo del ancho de la copa.
		_props.append([nodo, maxf(9.0, m.x * ANCHO_CONTACTO),
				maxf(14.0, m.x * ANCHO_SOL), nodo.global_position])
	queue_redraw()


func _process(delta: float) -> void:
	# Mientras se arrastra, coloca o copia algo, hay que repintar CADA frame: el
	# lienzo guarda las sombras dibujadas, no las recalcula solo, así que si no
	# la sombra se queda clavada donde estaba el objeto. Solo pasa en modo obra.
	if BuildManager.is_move_active() or BuildManager.is_active() \
			or BuildManager.is_copy_active():
		queue_redraw()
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
	queue_redraw()


## Red de seguridad por si algo se mueve fuera del modo obra (un script que
## recoloca un prop, un save que lo reposiciona). El repintado en vivo del modo
## obra cubre el arrastre; esto cubre el resto, con medio segundo de margen.
func _detectar_movimiento() -> bool:
	var hubo: bool = false
	for p in _props:
		if not is_instance_valid(p[0]):
			continue
		var gp: Vector2 = (p[0] as Node2D).global_position
		if gp.distance_squared_to(p[3]) > 0.25:
			p[3] = gp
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


func _draw() -> void:
	if _props.is_empty():
		return
	var media := Vector2(_tex.width, _tex.height) * 0.5
	for p in _props:
		# OJO al orden: is_instance_valid TIENE que ir antes de asignar a una
		# variable tipada. Asignar una instancia ya liberada a un `Node2D` lanza
		# "Trying to assign invalid previously freed instance" antes de que la
		# guarda llegue a ejecutarse. Salta al talar un árbol o demoler un prop.
		if not is_instance_valid(p[0]):
			continue
		var nodo: Node2D = p[0]
		var base: Vector2 = to_local(nodo.global_position)
		var ancho: float = p[1]

		# 1) Contacto: siempre, para que el prop no flote de noche.
		var e_c := Vector2(ancho * 2.0 / _tex.width, ancho * 0.7 / _tex.height)
		draw_set_transform(base, 0.0, e_c)
		draw_texture(_tex, -media, Color(TINTA.r, TINTA.g, TINTA.b, CONTACTO_ALPHA))

		# 2) Sol: se estira en su dirección y gira con ella.
		#
		# Se razona en medidas COMPLETAS (ancho y largo del óvalo), no en
		# semiejes: mezclarlos hacía que el largo saliera el doble de lo pedido
		# y la sombra se leía como una cuña despegada de la base. El centro se
		# desplaza justo (largo-ancho)/2, de modo que el extremo cercano del
		# óvalo cae SIEMPRE sobre la base del objeto, se alargue lo que se
		# alargue.
		if _fuerza > 0.01:
			var w: float = p[2]
			var largo: float = w * (1.0 + _largo)
			var centro: Vector2 = base + _dir * (largo - w) * 0.5
			var e_s := Vector2(largo / _tex.width, w / _tex.height)
			draw_set_transform(centro, _dir.angle(), e_s)
			draw_texture(_tex, -media,
					Color(TINTA.r, TINTA.g, TINTA.b, SOL_ALPHA * _fuerza))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Un prop nuevo (construido en runtime) se apunta con esto.
func registrar(nodo: Node2D) -> void:
	if nodo == null or not is_instance_valid(nodo):
		return
	if not nodo.is_in_group(GRUPO):
		nodo.add_to_group(GRUPO)
	var m: Vector2 = _medidas(nodo)
	_props.append([nodo, maxf(9.0, m.x * ANCHO_CONTACTO),
			maxf(14.0, m.x * ANCHO_SOL), nodo.global_position])
	queue_redraw()


func _blob() -> GradientTexture2D:
	# Meseta opaca hasta el 55% del radio y luego difumina: un degradado radial
	# puro empieza a desvanecerse en el centro mismo y la sombra no se lee.
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.55, Color(1, 1, 1, 1))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width = 32
	t.height = 32
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(0.5, 0.0)
	return t
