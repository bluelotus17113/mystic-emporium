class_name PanelTabs
extends Control
## Tira de pestañas de los paneles agrupados. Se pega al borde superior del panel
## que esté abierto y deja saltar a sus hermanos de grupo sin cerrar nada.
##
## Vive FUERA de los paneles a propósito: así ninguno de los siete tiene que
## cambiar su escena ni su script. Escucha a UIManager, y si el panel que se abre
## pertenece a un grupo, se muestra con las pestañas de ese grupo.

## Grupos de la barra de acciones. El primero de cada lista es el que abre el
## botón del HUD la primera vez; después se recuerda el último visitado.
## `icono` es el nombre de un fichero de art/sprites/ui/glyph/. Antes eran emoji
## (🧱 🧑 ⬆ 📖 🏅 📔 👕) y los dibujaba la fuente del sistema operativo: otro
## estilo, otra escala y ningún control sobre el color.
const GRUPOS: Dictionary = {
	&"comercio": [
		{"id": &"build", "icono": "tab_build", "label": "Construir"},
		{"id": &"shop", "icono": "tab_workers", "label": "Ayudantes"},
		{"id": &"upgrades", "icono": "tab_upgrade", "label": "Mejoras"},
		{"id": &"villa", "icono": "tab_villa", "label": "Villa"},
		{"id": &"isla", "icono": "tab_isla", "label": "Isla"},
	],
	&"archivo": [
		{"id": &"recipe_book", "icono": "tab_recipes", "label": "Recetario"},
		{"id": &"stats", "icono": "tab_progress", "label": "Progreso"},
		{"id": &"album", "icono": "tab_album", "label": "Álbum"},
		{"id": &"wardrobe", "icono": "tab_wardrobe", "label": "Armario"},
	],
}

const ALTO: float = 45.0
const SEPARACION: int = 4

## Último panel visitado de cada grupo, para que el botón del HUD te devuelva
## donde estabas en vez de resetear siempre a la primera pestaña.
static var _ultimo: Dictionary = {}


## Panel que debe abrir el botón de `grupo`. Sin historia, el primero de la lista.
static func panel_de_entrada(grupo: StringName) -> StringName:
	var tabs: Array = GRUPOS.get(grupo, [])
	if tabs.is_empty():
		return &""
	var a_la_vista: Array = tabs.map(func(t): return t.id).filter(TutorialManager.esta_abierto)
	return _ultimo.get(grupo, tabs[0].id if a_la_vista.is_empty() else a_la_vista[0])


## ¿Hay ya alguna pestaña que enseñar?
static func abierto(grupo: StringName) -> bool:
	return GRUPOS[grupo].any(func(t): return TutorialManager.esta_abierto(t.id))


static func grupo_de(panel_name: StringName) -> StringName:
	for grupo in GRUPOS:
		for t in GRUPOS[grupo]:
			if t.id == panel_name:
				return grupo
	return &""


var _fila: HBoxContainer
var _panel_activo: Control = null


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(0, ALTO)
	_fila = HBoxContainer.new()
	_fila.add_theme_constant_override(&"separation", SEPARACION)
	_fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fila)
	hide()
	set_process(false)
	UIManager.panel_opened.connect(_on_panel_opened)
	UIManager.panel_closed.connect(func(_p: StringName): _cerrar())


func _on_panel_opened(panel_name: StringName) -> void:
	var grupo: StringName = grupo_de(panel_name)
	if grupo == &"":
		_cerrar()
		return
	_ultimo[grupo] = panel_name
	_panel_activo = UIManager.get_panel(panel_name)
	if _panel_activo == null:
		_cerrar()
		return
	_pintar(grupo, panel_name)
	show()
	set_process(true)
	_seguir_al_panel()


func _cerrar() -> void:
	_panel_activo = null
	hide()
	set_process(false)


func _process(_delta: float) -> void:
	# La apertura de UIManager anima escala y posición, así que la tira persigue
	# al panel en vez de colocarse una sola vez y quedarse descuadrada.
	if visible:
		_seguir_al_panel()


func _seguir_al_panel() -> void:
	if not is_instance_valid(_panel_activo):
		_cerrar()
		return
	var caja: Rect2 = _caja_visible(_panel_activo)
	var ancho: float = _fila.get_combined_minimum_size().x
	size = Vector2(ancho, ALTO)
	global_position = Vector2(
		caja.position.x,
		maxf(0.0, caja.position.y - ALTO + 2.0))


## Rect de la caja que se VE, no del Control registrado: `upgrades` se registra
## como un Control a pantalla completa con el panel de verdad centrado dentro, y
## sin esto la tira se pegaría al borde superior del monitor.
func _caja_visible(p: Control) -> Rect2:
	var r: Rect2 = p.get_global_rect()
	if r.size.x < get_viewport_rect().size.x * 0.95:
		return r
	for c in p.get_children():
		if c is PanelContainer:
			return (c as PanelContainer).get_global_rect()
	return r


func _pintar(grupo: StringName, actual: StringName) -> void:
	for c in _fila.get_children():
		c.queue_free()
	for t in GRUPOS[grupo].filter(func(t): return TutorialManager.esta_abierto(t.id)):
		_fila.add_child(_boton(t, t.id == actual))


func _boton(t: Dictionary, es_actual: bool) -> Button:
	var b := Button.new()
	b.text = t.label
	b.icon = load("res://art/sprites/ui/glyph/%s.png" % t.icono)
	b.custom_minimum_size = Vector2(0, ALTO)
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	b.add_theme_constant_override(&"outline_size", 0)
	b.add_theme_constant_override(&"h_separation", 7)
	b.add_theme_color_override(&"font_color",
		UIPalette.TEXT if es_actual else UIPalette.TEXT_DIM)
	b.add_theme_color_override(&"font_disabled_color", UIPalette.TEXT)
	b.add_theme_color_override(&"font_hover_color", UIPalette.TEXT)
	b.add_theme_color_override(&"icon_disabled_color", Color.WHITE)
	b.add_theme_stylebox_override(&"normal", _estilo(es_actual))
	b.add_theme_stylebox_override(&"hover", _estilo(true))
	b.add_theme_stylebox_override(&"pressed", _estilo(true))
	b.add_theme_stylebox_override(&"disabled", _estilo(true))
	# La pestaña activa no hace nada: pulsarla no debe cerrar el panel que miras.
	b.disabled = es_actual
	if not es_actual:
		b.pressed.connect(func(): UIManager.open(t.id))
	return b


func _estilo(activa: bool) -> StyleBoxTexture:
	return UIPalette.marco("pestana_activa" if activa else "pestana", 12.0, 3.0)
