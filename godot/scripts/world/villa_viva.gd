class_name VillaViva
extends Node2D
## La vida de la villa que rodea el emporio: vecinos que pasean, charlan y miran
## escaparates, vendedores en sus puestos, palomas, humo, la fuente, luciérnagas y
## alguien que cruza en escoba. Es decorado: no toca pedidos ni partida.
##
## Las rutas y los sitios vienen de VillaDatos (tools/tiles/ciudad.py), en píxeles de
## arte; el agua, las copas y las ventanas las mueve villa.gdshader.

const ENV := "res://art/sprites/environment/%s.png"
const CAPA: Texture2D = preload("res://art/sprites/tiles/city_capa.png")
const GENTE_DIA: int = 21
const GENTE_NOCHE: int = 6
## Con la villa en ruinas pasea menos gente; cada arreglo trae a un vecino.
const GENTE_POCA: int = 12
const PALOMARES: Array[Vector2] = [Vector2(566, 286), Vector2(1060, 546)]
## Fila de la hoja de personaje (quieto; +1 = andando) según a dónde mira.
const FILA: Dictionary = {"down": 0, "up": 2, "right": 4, "left": 4}
const VECINOS: Array[String] = [
	"npc_aldeano", "npc_nino_curioso", "npc_halfling", "npc_cocinero", "npc_sacerdote", "npc_paladin",
	"npc_bardo", "npc_aldeano", "npc_doctor", "npc_enano_forjador", "npc_caballero", "npc_nino_curioso",
	# Los que vuelven, uno por proyecto y en el mismo orden que VillaManager.PROYECTOS.
	"npc_hada_visitante", "npc_anciano_sabio", "npc_princesa", "npc_comerciante", "npc_druida",
	"npc_mago_iniciado", "npc_periodista", "npc_archimago", "npc_elfo_bosque",
]
const VENDEDORES: Array[String] = ["npc_comerciante", "npc_cocinero", "npc_halfling", "npc_druida", "npc_enano_forjador"]

class Vecino:
	var spr: Sprite2D
	var en: int          ## índice de VillaDatos.PUNTOS en el que está o del que viene
	var de: int = -1
	var a: int = -1      ## a dónde va; -1 = parado
	var pos: Vector2     ## píxeles de arte
	var lado: Vector2    ## para que no pisen todos la misma línea
	var vel: float
	var espera: float = 0.0
	var mira: String = "down"
	var t: float = 0.0
	var bocadillo: Sprite2D
	var alegre: float = 0.0   ## segundos que le quedan de dar saltos
	var saludado: float = 0.0
	var conmigo: float = 0.0  ## parado con una mascota
	var skin: String

class Paloma:
	var spr: Sprite2D
	var casa: Vector2
	var pos: Vector2
	var vuela: Vector2 = Vector2.ZERO
	var espera: float = 0.0   ## volando: cuánto falta para que vuelva
	var t: float = 0.0

var vecinos: Array[Vecino] = []
var palomas: Array[Paloma] = []
var _vecindad: Array = []        ## VECINOS del grafo, recortado a lo que se llega a ver
var _ocupadas: Dictionary = {}   ## parada -> Vecino
var _vendedores: Array[Sprite2D] = []
var _tiras: Array = []           ## [sprite, fps, desfase]
var _calle: Node2D
var _noche: float = 0.0
var _z_sur: int = -9             ## capa de quien pasa por delante del edificio
var _t: float = 0.0
var _luz_calle: Node2D
var _luz_sala: Node2D
var _halo: GradientTexture2D
var _escoba: Sprite2D
var _prox_escoba: float = 25.0
var _bandada: Array[Sprite2D] = []
var _prox_bandada: float = 12.0
var _mariposas: Array[Sprite2D] = []


static func a_mundo(p: Vector2) -> Vector2:
	return VillaDatos.ORIGEN + p * 2.0


func _ready() -> void:
	add_to_group("taller_visual")   # se ve con el edificio, no desde el patio
	add_to_group("villa_viva")
	var villa := get_tree().get_first_node_in_group("fondo_villa") as CanvasItem
	if villa != null and villa.material is ShaderMaterial:
		villa.material.set_shader_parameter("capa", CAPA)
	_calle = Node2D.new()
	_calle.y_sort_enabled = true
	add_child(_calle)
	_recortar_calles()
	for i in GENTE_DIA:
		_nuevo_vecino(i)
	_puestos_y_adornos()
	_palomas()
	_luces()
	for id in VillaDatos.RUINAS:
		var r := _sprite(load(ENV % ("villa_ruina_%s" % id)), 1, 1, -17)
		r.centered = false
		r.scale = Vector2(2, 2)
		r.position = a_mundo(VillaDatos.RUINAS[id].position)
		_ruinas[id] = r
	_guirnalda = Node2D.new()
	_guirnalda.z_index = -13
	_guirnalda.draw.connect(_pintar_guirnalda)
	add_child(_guirnalda)
	_al_dia()
	VillaManager.restaurado.connect(_restaurar)
	MascotaManager.cambiado.connect(_montar_corral)
	VillaManager.completada.connect(func(): fiesta(4.0))
	SaveManager.game_loaded.connect(func(_s): _al_dia())


