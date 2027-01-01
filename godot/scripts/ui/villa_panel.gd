extends PanelContainer
## Restaurar la villa: una ficha por proyecto, con su dibujo de ahora (en ruinas o ya
## arreglado), lo que cuesta y lo que trae.

const PANEL_NAME: StringName = &"villa"
const VILLA: Texture2D = preload("res://art/sprites/tiles/city_plot.png")

var _lista: VBoxContainer
var _titulo: Label
var _botones: Dictionary = {}


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(900, 760)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 10)
	add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	_titulo = Label.new()
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UIPalette.fuente(_titulo)
	_titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	cab.add_child(_titulo)
	var ver := Button.new()
	ver.text = "Ver la villa"
	ver.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(ver)
	ver.pressed.connect(_ver)
	cab.add_child(ver)
	_otra = Button.new()
	_otra.text = "Repetir la fiesta"
	_otra.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(_otra)
	_otra.pressed.connect(func():
		await _ver()
		(get_tree().get_first_node_in_group("villa_viva") as VillaViva).fiesta(1.0))
	cab.add_child(_otra)
	var x := Button.new()
	x.text = "×"
	x.focus_mode = Control.FOCUS_NONE
	x.custom_minimum_size.x = 48
	UIPalette.fuente(x)
	x.pressed.connect(UIManager.close_active)
	cab.add_child(x)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	_lista = VBoxContainer.new()
	_lista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lista.add_theme_constant_override(&"separation", 8)
	s.add_child(_lista)
	visibility_changed.connect(func():
		if visible:
			_montar())
	InventoryManager.coins_changed.connect(func(_n):
		if visible:
			_precios())


var _otra: Button


func _montar() -> void:
	_otra.visible = VillaManager.entera()
	_titulo.text = "La villa: %d de %d" % [VillaManager.hechos.size(), VillaManager.PROYECTOS.size()]
	_botones.clear()
	for c in _lista.get_children():
		c.queue_free()
	for p in VillaManager.PROYECTOS:
		_lista.add_child(_ficha(p))
	_precios()


## Recorte de la villa, con el parche de ruina encima si sigue sin arreglar.
static func dibujo(id: StringName, rota: bool) -> Control:
	var r: Rect2 = VillaDatos.RUINAS[id]
	var lado: float = minf(160.0 / r.size.x, 150.0 / r.size.y)
	var caja := Control.new()
	caja.custom_minimum_size = Vector2(170, 156)
	caja.clip_contents = true
	var at := AtlasTexture.new()
	at.atlas = VILLA
	at.region = Rect2(r.position * 2.0, r.size * 2.0)
	for t in [at, load("res://art/sprites/environment/villa_ruina_%s.png" % id) if rota else null]:
		if t == null:
			continue
		var i := MesaMezcla._icono(t, 0)
		i.stretch_mode = TextureRect.STRETCH_SCALE
		i.size = r.size * lado
		i.position = (caja.custom_minimum_size - i.size) * 0.5
		caja.add_child(i)
	return caja


func _ficha(p: Dictionary) -> Control:
	var hecho: bool = VillaManager.esta(p.id)
	var caja := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = UIPalette.fondo(UIPalette.SURFACE if not hecho else UIPalette.SURFACE_LO, 0.95)
	sb.border_color = UIPalette.OK if hecho else UIPalette.borde(0.5)
	sb.set_border_width_all(1)
	UIPalette.pixelar(sb)
	sb.set_content_margin_all(10)
	caja.add_theme_stylebox_override(&"panel", sb)
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 14)
	caja.add_child(f)
	f.add_child(dibujo(p.id, not hecho))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	f.add_child(v)
	var t := Label.new()
	t.text = p.nombre
	UIPalette.fuente(t)
	t.add_theme_color_override(&"font_color", UIPalette.TEXT)
	v.add_child(t)
	v.add_child(MesaMezcla._texto(p.historia, UIPalette.TEXT_DIM))
	v.add_child(MesaMezcla._texto(p.ventaja, UIPalette.OK if hecho else UIPalette.GOLD))
	var quien: String = AlbumManager.nombre(p.vecino)
	v.add_child(MesaMezcla._texto(("%s pasea ahora por aquí." if hecho else "Quiere volver: %s.") % quien, UIPalette.TEXT_DIM))
	if hecho:
		if p.id == MascotaManager.LUGAR:
			var ir := Button.new()
			ir.text = "Entrar"
			ir.custom_minimum_size = Vector2(190, 66)
			ir.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			ir.focus_mode = Control.FOCUS_NONE
			UIPalette.fuente(ir)
			ir.pressed.connect(func(): UIManager.open(&"mascotas"))
			f.add_child(ir)
		return caja
	var b := Button.new()
	b.custom_minimum_size = Vector2(190, 66)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.focus_mode = Control.FOCUS_NONE
	b.icon = load("res://art/sprites/ui/res_coin.png")
	b.text = NumFormat.short(p.coste)
	b.tooltip_text = "Restaurar %s" % p.nombre
	UIPalette.fuente(b)
	b.pressed.connect(_restaurar.bind(p.id))
	f.add_child(b)
	_botones[p.id] = b
	return caja


func _precios() -> void:
	for id in _botones:
		if is_instance_valid(_botones[id]):
			_botones[id].disabled = InventoryManager.arcane_coins < VillaManager.proyecto(id).coste


func _ver() -> void:
	UIManager.close_active()
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam.get_current_zone().name == &"natural":
		cam.goto_zone(&"taller")
		await cam.zone_changed
		await get_tree().create_timer(1.0).timeout
	cam.salir_fuera()


## Sale fuera antes de pagar: lo bonito es verlo cambiar.
func _restaurar(id: StringName) -> void:
	if InventoryManager.arcane_coins < VillaManager.proyecto(id).coste:
		return
	await _ver()
	await get_tree().create_timer(0.8).timeout
	VillaManager.restaurar(id)
