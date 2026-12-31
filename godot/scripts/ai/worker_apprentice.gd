extends WorkerBase
## Aprendiz: investiga en estaciones del tipo ARCANE_LIBRARY / ASTRO_OBSERVATORY.
## Delante de la biblioteca busca el libro, lo lee y cambia de balda; al acabar, lo celebra.

@export var preferred_station_type: GameEnums.StationType = GameEnums.StationType.ARCANE_LIBRARY

const RESEARCH_TICK_INTERVAL: float = 0.5
const HOJA := "res://art/sprites/characters/apprentice_estudio.png"
const FIESTA: float = 2.6
var _research_tick: float = 0.0
var _gesto: StringName = &""
var _queda: float = 0.0       ## de lo que está haciendo
var _puesto: Vector2 = Vector2.ZERO
var _lado: float = 1.0
var _fiesta: float = 0.0


func _ready() -> void:
	worker_type = GameEnums.WorkerType.APPRENTICE
	preferred_resource_type = GameEnums.ResourceType.NONE
	super()
	move_speed = 75.0
	_aprender_gestos()
	ResearchManager.research_completed.connect(_al_descubrir)


func _aprender_gestos() -> void:
	var sf: SpriteFrames = _anim_sprite.sprite_frames
	if sf.has_animation(&"lee"):   # la comparten todos los aprendices
		return
	for k in 3:
		var a: StringName = [&"alcanza", &"lee", &"eureka"][k]
		sf.add_animation(a)
		sf.set_animation_speed(a, [4.0, 2.0, 7.0][k])
		for i in 4:
			var at := AtlasTexture.new()
			at.atlas = load(HOJA)
			at.region = Rect2((k * 4 + i) * 64, 0, 64, 64)
			sf.add_frame(a, at)


func _on_idle(delta: float) -> void:
	if ResearchManager.get_active() == null:
		# nothing to do — wander suave para no congelarse junto al spawn.
		_wander(delta)
		return
	target = WorkstationManager.get_closest_idle(global_position, preferred_station_type)
	if target != null:
		_colocarse()
		_change_state(GameEnums.WorkerState.FETCHING)
	else:
		_wander(delta)


func _colocarse() -> void:
	_puesto = target.global_position
	if target is ResearchStation:
		_puesto = _recortar(target.puesto(self, _lado * 12.0), GridManager.get_zone_rect_at(target.global_position), WANDER_MARGEN)


func _move_to(_t: Node2D, delta: float) -> void:
	_drive_to(_puesto, move_speed, delta)


func _has_arrived(_t: Node2D) -> bool:
	return global_position.distance_to(_puesto) <= arrival_distance


func _on_arrived_at_target() -> void:
	if target == null:
		_change_state(GameEnums.WorkerState.IDLE)
		return
	velocity = Vector2.ZERO
	_change_state(GameEnums.WorkerState.WORKING)
	_action_timer = INF  # we stop manually based on research progress
	_research_tick = 0.0
	_hacer(&"alcanza", 1.6)


func _hacer(gesto: StringName, cuanto: float) -> void:
	_gesto = gesto
	_queda = cuanto


func _physics_process(delta: float) -> void:
	super(delta)
	if state != GameEnums.WorkerState.WORKING:
		return
	if not is_instance_valid(target):   # se han llevado la biblioteca
		target = null
		_change_state(GameEnums.WorkerState.IDLE)
		return
	_research_tick += delta
	if _research_tick >= RESEARCH_TICK_INTERVAL:
		ResearchManager.add_progress(_research_tick * (target.ritmo() if target is ResearchStation else 1.0))
		_research_tick = 0.0
	_fiesta -= delta
	if _fiesta > 0.0:
		return
	if ResearchManager.get_active() == null:
		_change_state(GameEnums.WorkerState.IDLE)
		return
	_estudiar(delta)


## Busca en el estante, lee un rato y se va a mirar a otra balda.
func _estudiar(delta: float) -> void:
	_queda -= delta
	match _gesto:
		&"alcanza":
			if _queda <= 0.0:
				_hacer(&"lee", randf_range(6.0, 10.0))
		&"lee":
			if _queda <= 0.0:
				_lado = -_lado
				_colocarse()
				_hacer(&"", 2.0)
		_:
			if _queda <= 0.0 or global_position.distance_to(_puesto) <= arrival_distance:
				velocity = Vector2.ZERO
				_hacer(&"alcanza", 1.6)
			else:
				_drive_to(_puesto, move_speed * WANDER_SPEED_FACTOR, delta)


func _al_descubrir(_r: ResearchData) -> void:
	if state == GameEnums.WorkerState.WORKING:
		velocity = Vector2.ZERO
		_fiesta = FIESTA
		_hacer(&"eureka", 0.0)


func _update_anim(delta: float) -> void:
	if state != GameEnums.WorkerState.WORKING or _gesto == &"" or _napping \
			or (_vida != null and _vida.esta_charlando()):
		super(delta)
		return
	scale = Vector2.ONE
	rotation = 0.0
	_anim_sprite.flip_h = _gesto == &"alcanza" and _lado < 0.0
	if _anim_sprite.animation != _gesto:
		_anim_sprite.play(_gesto)


func _state_label() -> String:
	var r: ResearchData = ResearchManager.get_active()
	if r != null and state == GameEnums.WorkerState.WORKING:
		return "Estudia %s" % r.display_name
	return super()
