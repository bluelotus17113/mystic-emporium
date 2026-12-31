class_name ResearchStation
extends Node2D
## Estación que el Aprendiz usa para hacer progresar la investigación activa
## del ResearchManager. La diferencia con Workstation es que no consume
## ingredientes — solo "trabajo" del Aprendiz acumulado en el tiempo.

@export var station_type: GameEnums.StationType = GameEnums.StationType.ARCANE_LIBRARY

var _voz: VozOficio
var _calla: float = 0.0   ## lo que falta para callar si nadie sigue estudiando


func _ready() -> void:
	# Fantasma de construcción: solo visual, no registrar.
	if is_in_group(&"build_ghost"):
		return
	add_to_group("research_stations")
	add_to_group("workstations")  # también para que WorkstationManager.get_closest_idle pueda usarse
	WorkstationManager.register(self)
	_voz = VozOficio.new(station_type)
	add_child(_voz)
	add_child(EstudioFx.new(self))
	ResearchManager.research_progress.connect(func(_r, _p): _calla = 1.5)
	var area: Area2D = get_node_or_null("Area2D") as Area2D
	if area != null:
		area.input_event.connect(_on_area_input_event)
		area.mouse_entered.connect(_al_entrar)
		area.mouse_exited.connect(Cartel.quitar.bind(self))


func _process(delta: float) -> void:
	_calla -= delta
	if _voz != null:
		_voz.suena(_calla > 0.0 and get_tree().get_first_node_in_group("research_stations") == self)


func estudiando() -> bool:
	return _calla > 0.0 and ResearchManager.get_active() != null


## Dónde se pone cada aprendiz: delante del estante, sin pisarse. `paso` lo mueve un
## poco a los lados, para que busque en otra balda.
func puesto(quien: Node2D, paso: float) -> Vector2:
	var otros: Array = get_tree().get_nodes_in_group("workers").filter(func(w): return w.target == self)
	var i: int = maxi(otros.find(quien), 0)
	return global_position + Vector2([0.0, -44.0, 44.0, -84.0, 84.0][i % 5] + paso, 64.0)


## Cuánto rinde el estudio aquí, con los muebles que tiene cerca.
func ritmo() -> float:
	return 1.0 + Amigos.EXTRA * Amigos.cerca(self, station_type).size()


func _al_entrar() -> void:
	var hay: Array = Amigos.cerca(self, station_type)
	var r: ResearchData = ResearchManager.get_active()
	var nota: String = "" if hay.size() == 2 else Amigos.consejo(station_type, [])
	if r != null:
		var quien: Array = get_tree().get_nodes_in_group("workers").filter(func(w):
			return w.target == self and w.state == GameEnums.WorkerState.WORKING).map(func(w): return w.worker_name)
		nota = "Espera a un aprendiz" if quien.is_empty() else "%s lo estudia%s" % [" y ".join(quien), "n" if quien.size() > 1 else ""]
	Cartel.poner(self, 50.0, {"titulo": "Biblioteca",
		"detalle": "%s · %d %%" % [r.display_name, int(ResearchManager.get_active_progress_percent() * 100.0)] if r != null else "Ningún estudio en marcha",
		"color": UIPalette.TEXT if r != null else UIPalette.TEXT_DIM,
		"extra": Amigos.nota(hay), "nota": nota})


func _exit_tree() -> void:
	WorkstationManager.unregister(self)


func is_ready_to_work() -> bool:
	# Una ResearchStation siempre está "lista"; el cuello de botella es
	# si el ResearchManager tiene una investigación activa.
	return ResearchManager.get_active() != null


func _on_area_input_event(_viewport: Node, event: InputEvent, _shape_idx: int) -> void:
	# En modo obra (colocar/mover/rotar/demoler/copiar) la estación es un objeto
	# más: no abrir su panel; el clic lo gestiona BuildManager. Mismo guardia que
	# Workstation — sin él, arrastrar la biblioteca abría su panel de golpe.
	if BuildManager.is_active() or BuildManager.is_move_active() \
			or BuildManager.is_rotate_active() or BuildManager.is_demolish_active() \
			or BuildManager.is_copy_active():
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		ResearchManager.station_clicked.emit(self)