## Las que no están en la tienda esperan en el corral, a la vista de quien pase.
const CORRAL: Array[Vector2] = [Vector2(232, 385), Vector2(247, 383), Vector2(262, 386), Vector2(239, 394), Vector2(255, 395), Vector2(227, 396), Vector2(269, 394)]
var _corral: Array = []   ## [sprite, desfase]


func _montar_corral() -> void:
	for c in _corral:
		c[0].queue_free()
	_corral.clear()
	if not MascotaManager.abierto():
		return
	for id in Mascotas.M:
		if MascotaManager.en_casa(id):
			continue
		var s := _sprite(Mascotas.hoja(id), 4, 10, -16, _calle)
		s.offset = Vector2(0, -27)
		s.position = a_mundo(CORRAL[_corral.size()])
		_corral.append([s, _corral.size() * 2.7])


## Un rato de pie, otro sentada, otro lavándose y otro dormida.
func _mover_corral() -> void:
	for c in _corral:
		var t: float = _t + c[1]
		var fila: int = [0, 7, 8, 7, 6, 6][int(t / 7.0) % 6]
		c[0].frame_coords = Vector2i(int(t * (1.6 if fila == 6 else 2.5)) % (4 if fila == 0 else 2), fila)


var _ruinas: Dictionary = {}   ## id -> parche de edificio en ruinas
var _fuente: Sprite2D


func _al_dia() -> void:
	for id in _ruinas:
		_ruinas[id].visible = not VillaManager.esta(id)
		_ruinas[id].modulate.a = 1.0
	_fuente.visible = VillaManager.esta(&"fuente")
	_guirnalda.queue_redraw()
	_montar_corral()


## El parche se deshace entre polvo y chispas y queda lo de debajo, ya arreglado.
func _restaurar(id: StringName) -> void:
	var r: Sprite2D = _ruinas[id]
	var caja := Rect2(r.position, r.texture.get_size() * 2.0)
	for dorado in [false, true]:
		var p := CPUParticles2D.new()
		p.one_shot = true
		p.explosiveness = 0.7
		p.amount = 70 if dorado else 50
		p.lifetime = 1.8
		p.z_index = -8
		p.position = caja.get_center()
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.emission_rect_extents = caja.size * 0.5
		p.direction = Vector2.UP
		p.spread = 60.0
		p.gravity = Vector2(0, -20 if dorado else 40)
		p.initial_velocity_min = 20.0
		p.initial_velocity_max = 80.0
		p.scale_amount_min = 4.0
		p.scale_amount_max = 6.0 if dorado else 14.0
		p.color = Color("ffe08a") if dorado else Color("9a93ab")
		add_child(p)
		p.emitting = true
		p.finished.connect(p.queue_free)
	AudioManager.play_named(&"villa_restaura", 0.0)
	_celebrar(id, caja)
	if id == &"fuente":
		_fuente.visible = true
	elif id == MascotaManager.LUGAR:
		_montar_corral()
	var tw := create_tween()
	tw.tween_property(r, "modulate:a", 0.0, 1.2)
	tw.tween_callback(r.hide)


# --- Alegrías ----------------------------------------------------------------

const FRASES: Array[String] = ["¡Buenas!", "Qué bien huele hoy tu tienda.", "Luego me paso.", "¿Has visto las palomas?",
	"Da gusto pasear por aquí.", "¡Hola, vecindad!", "Hoy el caldero suena contento.", "Me han hablado de tus pociones."]
var _desde_dentro: Array[String] = []   ## quien está comprando no puede estar también en la calle
var _fiesta: float = 0.0
var _prox_cohete: float = 0.0
var _guirnalda: Node2D


## Quien vuelve sale a la puerta, da las gracias y lo celebran los que andan cerca.
func _celebrar(id: StringName, caja: Rect2) -> void:
	var p: Dictionary = VillaManager.proyecto(id)
	var puerta: Vector2 = (Vector2(caja.get_center().x, caja.end.y) - VillaDatos.ORIGEN) / 2.0
	for v in vecinos:
		if v.skin == String(p.vecino):
			_dejar_parada(v)
			var cerca: int = _calle_cerca(puerta)
			v.en = cerca
			v.de = -1
			v.a = -1
			v.espera = 0.0
			v.pos = _punto(v, cerca)
			v.spr.modulate.a = 1.0
			v.spr.visible = true
			v.alegre = 6.0
			_decir(v, VillaManager.saludo(p.vecino), 6.0)
		elif v.spr.visible and v.pos.distance_to(puerta) < 260.0:
			v.alegre = randf_range(2.5, 4.0)


func _calle_cerca(p: Vector2) -> int:
	var mejor: int = 0
	for i in VillaDatos.PUNTOS.size():
		if not _vecindad[i].is_empty() and not VillaDatos.PARADAS.has(i) \
				and VillaDatos.PUNTOS[i].distance_squared_to(p) < VillaDatos.PUNTOS[mejor].distance_squared_to(p):
			mejor = i
	return mejor


