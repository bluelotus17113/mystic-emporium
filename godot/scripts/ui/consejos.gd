class_name Consejos
extends Node
## Un consejo corto la primera vez que se abre cada sistema. Uno por sistema y
## partida, en una tarjeta que no tapa el panel. Lo visto lo guarda el tutorial.

const DE_PANEL: Dictionary = {
	&"research": ["Investigación", "Cada estudio gasta monedas o materiales y tarda un rato. Al acabar desbloquea recetas o construcciones."],
	&"shop": ["Ayudantes", "Cada ayudante recoge unos materiales concretos. Los candidatos cambian cada día y traen nombre, carácter y precio propios."],
	&"upgrades": ["Mejoras del local", "Son para siempre en esta partida y afectan a todo: precio de venta, velocidad, cansancio y reputación."],
	&"orders": ["Pedidos", "Arriba tienes las cuentas de hoy. Quien viene a menudo acaba teniendo un pedido de siempre."],
	&"album": ["Álbum de clientes", "A la tercera visita te dicen su nombre. Con más visitas ganan corazones, y los de siempre traen regalos."],
	&"workstation": ["Estaciones", "Subirla de nivel la hace más rápida. Con el crafteo automático solo fabrica lo que alguien ha pedido."],
	&"settings": ["Ajustes", "El prestigio reinicia la tienda a cambio de estrellas, que suben todo lo que ganas para siempre. Pide 100 de reputación."],
}
const DEL_PATIO: Array = ["El patio", "Haz clic en el estanque y la maga se pondrá a pescar. Cuando salga la exclamación, clic otra vez para recoger."]
const DEL_ASEDIO: Array = ["Asedio", "Los ogros entran por la izquierda en tres oleadas y van a por el cultivo. Las torretas y tus ayudantes lo defienden."]


func _ready() -> void:
	UIManager.panel_opened.connect(func(p: StringName): _dar(p, DE_PANEL.get(p, [])))
	SiegeManager.siege_started.connect(func(): _dar(&"asedio", DEL_ASEDIO))
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam != null:
		cam.zone_changed.connect(func(z: StringName):
			if z == &"natural":
				_dar(&"patio", DEL_PATIO))


func _dar(id: StringName, consejo: Array) -> void:
	# Con el tutorial en marcha ya hay alguien explicando cosas.
	if consejo.is_empty() or TutorialManager.active or TutorialManager.sin_consejos \
			or String(id) in TutorialManager.consejos_vistos:
		return
	TutorialManager.consejos_vistos.append(String(id))
	Tarjeta.mostrar(get_parent(), consejo[0], [consejo[1]], "No más consejos",
		func(): TutorialManager.sin_consejos = true)
