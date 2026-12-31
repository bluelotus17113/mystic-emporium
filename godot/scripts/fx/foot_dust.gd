class_name FootDust
extends RefCounted
## Puf de polvo bajo los pies al caminar. Estático: FootDust.spawn(personaje).
## Se parentea al mismo contenedor que el personaje para heredar y-sort/zona;
## z_index bajo para quedar bajo los pies.
##
## POOL, no creación por paso: al terminar vuelven al pool en vez de destruirse,
## y solo se reparentan si el personaje está en otro contenedor.
##
## CORRECCIÓN (2026-08-01). La versión anterior de este comentario decía que los
## picos de ~140 ms los causaba crear estos CPUParticles2D, "medido con
## tools/spike_who.gd". Es FALSO y conviene no volver a creérselo: aquella
## medición correlacionó los picos con los frames donde nacían partículas, pero
## no aisló la causa.
##
## Al medirlo bien —reloj de pared en vez de `delta`, que el motor recorta a
## 150 ms, y registrando qué nodo se creaba en cada tirón— el culpable era
## `customer_queue_panel.gd`: estaba suscrito a `InventoryManager.item_changed`
## y reconstruía el panel entero en cada recurso recolectado, ~650 nodos
## destruidos y creados en un frame. Arreglado eso, el tiempo perdido en tirones
## pasó del 50,6 % al 1,8 % y estas partículas no aparecen por ningún lado.
##
## El pool SE MANTIENE: reservar los buffers de un sistema de partículas y
## registrarlo en el servidor de render no es gratis, y reutilizarlos evita esa
## rotación con 19 trabajadores y 16 clientes caminando. Pero es una optimización
## razonable, no el arreglo de ningún tirón.

const _TEX_PATH: String = "res://art/sprites/fx/dust_dot.png"
const _MAX_POOL: int = 24        ## tope: más allá no hay pisadas simultáneas

static var _tex: Texture2D = null
static var _pool: Array[CPUParticles2D] = []


static func _configurar(p: CPUParticles2D) -> void:
	p.texture = _tex
	p.z_index = -2
	p.one_shot = true
	p.amount = 5
	p.lifetime = 0.4
	p.explosiveness = 1.0
	p.local_coords = false
	p.direction = Vector2(0, -1)
	p.spread = 55.0
	p.gravity = Vector2(0, 60)
	p.initial_velocity_min = 6.0
	p.initial_velocity_max = 20.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.0
	p.damping_min = 8.0
	p.damping_max = 14.0
	p.color = Color(0.86, 0.78, 0.62, 0.7)


static func spawn(host: Node2D) -> void:
	if host == null or not host.is_inside_tree():
		return
	var parent: Node = host.get_parent()
	if parent == null:
		return
	if _tex == null:
		_tex = load(_TEX_PATH)

	var p: CPUParticles2D = null
	while not _pool.is_empty():
		var cand = _pool.pop_back()   # SIN tipar: puede estar liberado
		if is_instance_valid(cand):
			p = cand
			break                                  # los caducados se descartan solos
	if p == null:
		p = CPUParticles2D.new()
		_configurar(p)
		p.finished.connect(_devolver.bind(p))

	if p.get_parent() != parent:
		if p.get_parent() != null:
			p.get_parent().remove_child(p)
		parent.add_child(p)
	p.global_position = host.global_position + Vector2(0, -2)
	p.restart()                                    # reinicia el one-shot
	p.emitting = true


static func _devolver(p: CPUParticles2D) -> void:
	if not is_instance_valid(p):
		return
	p.emitting = false
	if _pool.size() >= _MAX_POOL:
		if p.get_parent() != null:
			p.get_parent().remove_child(p)
		p.queue_free()
		return
	# Se queda en el árbol pero apagado: reparentar cuesta, y lo normal es que la
	# siguiente pisada caiga en el mismo contenedor.
	_pool.append(p)