## Clic en alguien de la calle: se para, saluda y dice algo. Una mascota de paseo abre su menú.
func tocar(donde: Vector2) -> bool:
	for g in get_tree().get_nodes_in_group("mascotas_fuera"):
		if g.modulate.a > 0.5 and Rect2(g.global_position - Vector2(20, 36), Vector2(40, 42)).has_point(donde):
			g.abrir_menu()
			return true
	for v in vecinos:
		if not v.spr.visible or v.spr.modulate.a < 0.5 or not Rect2(a_mundo(v.pos) - Vector2(22, 58), Vector2(44, 64)).has_point(donde):
			continue
		if v.saludado <= 0.0:
			v.saludado = 3.0
			v.alegre = 1.8
			var suyo: String = VillaManager.saludo(StringName(v.skin))
			var quien: String = AlbumManager.nombre(StringName(v.skin))
			_decir(v, "%s: %s" % [quien, suyo if suyo != "" and randf() < 0.5 else FRASES.pick_random()], 3.0)
			AudioManager.play_tono(&"villa_hola", randf_range(0.9, 1.15))
		return true
	return false


## El edificio que hay en ese punto del mundo, el de delante si se pisan: {caja, nombre}.
## Los que no son de VillaManager no tienen nombre; {} si ahí no hay ninguno.
func edificio_en(donde: Vector2) -> Dictionary:
	var p: Vector2 = (donde - VillaDatos.ORIGEN) / 2.0
	var mejor: Dictionary = {}
	for id in VillaDatos.RUINAS:
		if VillaDatos.RUINAS[id].has_point(p):
			mejor = {"caja": VillaDatos.RUINAS[id], "id": id,
				"nombre": VillaManager.proyecto(id).nombre + ("" if VillaManager.esta(id) else ", por restaurar")}
	if mejor.is_empty():
		for r in VillaDatos.EDIFICIOS:
			if r.has_point(p):
				mejor = {"caja": r, "nombre": ""}
	if not mejor.is_empty():
		mejor.caja = Rect2(a_mundo(mejor.caja.position), mejor.caja.size * 2.0)
	return mejor


func _decir(v: Vecino, que: String, dura: float) -> void:
	rotulo(a_mundo(v.pos) - Vector2(0, 86), que, dura)


## Un cartel que se va solo, con `pie` como centro de su borde de abajo.
func rotulo(pie: Vector2, que: String, dura: float) -> void:
	var cartel := Node2D.new()
	cartel.z_index = 60
	add_child(cartel)
	cartel.position = pie
	var cam: Camera2D = get_viewport().get_camera_2d()
	cartel.scale = Vector2.ONE / (cam.zoom.x if cam != null else 1.0)   # siempre a tamaño de lectura
	var caja := PanelContainer.new()
	caja.add_theme_stylebox_override(&"panel", UIPalette.marco("chip", 14.0, 8.0))
	caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := Label.new()
	l.text = que
	l.add_theme_font_size_override(&"font_size", 22)
	l.add_theme_color_override(&"font_color", UIPalette.TEXT)
	caja.add_child(l)
	cartel.add_child(caja)
	caja.position = -caja.get_combined_minimum_size() * Vector2(0.5, 1.0)
	var tw := cartel.create_tween()
	tw.tween_interval(dura)
	tw.tween_property(cartel, "modulate:a", 0.0, 0.4)
	tw.tween_callback(cartel.queue_free)


## La villa entera: cohetes, música y todo el mundo a saltos. Se puede repetir desde su panel.
func fiesta(tras: float = 0.0) -> void:
	if _fiesta > 0.0:
		return
	_fiesta = 24.0
	_prox_cohete = tras
	_guirnalda.queue_redraw()
	AudioManager.poner_musica(&"festival")
	Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), "La villa vuelve a estar entera",
		["Nueve edificios, nueve vecinos y las guirnaldas de la plaza, que se quedan puestas."])


func _seguir_fiesta(delta: float) -> void:
	if _fiesta <= 0.0:
		return
	_fiesta -= delta
	_prox_cohete -= delta
	if _fiesta <= 0.0:
		AudioManager.quitar_musica()
	elif _prox_cohete <= 0.0:
		_prox_cohete = randf_range(0.7, 1.3)
		_cohete()
		for v in vecinos:
			if v.spr.visible and v.alegre <= 0.0 and randf() < 0.35:
				v.alegre = randf_range(1.5, 3.0)


