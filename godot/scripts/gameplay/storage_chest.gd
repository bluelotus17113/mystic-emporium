class_name StorageChest
extends Node2D
## Edificio que aumenta la capacidad del inventario central al construirse. La bolsa se
## reparte por orden: un cofre se llena antes de empezar el siguiente, y se ve cuál está
## vacío, a medias o a rebosar. El que se está llenando se abre al guardar algo.

const HOJA: Texture2D = preload("res://art/sprites/environment/cofre_estados.png")
const ABIERTO: float = 0.8   ## segundos

@export var capacity_bonus: int = 100

var lleno: float = 0.0       ## de 0 a 1
var _antes: int = 0          ## lo que había en la bolsa
var _dibujo: Sprite2D


func _ready() -> void:
	if is_in_group(&"build_ghost"):
		return
	add_to_group("storage")
	InventoryManager.contar_armarios()
	_dibujo = $Sprite2D
	_dibujo.texture = HOJA   # 6 fotogramas: vacío, a medias y lleno; cerrados y abiertos
	_dibujo.hframes = 6
	_dibujo.offset = Vector2(0, -7)
	set_process(false)
	InventoryManager.item_changed.connect(_al_cambiar)
	$Area2D.mouse_entered.connect(_encima.bind(true))
	$Area2D.mouse_exited.connect(_encima.bind(false))
	_mirar.call_deferred()


func _exit_tree() -> void:
	InventoryManager.contar_armarios(self)


func estado() -> int:
	return 0 if lleno <= 0.0 else (2 if lleno >= 0.97 else 1)


func _mirar() -> void:
	var cofres: Array = get_tree().get_nodes_in_group("storage")
	_antes = InventoryManager.get_total_count()
	lleno = clampf(float(_antes) / maxi(1, InventoryManager.max_capacity) * cofres.size() - cofres.find(self), 0.0, 1.0)
	_pintar()
	if Cartel.es_de(self):
		_encima(true)


func _al_cambiar(_item: ItemData, _n: int) -> void:
	var habia: int = _antes
	var era: float = lleno
	_mirar()
	if _antes > habia and lleno > era:
		_t = ABIERTO
		set_process(true)
		_pintar()


var _t: float = 0.0


func _process(delta: float) -> void:
	_t -= delta
	if _t <= 0.0:
		set_process(false)
		_pintar()


func _pintar() -> void:
	_dibujo.frame = estado() + (3 if _t > 0.0 else 0)


func _encima(si: bool) -> void:
	if si:
		Cartel.poner(self, 40.0, {"titulo": "Cofre", "detalle": ["Vacío", "A medias", "Lleno"][estado()],
			"nota": "Bolsa: %s de %s" % [NumFormat.short(InventoryManager.get_total_count()), NumFormat.short(InventoryManager.max_capacity)]})
	else:
		Cartel.quitar(self)
