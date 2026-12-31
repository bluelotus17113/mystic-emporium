extends Node
## Single-panel orchestrator. Scenes register their popup panels here at _ready
## y piden a UIManager open/close, asegurando que solo uno esté visible a la vez.
## También centraliza animaciones cozy (fade + scale) y sonidos suaves de transición.

signal panel_opened(panel_name: StringName)
signal panel_closed(panel_name: StringName)
signal panel_en_compania(panel_name: StringName)   ## lo han pedido, pero en la ventanita no cabe

const ANIM_OPEN_DURATION: float = 0.34
const ANIM_CLOSE_DURATION: float = 0.18
const ANIM_FADE_DURATION: float = 0.22

## Los paneles de antes se dibujaron para una pantalla más pequeña: se agrandan enteros
## en vez de subirles la letra uno a uno. El resto ya está hecho a este tamaño.
const ESCALA: Dictionary = {
	&"research": 1.33, &"shop": 1.33, &"stats": 1.33, &"generator": 1.33, &"upgrades": 1.33,
	&"wardrobe": 1.33,
	&"orders": 1.2, &"settings": 1.2, &"recipe_book": 1.2, &"workstation": 1.2,
}

var _panels: Dictionary = {}  # name -> Control
var _active_panel_name: StringName = &""
var _tweens: Dictionary = {}  # Control -> Tween (para matar el anterior si reabres rápido)


func _ready() -> void:
	UIPalette.enchufar_simbolos()


func register_panel(panel_name: StringName, panel: Control) -> void:
	if panel == null:
		return
	_panels[panel_name] = panel
	panel.set_meta(&"tamano", panel.size)
	panel.hide()


func unregister_panel(panel_name: StringName) -> void:
	if _active_panel_name == panel_name:
		_active_panel_name = &""
	_panels.erase(panel_name)


func toggle(panel_name: StringName) -> void:
	if _active_panel_name == panel_name:
		close_active()
		return
	open(panel_name)


func open(panel_name: StringName) -> void:
	if not _panels.has(panel_name):
		push_warning("[UI] Unknown panel: %s" % panel_name)
		return
	if WindowController.is_compact():
		panel_en_compania.emit(panel_name)
		return
	close_active()
	var p: Control = _panels[panel_name]
	animate_open(p)
	_active_panel_name = panel_name
	panel_opened.emit(panel_name)


func close_active() -> void:
	if _active_panel_name == &"":
		return
	var p: Control = _panels.get(_active_panel_name)
	if p != null:
		animate_close(p)
	var was: StringName = _active_panel_name
	_active_panel_name = &""
	panel_closed.emit(was)


func is_open(panel_name: StringName) -> bool:
	return _active_panel_name == panel_name


func get_active_panel_name() -> StringName:
	return _active_panel_name


func get_panel(panel_name: StringName) -> Control:
	return _panels.get(panel_name)


## ---------- Animaciones cozy reutilizables ----------

func animate_open(target: Control) -> void:
	# Cozy pop-in: fade + scale con overshoot tipo "back" + slight y-offset que se asienta.
	_kill_tween(target)
	target.show()
	target.modulate = Color(1, 1, 1, 0)
	# Un instante después, cuando el panel ya se ha rellenado y se sabe cuánto mide.
	var espera := create_tween()
	espera.tween_interval(0.02)
	espera.tween_callback(_entrar.bind(target))
	_tweens[target] = espera


func _entrar(target: Control) -> void:
	# Rellenarlo lo estira (lo viejo aún no se ha ido) y solo no vuelve a encoger.
	var en: Vector2 = target.position + target.size * 0.5
	target.size = target.get_meta(&"tamano", Vector2.ZERO)   # nunca menos de lo que pide
	target.position = en - target.size * 0.5
	target.pivot_offset = target.size * 0.5
	# Al tamaño que le toca, o lo que quepa en la ventana.
	# Arriba van las pestañas; si las lleva, debajo de la barra para no pisarla.
	var arriba: float = 64.0 if PanelTabs.grupo_de(_panels.find_key(target)) == &"" else 142.0
	var hueco: Vector2 = target.get_viewport_rect().size - Vector2(40, 20.0 + arriba)
	var k: float = minf(ESCALA.get(_panels.find_key(target), 1.0), minf(hueco.x / target.size.x, hueco.y / target.size.y))
	var medio: Vector2 = target.size * k * 0.5
	var centro: Vector2 = target.position + target.pivot_offset
	centro = centro.clamp(Vector2(20, arriba) + medio, Vector2(20, arriba) + hueco - medio)
	target.position = centro - target.pivot_offset
	target.scale = Vector2(0.85, 0.85) * k
	# Capturamos la posición original y arrancamos 8 px más arriba para "caer".
	var orig_pos: Vector2 = target.position
	target.position = orig_pos + Vector2(0, -8)
	var tw := create_tween().set_parallel(true)
	# Scale con BACK out (rebote suave al 100%)
	tw.tween_property(target, "scale", Vector2(k, k), ANIM_OPEN_DURATION) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	# Fade rápido y elegante
	tw.tween_property(target, "modulate:a", 1.0, ANIM_FADE_DURATION) \
		.set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	# Drop position al lugar original con easing suave
	tw.tween_property(target, "position", orig_pos, ANIM_OPEN_DURATION) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tweens[target] = tw


func animate_close(target: Control) -> void:
	_kill_tween(target)
	target.pivot_offset = target.size * 0.5
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_property(target, "modulate:a", 0.0, ANIM_CLOSE_DURATION)
	tw.tween_property(target, "scale", target.scale * 0.92, ANIM_CLOSE_DURATION)
	tw.chain().tween_callback(func(): if is_instance_valid(target): target.hide())
	_tweens[target] = tw


func _kill_tween(target: Control) -> void:
	if _tweens.has(target):
		var old: Tween = _tweens[target]
		if old != null and old.is_valid():
			old.kill()
		_tweens.erase(target)