func _cohete() -> void:
	var color: Color = [UIPalette.GOLD, Color("c89bff"), Color("92e8c0"), Color("ec8aa0"), Color("9ee4d8")].pick_random()
	var alto: Vector2 = a_mundo(Vector2(randf_range(420, 1330), randf_range(150, 330)))
	var s := Node2D.new()
	s.z_index = 50
	s.position = alto + Vector2(randf_range(-30, 30), 260)
	s.draw.connect(func(): s.draw_rect(Rect2(-2, -2, 4, 10), color))
	s.modulate = Color(1.6, 1.6, 1.6)
	add_child(s)
	AudioManager.play_tono(&"villa_cohete", randf_range(0.85, 1.15), -4.0)
	var tw := s.create_tween()
	tw.tween_property(s, "position", alto, 0.5).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func():
		for doble in 2:
			var p := CPUParticles2D.new()
			p.one_shot = true
			p.explosiveness = 1.0
			p.amount = 46
			p.lifetime = 1.3
			p.z_index = 50
			p.position = alto
			p.spread = 180.0
			p.gravity = Vector2(0, 70)
			p.damping_min = 60.0
			p.damping_max = 90.0
			p.initial_velocity_min = 90.0 + 70.0 * doble
			p.initial_velocity_max = 110.0 + 80.0 * doble
			p.scale_amount_min = 4.0
			p.scale_amount_max = 6.0
			var g := Gradient.new()
			g.set_color(0, Color.WHITE if doble == 0 else color)
			g.set_color(1, Color(color, 0.0))
			g.add_point(0.65, color)   # entero casi todo el vuelo
			p.color_ramp = g
			p.modulate = Color(1.6, 1.6, 1.6)   # es luz: la noche no lo apaga
			add_child(p)
			p.emitting = true
			p.finished.connect(p.queue_free)
		s.queue_free())


## Banderines de farola a farola en la plaza de la fuente, para siempre.
func _pintar_guirnalda() -> void:
	if not VillaManager.entera():
		return
	var c: Array[Color] = [Color("8e5cc8"), Color("ffe08a"), Color("62bcc4"), Color("ec8aa0")]
	for tramo in [[Vector2(776, 196), Vector2(876, 172)], [Vector2(876, 172), Vector2(976, 196)]]:
		var a: Vector2 = tramo[0]
		var b: Vector2 = tramo[1]
		for i in 26:
			var k: float = i / 25.0
			var p: Vector2 = (a_mundo(a.lerp(b, k) + Vector2(0, sin(PI * k) * 14.0)) / 2.0).round() * 2.0
			_guirnalda.draw_rect(Rect2(p, Vector2(8, 2)), Color("2b1b35"))
			if i % 3 == 1:
				var color: Color = c[(i / 3) % 4]
				for f in 4:
					_guirnalda.draw_rect(Rect2(p + Vector2(f, 2 + f * 2), Vector2(10 - f * 2, 2)), color if f > 0 else color.lightened(0.25))


func _recortar_calles() -> void:
	var visto := Rect2(190, 135, 1370, 545)
	for i in VillaDatos.PUNTOS.size():
		_vecindad.append(VillaDatos.VECINOS[i].filter(func(j): return visto.has_point(VillaDatos.PUNTOS[j])))


func _sprite(tex: Texture2D, columnas: int, filas: int, z: int, padre: Node = self) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.hframes = columnas
	s.vframes = filas
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.z_index = z
	padre.add_child(s)
	return s


static var _mat_gente: ShaderMaterial = null

## Con él, a quien anda por la calle lo tapa lo que tiene delante.
static func material_gente() -> ShaderMaterial:
	if _mat_gente == null:
		_mat_gente = ShaderMaterial.new()
		_mat_gente.shader = load("res://art/shaders/villa_gente.gdshader")
		_mat_gente.set_shader_parameter("capa", CAPA)
		_mat_gente.set_shader_parameter("origen", VillaDatos.ORIGEN)
	return _mat_gente


## Capa para quien pisa ese punto de la calle: por la acera de abajo se pasa por delante
## del edificio; por las demás, por detrás.
func capa_en(donde: Vector2) -> int:
	return _z_sur if (donde.y - VillaDatos.ORIGEN.y) / 2.0 > 519.0 else -16


func _persona(skin: String) -> Sprite2D:
	var tex: Texture2D = load("res://art/sprites/characters/%s.png" % (skin if skin.ends_with("_anim") else skin + "_anim"))
	var s := _sprite(tex, 4, tex.get_height() / 64, -16, _calle)
	s.offset = Vector2(0, -28)
	s.material = material_gente()
	return s


func _nuevo_vecino(i: int) -> void:
	var v := Vecino.new()
	var skin: String = VECINOS[i % VECINOS.size()]
	v.skin = skin
	v.spr = _persona(skin)
	v.vel = 30.0 if skin == "npc_nino_curioso" else randf_range(15.0, 22.0)
	v.lado = Vector2(randf_range(-4, 4), randf_range(-3, 3))
	v.en = randi() % VillaDatos.PUNTOS.size()
	while _vecindad[v.en].is_empty() or VillaDatos.PARADAS.has(v.en) \
			or not Rect2(190, 135, 1370, 545).has_point(VillaDatos.PUNTOS[v.en]):
		v.en = randi() % VillaDatos.PUNTOS.size()
	v.pos = VillaDatos.PUNTOS[v.en] + v.lado
	v.t = randf() * 4.0
	vecinos.append(v)


const PUESTO_MIGAS := Vector2(1215, 262)

