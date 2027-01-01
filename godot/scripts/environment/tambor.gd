class_name Tambor
extends Node2D
## El tambor de ensayar de los ogros: se toca con un clic y quien esté cerca baila. En la
## batalla de la niebla, además, la aparta.

const COMPAS: float = 0.42
const DESCANSO: float = 2.6
const DESCANSO_BATALLA: float = 9.0
const CERCA: float = 260.0

var batalla: bool = false
var _espera: float = 0.0
var _spr: Sprite2D


func _ready() -> void:
	_spr = get_node_or_null("Sprite2D")
	if _spr == null:
		_spr = Sprite2D.new()
		_spr.texture = load("res://art/sprites/environment/decoration_tambor.png")
		_spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_spr.scale = Vector2(2, 2)
		add_child(_spr)


func _process(delta: float) -> void:
	if _espera <= 0.0:
		return
	_espera -= delta
	if batalla:   # se ve cuándo vuelve a estar listo
		_spr.modulate = Color.WHITE if _espera <= 0.0 else Color(0.62, 0.6, 0.72)
		if _espera <= 0.0:
			bote(_spr, 1)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and is_visible_in_tree() and not BuildManager.is_active() and not BuildManager.is_move_active() \
			and not BuildManager.is_rotate_active() and not BuildManager.is_demolish_active() \
			and not BuildManager.is_copy_active() and _spr.get_rect().has_point(_spr.get_local_mouse_position()):
		get_viewport().set_input_as_handled()
		tocar()


func tocar() -> void:
	if _espera > 0.0:
		return
	_espera = DESCANSO_BATALLA if batalla else DESCANSO
	AudioManager.play_positional(&"tambor", global_position, 0.0)
	bote(_spr, 1)
	if batalla:
		SiegeManager.tocar_tambor()
		return
	for g in ["workers", "protagonist"]:
		for n in get_tree().get_nodes_in_group(g):
			if n.is_visible_in_tree() and n.global_position.distance_to(global_position) < CERCA:
				bote(n._anim_sprite, 5)


## Botes al compás, sin moverse del sitio.
static func bote(s: Node2D, veces: int) -> void:
	if s == null or s.has_meta(&"bota"):
		return
	s.set_meta(&"bota", true)
	var y: float = s.position.y
	var tw := s.create_tween()
	for i in maxi(1, veces):
		tw.tween_property(s, "position:y", y - 8.0, COMPAS * 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(s, "position:y", y, COMPAS * 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(s.remove_meta.bind(&"bota"))
