class_name EpisodioMaga
extends Episodio
## Un capítulo de la historia de la maga (ver HistoriaMaga). A diferencia de los de
## clientes, entra y sale gente, cambia el decorado y puede haber varias hojas.

const TIBIA := Color(1.1, 1.04, 0.95)   ## la abuela, hecha de luz

var cual: int = 0
var _sin_maga: bool = false
var _fondo: TextureRect


static func poner_en(arbol: SceneTree, i: int) -> EpisodioMaga:
	if not se_puede(arbol):
		return null
	var e := EpisodioMaga.new()
	e.cual = i
	e.ep = HistoriaMaga.CAPITULOS[i]
	e.skin = HistoriaMaga.ABUELA
	e.nombre = "La maga"
	e._guion = e.ep.guion.duplicate()
	arbol.current_scene.add_child(e)
	return e


func _vestir() -> void:
	super()
	_fondo = _velo.get_child(0)
	_cliente.hide()


func _di(f: Array) -> void:
	match f[0]:
		HistoriaMaga.ENTRA:
			_entra(f[1], f[2])
			_seguir([])
		HistoriaMaga.FONDO:
			_a_otro(f[1])
			_sin_maga = not f[2]
			_seguir([])
		HistoriaMaga.SUENA:
			AudioManager.play_escena(f[1])
			_seguir([])
		HistoriaMaga.SI_ESTRELLA:
			_seguir(f[2 if EndingManager.emporium_completed_flag else 1])
		Episodios.PAGINA:
			_hoja.queue_free()
			_montar_hoja(ep.paginas[f[1]])
			if ep.paginas[f[1]][0] == "":
				_hoja_con_dibujo("plano")
			if not _cliente.visible:   # a solas, que no le tape la cara
				_hoja.offset_left += 330
				_hoja.offset_right += 330
			super(f)
		_:
			super(f)


func _entra(quien: StringName, su_nombre: String) -> void:
	_cliente.visible = quien != &""
	if quien == &"":
		return
	nombre = su_nombre
	if quien != skin:
		skin = quien
		_cliente.queue_free()
		_cliente = ActorVN.new("res://art/sprites/ui/clientes/%s_" % skin, CARA_CLIENTE)
		_velo.add_child(_cliente)
		_velo.move_child(_cliente, _maga.get_index())
	if quien == HistoriaMaga.ABUELA and not _sin_maga:   # no es un recuerdo: ha venido
		for c in _cliente.get_children():
			c.modulate = TIBIA
	_cliente.modulate = Color(APAGADO, 0.0)
	_cliente.bajada = 60.0
	create_tween().tween_property(_cliente, "bajada", 0.0, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## El decorado de antes se queda encima y se va borrando.
func _a_otro(cual_fondo: String) -> void:
	var viejo: TextureRect = _fondo.duplicate()
	_fondo.add_sibling(viejo)
	_fondo.texture = load("res://art/sprites/ui/episodios/%s.png" % cual_fondo)
	var tw := viejo.create_tween()
	tw.tween_property(viejo, "modulate:a", 0.0, 1.1)
	tw.tween_callback(viejo.queue_free)


func _mover(delta: float) -> void:
	super(delta)
	_maga.visible = not _sin_maga


func _apuntar() -> void:
	AlbumManager.ver_capitulo(cual, decision)