## El puesto de bollos de Migas, cuando los ogros ya son vecinos.
func _puesto_de_migas() -> void:
	if not SiegeManager.en_paz() or has_meta(&"migas"):
		return
	set_meta(&"migas", true)
	var m := _persona("ogro_migas")
	m.position = a_mundo(PUESTO_MIGAS + Vector2(-40, 2))
	_tiras.append([m, 2.5, 0.6])
	_vendedores.append(m)
	var p := _sprite(load(ENV % "villa_puesto_ogro"), 1, 1, -16, _calle)
	p.scale = Vector2(2, 2)
	p.position = a_mundo(PUESTO_MIGAS)
	p.offset = Vector2(0, -18)


func _puestos_y_adornos() -> void:
	SiegeManager.paz.connect(_puesto_de_migas)
	_puesto_de_migas()
	for i in VillaDatos.PUESTOS.size():
		var s := _persona(VENDEDORES[i % VENDEDORES.size()])
		s.position = a_mundo(VillaDatos.PUESTOS[i] + Vector2(0, -13))
		_tiras.append([s, 2.5, i * 1.7])
		_vendedores.append(s)
	var f := _sprite(load(ENV % "villa_fuente"), 6, 1, -16, _calle)
	f.scale = Vector2(2, 2)
	f.position = a_mundo(VillaDatos.FUENTE)
	f.offset = Vector2(0, -31)   # el mismo encaje que ciudad.pega()
	_tiras.append([f, 8.0, 0.0])
	_fuente = f
	for i in VillaDatos.HUMO.size():
		var h := _sprite(load(ENV % "villa_humo"), 8, 1, -14)
		h.scale = Vector2(2, 2)
		h.offset = Vector2(4, -20)
		h.position = a_mundo(VillaDatos.HUMO[i])
		h.modulate.a = 0.75
		_tiras.append([h, 4.0, i * 2.3])
	for i in VillaDatos.VELAS.size():
		var l := _sprite(load(ENV % "villa_llama"), 4, 1, -9)
		l.scale = Vector2(2, 2)
		l.offset = Vector2(0, -5)
		l.position = VillaDatos.VELAS[i] + Vector2(1, 2)
		_tiras.append([l, 7.0, i * 1.3])
	for i in 4:
		var m := _sprite(load("res://art/sprites/environment/butterfly.png"), 2, 1, -14)
		m.scale = Vector2(2, 2)
		m.modulate = [Color.WHITE, Color(0.7, 0.9, 1.3), Color(1.2, 0.8, 1.2)][i % 3]
		_mariposas.append(m)
		_tiras.append([m, 9.0, i])


func _palomas() -> void:
	for casa in PALOMARES:
		for i in 4:
			var p := Paloma.new()
			p.spr = _sprite(load(ENV % "villa_paloma"), 6, 1, -16, _calle)
			p.spr.scale = Vector2(2, 2)
			p.spr.offset = Vector2(0, -6)
			p.casa = casa + Vector2(i * 13 - 20 + randf_range(-5, 5), randf_range(-9, 7))
			p.pos = p.casa
			p.t = randf() * 5.0
			palomas.append(p)


func _luces() -> void:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.8))
	g.set_color(1, Color(1, 1, 1, 0))
	_halo = GradientTexture2D.new()
	_halo.gradient = g
	_halo.fill = GradientTexture2D.FILL_RADIAL
	_halo.fill_from = Vector2(0.5, 0.5)
	_halo.fill_to = Vector2(1.0, 0.5)
	var suma := CanvasItemMaterial.new()
	suma.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for z in [-11, -8]:   # la de la calle queda bajo el edificio
		var n := Node2D.new()
		n.z_index = z
		n.material = suma
		add_child(n)
		if z == -11:
			_luz_calle = n
			n.draw.connect(_pintar_luz_calle)
		else:
			_luz_sala = n
			n.draw.connect(_pintar_luz_sala)


func _foco(n: Node2D, en: Vector2, radio: float, c: Color) -> void:
	n.draw_texture_rect(_halo, Rect2(en - Vector2(radio, radio), Vector2(radio, radio) * 2.0), false, c)


func _pintar_luz_calle() -> void:
	if _noche < 0.03:
		return
	for i in VillaDatos.FAROLAS.size():
		var p: Vector2 = a_mundo(VillaDatos.FAROLAS[i])
		var k: float = _noche * (0.5 + 0.05 * sin(_t * 3.0 + i * 2.0))
		_foco(_luz_calle, p + Vector2(0, -76), 54.0, Color(0.55, 1.0, 0.9, k))
		_foco(_luz_calle, p, 92.0, Color(0.35, 0.75, 0.75, k * 0.55))
	if VillaManager.esta(&"obelisco"):   # el obelisco vuelve a alumbrar
		var o: Rect2 = VillaDatos.RUINAS[&"obelisco"]
		_foco(_luz_calle, a_mundo(Vector2(o.get_center().x, o.position.y + 8)), 150.0 + 14.0 * sin(_t * 1.3), Color(0.75, 0.5, 1.0, _noche * 0.7))
	for v in vecinos:   # quien sale de noche lleva candil
		if v.spr.visible and v.spr.modulate.a > 0.5:
			_foco(_luz_calle, a_mundo(v.pos) + Vector2(0, -18), 58.0, Color(1.0, 0.7, 0.35, _noche * 0.5))
	for c in get_tree().get_nodes_in_group("customers"):
		if c._fuera and c.modulate.a > 0.5:
			_foco(_luz_calle, c.global_position + Vector2(0, -18), 58.0, Color(1.0, 0.7, 0.35, _noche * 0.5))
	for i in 34:        # luciérnagas
		var base := Vector2(230 + fposmod(i * 397.0, 1290.0), (178 + i * 5 % 66) if i % 2 == 0 else (572 + i * 7 % 70))
		var p: Vector2 = a_mundo(base) + Vector2(sin(_t * 0.5 + i) * 34.0, cos(_t * 0.7 + i * 2.1) * 20.0)
		var k: float = _noche * clampf(sin(_t * 1.6 + i * 1.9) * 1.4, 0.0, 1.0)
		_foco(_luz_calle, p, 13.0, Color(0.8, 1.0, 0.4, k * 0.8))
		_luz_calle.draw_rect(Rect2((p / 2.0).floor() * 2.0, Vector2(2, 2)), Color(1.0, 1.0, 0.7, k))


func _pintar_luz_sala() -> void:
	for i in VillaDatos.VELAS.size():
		var k: float = (0.10 + 0.26 * _noche) * (1.0 + 0.12 * sin(_t * 7.0 + i * 2.0) + 0.08 * sin(_t * 11.3 + i))
		_foco(_luz_sala, VillaDatos.VELAS[i] + Vector2(0, -8), 74.0, Color(1.0, 0.72, 0.36, k))


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	delta = minf(delta, 0.1)
	_t += delta
	var clientes: Array = get_tree().get_nodes_in_group("customers")
	_desde_dentro.assign(clientes.map(func(c): return String(c.skin_name)))
	var noche: float = CalendarManager.get_darkness()
	if absf(noche - _noche) > 0.002:
		_noche = noche
		var villa := get_tree().get_first_node_in_group("fondo_villa") as CanvasItem
		if villa != null and villa.material is ShaderMaterial:
			villa.material.set_shader_parameter("noche", noche)
	for x in _tiras:
		(x[0] as Sprite2D).frame_coords = Vector2i(int(_t * x[1] + x[2]) % (x[0] as Sprite2D).hframes, 0)
	_mover_corral()
	for s in _vendedores:   # al anochecer se cierran los puestos
		s.visible = _noche < 0.75 and (s.position.y < a_mundo(Vector2(0, 640)).y or VillaManager.esta(&"mercado"))
	var fachada := get_tree().get_first_node_in_group("fachada_emporio") as FachadaEmporio
	_z_sur = FachadaEmporio.Z_TEJADO + 1 if fachada != null and fachada.tapado > 0.0 else -9
	var salen: int = roundi(lerpf(GENTE_DIA, GENTE_NOCHE, _noche))
	for i in vecinos.size():
		_mover_vecino(vecinos[i], i < salen and (i < GENTE_POCA or VillaManager.esta(VillaManager.PROYECTOS[i - GENTE_POCA].id))
				and vecinos[i].skin not in _desde_dentro, delta)
	for p in palomas:
		_mover_paloma(p, delta)
	for i in _mariposas.size():
		var c := Vector2(360 + i * 300, 226 if i % 2 == 0 else 590)
		_mariposas[i].visible = _noche < 0.4
		_mariposas[i].position = a_mundo(c) + Vector2(sin(_t * 0.6 + i) * 60.0 + sin(_t * 2.3 + i) * 12.0, cos(_t * 0.9 + i * 2.0) * 28.0 + sin(_t * 5.0) * 4.0)
	_cruzar_escoba(delta)
	_cruzar_bandada(delta)
	_seguir_fiesta(delta)
	_luz_calle.queue_redraw()
	_luz_sala.queue_redraw()


# --- Vecinos -----------------------------------------------------------------

func _mover_vecino(v: Vecino, sale: bool, delta: float) -> void:
	# De noche se van a casa: empiezan a desvanecerse al llegar a una esquina.
	sale = sale or v.alegre > 0.0 or v.conmigo > 0.0   # salvo que haya algo que celebrar o a quien acariciar
	var alfa: float = v.spr.modulate.a
	if sale or v.a < 0 or alfa < 1.0:
		alfa = move_toward(alfa, 1.0 if sale else 0.0, delta)
	v.spr.modulate.a = alfa
	v.spr.visible = alfa > 0.0
	if not v.spr.visible:
		_dejar_parada(v)
		return
	v.t += delta
	v.saludado = maxf(0.0, v.saludado - delta)
	if v.alegre > 0.0:
		v.alegre -= delta
		_ver_bocadillo(v, v.alegre > 0.0, 3)
		v.spr.flip_h = false
		v.spr.frame_coords = Vector2i(int(v.t * 6.0) % 4, 0)
		v.spr.position = (a_mundo(v.pos) - Vector2(0, absf(sin(v.t * 7.0)) * 10.0)).round()
		return
	if v.conmigo > 0.0:
		v.conmigo -= delta
		_ver_bocadillo(v, v.conmigo > 0.0 and v.conmigo < 2.0, 3)
		v.spr.flip_h = v.mira == "left"
		v.spr.frame_coords = Vector2i(int(v.t * 2.5) % 4, FILA[v.mira])
		v.spr.position = a_mundo(v.pos).round()
		return
	if v.a < 0:
		v.espera -= delta
		_charlar(v)
		if v.espera <= 0.0:
			_dejar_parada(v)
			_elegir_destino(v)
	else:
		var meta: Vector2 = _punto(v, v.a)
		var va: Vector2 = meta - v.pos
		if absf(va.x) > absf(va.y) * 0.8:
			v.mira = "right" if va.x > 0.0 else "left"
		else:
			v.mira = "down" if va.y > 0.0 else "up"
		v.pos = v.pos.move_toward(meta, v.vel * delta)
		if v.pos == meta:
			v.de = v.en
			v.en = v.a
			if not sale:
				v.spr.modulate.a = minf(alfa, 0.99)
			if VillaDatos.PARADAS.has(v.en):
				v.a = -1
				v.mira = VillaDatos.PARADAS[v.en]
				# En las paradas de dos se espera más, a ver si viene alguien.
				v.espera = randf_range(7.0, 14.0) * (2.0 if _pareja(v.en) >= 0 else 1.0)
			else:
				_elegir_destino(v)
	var anda: bool = v.a >= 0
	v.spr.flip_h = v.mira == "left"
	v.spr.frame_coords = Vector2i(int(v.t * (v.vel * 0.38 if anda else 2.5)) % 4, FILA[v.mira] + int(anda))
	v.spr.position = a_mundo(v.pos).round()
	v.spr.z_index = capa_en(v.spr.position)


func _punto(v: Vecino, i: int) -> Vector2:
	return VillaDatos.PUNTOS[i] + (Vector2.ZERO if VillaDatos.PARADAS.has(i) else v.lado)


func _elegir_destino(v: Vecino) -> void:
	var opciones: Array = _vecindad[v.en].filter(func(j): return j != v.de and not _ocupadas.has(j))
	var paradas: Array = opciones.filter(func(j): return VillaDatos.PARADAS.has(j))
	# Si ya hay alguien esperando conversación, se va siempre a su lado.
	var con_alguien: Array = paradas.filter(func(j): return _pareja(j) >= 0 and _ocupadas.has(_pareja(j)))
	if not paradas.is_empty() and v.de >= 0 and not VillaDatos.PARADAS.has(v.de) and (randf() < 0.45 or not con_alguien.is_empty()):
		v.a = (paradas if con_alguien.is_empty() else con_alguien).pick_random()
		_ocupadas[v.a] = v
		return
	opciones = opciones.filter(func(j): return not VillaDatos.PARADAS.has(j))
	if opciones.is_empty():
		opciones = _vecindad[v.en].filter(func(j): return not VillaDatos.PARADAS.has(j))
	v.a = opciones.pick_random() if not opciones.is_empty() else -1
	if v.a < 0:
		v.espera = 2.0


## La parada de enfrente, si esta es de dos; -1 si no.
static func _pareja(i: int) -> int:
	if not VillaDatos.PARADAS[i] in ["left", "right"]:
		return -1
	for j in VillaDatos.PARADAS:
		if j != i and VillaDatos.PARADAS[j] in ["left", "right"] \
				and VillaDatos.PUNTOS[i].distance_to(VillaDatos.PUNTOS[j]) < 32.0:
			return j
	return -1


func _charlar(v: Vecino) -> void:
	var o: int = _pareja(v.en) if VillaDatos.PARADAS.has(v.en) else -1
	var otro: Vecino = _ocupadas.get(o)
	var habla: bool = otro != null and otro.a < 0 and (int(_t / 2.4) % 2 == 0) == (v.en < o)
	_ver_bocadillo(v, habla, 3 if int(_t / 4.8) % 3 == 2 else mini(int(fposmod(_t, 2.4) * 2.5), 2))


func _ver_bocadillo(v: Vecino, si: bool, cual: int) -> void:
	if si and v.bocadillo == null:
		v.bocadillo = _sprite(load(ENV % "villa_charla"), 4, 1, 0, v.spr)
		v.bocadillo.scale = Vector2(2, 2)
		v.bocadillo.position = Vector2(8, -68)
	if v.bocadillo != null:
		v.bocadillo.visible = si
		v.bocadillo.frame = cual


func _dejar_parada(v: Vecino) -> void:
	if _ocupadas.get(v.en) == v:
		_ocupadas.erase(v.en)
	if v.a >= 0 and _ocupadas.get(v.a) == v:
		_ocupadas.erase(v.a)
	if v.bocadillo != null:
		v.bocadillo.visible = false


# --- Palomas -----------------------------------------------------------------

func _mover_paloma(p: Paloma, delta: float) -> void:
	p.t += delta
	if p.vuela != Vector2.ZERO:
		p.espera -= delta
		p.pos += p.vuela * delta
		p.spr.frame = 3 + [0, 1, 2, 1][int(p.t * 12.0) % 4]
		p.spr.modulate.a = move_toward(p.spr.modulate.a, 0.0, delta * 0.6)
		p.spr.z_index = -14
		if p.espera <= 0.0 and _noche < 0.5 and not _hay_alguien(p.casa, 40.0):
			p.vuela = Vector2.ZERO
			p.pos = p.casa
	else:
		p.spr.modulate.a = move_toward(p.spr.modulate.a, 1.0, delta)
		p.spr.z_index = _z_sur if p.pos.y > 519.0 else -16
		var ciclo: float = fposmod(p.t, 5.0)
		p.spr.frame = 1 if (ciclo > 1.0 and ciclo < 2.6 and int(ciclo * 5.0) % 2 == 0) else 0
		if ciclo > 4.2:
			p.spr.frame = 2 if int(ciclo * 8.0) % 2 == 0 else 0
			p.pos.x += (-4.0 if p.spr.flip_h else 4.0) * delta
		elif ciclo < delta:
			p.spr.flip_h = p.pos.x > p.casa.x
		if _noche > 0.7 or _hay_alguien(p.pos, 17.0):
			var lado: float = -1.0 if randf() < 0.5 else 1.0
			p.vuela = Vector2(lado * randf_range(30, 55), randf_range(-60, -38))
			p.spr.flip_h = lado < 0.0
			p.espera = randf_range(9.0, 18.0)
	p.spr.position = a_mundo(p.pos).round()


func _hay_alguien(en: Vector2, radio: float) -> bool:
	for v in vecinos:
		if v.spr.visible and v.a >= 0 and v.pos.distance_squared_to(en) < radio * radio:
			return true
	for g in get_tree().get_nodes_in_group("mascotas_fuera"):
		if g.velocity != Vector2.ZERO and ((g.global_position - VillaDatos.ORIGEN) / 2.0).distance_squared_to(en) < radio * radio:
			return true
	return false


# --- Lo que cruza el cielo ---------------------------------------------------

static func estela() -> CPUParticles2D:
	var e := CPUParticles2D.new()
	e.amount = 18
	e.lifetime = 1.3
	e.local_coords = false
	e.position = Vector2(20, 12)
	e.gravity = Vector2(0, 14)
	e.spread = 180.0
	e.initial_velocity_min = 2.0
	e.initial_velocity_max = 9.0
	e.scale_amount_min = 2.0
	e.scale_amount_max = 4.0
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.95, 0.7))
	g.set_color(1, Color(0.7, 0.5, 1.0, 0.0))
	e.color_ramp = g
	return e


func _cruzar_escoba(delta: float) -> void:
	if _escoba == null:
		_prox_escoba -= delta
		if _prox_escoba > 0.0:
			return
		_escoba = _sprite(load(ENV % ("villa_escoba_a" if randf() < 0.6 else "villa_escoba_b")), 2, 1, -13)
		_escoba.scale = Vector2(2, 2)
		var izq: bool = randf() < 0.5
		_escoba.flip_h = not izq
		_escoba.position = a_mundo(Vector2(1600 if izq else 150, randf_range(200, 236)))
		_escoba.set_meta("y", _escoba.position.y)
		var e := estela()
		e.position = Vector2(20 if izq else -20, 12)
		_escoba.add_child(e)
		return
	_escoba.position.x += (120.0 if _escoba.flip_h else -120.0) * delta
	_escoba.position.y = _escoba.get_meta("y") + sin(_t * 1.8) * 12.0
	_escoba.frame = int(_t * 8.0) % 2
	if absf(_escoba.position.x - a_mundo(Vector2(875, 0)).x) > 1480.0:
		_escoba.queue_free()
		_escoba = null
		_prox_escoba = randf_range(60.0, 130.0)


func _cruzar_bandada(delta: float) -> void:
	if _bandada.is_empty():
		_prox_bandada -= delta
		if _prox_bandada > 0.0 or _noche > 0.5:
			return
		var y: float = randf_range(190, 230) if randf() < 0.5 else randf_range(590, 640)
		for i in 5:
			var s := _sprite(load(ENV % "bird_fly"), 4, 1, -13)
			s.position = a_mundo(Vector2(150 - 26 * ((i + 1) / 2), y + 13 * ((i + 1) / 2) * (1 if i % 2 == 0 else -1)))
			_bandada.append(s)
		return
	for i in _bandada.size():
		_bandada[i].position.x += 150.0 * delta
		_bandada[i].frame = int(_t * 9.0 + i * 1.5) % 4
	if _bandada[0].position.x > a_mundo(Vector2(1680, 0)).x:
		for s in _bandada:
			s.queue_free()
		_bandada.clear()
		_prox_bandada = randf_range(25.0, 55.0)
