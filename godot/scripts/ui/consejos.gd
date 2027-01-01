class_name Consejos
extends Node
## Un consejo corto la primera vez que se abre cada sistema. Uno por sistema y
## partida, en una tarjeta que no tapa el panel. Lo visto lo guarda el tutorial.

const DE_PANEL: Dictionary = {
	&"research": ["Investigación", "Cada estudio gasta monedas o materiales y tarda un rato. Al acabar desbloquea recetas o construcciones."],
	&"shop": ["Ayudantes", "Cada ayudante recoge unos materiales concretos. Los candidatos cambian cada día y traen nombre, carácter y precio propios."],
	&"upgrades": ["Mejoras del local", "Son para siempre en esta partida y afectan a todo: precio de venta, velocidad, cansancio y reputación."],
	&"orders": ["Pedidos", "Cada pedido dice qué le falta y quién lo trae, y su botón lo resuelve. A un cliente se le cobra mucho más que vendiendo del inventario."],
	&"album": ["Álbum de clientes", "A la tercera visita te dicen su nombre. Con más visitas ganan corazones: cada uno abre un trozo de su historia y un encargo. Haz clic en su ficha para leerla."],
	&"workstation": ["Tu toque", "Mientras se fabrica algo puedes echarle una mano con un gesto corto, distinto en cada estación. Si sale perfecta, te la pagan un 60% más. Si no te apetece, sale normal."],
	&"villa": ["La villa", "Cada edificio que restauras cambia el pueblo para siempre, trae a un vecino y deja una ventaja en la tienda."],
	&"mascotas": ["El refugio", "El gato se queda siempre. Con él pueden vivir hasta tres más, y las otras esperan en el corral tan contentas. Por la mañana, quien está a gusto suele dejar un regalo."],
	&"isla": ["La isla", "Manda a un ayudante a un bioma y volverá con algo que solo hay allí. El tiempo corre aunque cierres el juego. Por el mapa hay ocho sitios escondidos: se encuentran con un clic."],
	&"vitrina": ["Tu escaparate", "La vitrina vende sola a quien se para a mirar. Y cada mueble que pongas en la recepción suma encanto: esperan más, dejan propina y se asoma gente importante."],
	&"recipe_book": ["Recetario", "Unas recetas se investigan y otras se descubren mezclando en su estación. Fallar no gasta nada y deja pistas."],
	&"settings": ["Ajustes", "El prestigio reinicia la tienda a cambio de estrellas, que suben todo lo que ganas para siempre. Pide 100 de reputación."],
}
const DEL_PATIO: Array = ["El patio", "Haz clic en el estanque y la maga se pondrá a pescar. Cuando salga la exclamación, clic otra vez para recoger."]
const DE_LA_NIEBLA: Array = ["Más allá", "Lo negro es lo que nadie ha visto. Haz clic ahí y la maga irá a mirar, o pídele en su menú que explore sola. Hay biomas nuevos y cofres por el camino."]
const DEL_ASEDIO: Array = ["Asedio", "Los ogros entran por la izquierda en tres oleadas y van a por el cultivo. Las torretas y tus ayudantes lo defienden."]


func _ready() -> void:
	UIManager.panel_opened.connect(func(p: StringName): 
		# El de las estaciones cambió: quien leyó el viejo no conoce el toque.
		_dar(&"toque" if p == &"workstation" else p, DE_PANEL.get(p, [])))
	SiegeManager.siege_started.connect(func(): _dar(&"asedio", DEL_ASEDIO))
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam != null:
		cam.zone_changed.connect(func(z: StringName):
			if z == &"natural":
				_dar(&"patio" if "patio" not in TutorialManager.consejos_vistos else &"niebla",
						DEL_PATIO if "patio" not in TutorialManager.consejos_vistos else DE_LA_NIEBLA))


func _dar(id: StringName, consejo: Array) -> void:
	# Con el tutorial en marcha ya hay alguien explicando cosas.
	if consejo.is_empty() or TutorialManager.active or TutorialManager.en_guia() or TutorialManager.sin_consejos \
			or String(id) in TutorialManager.consejos_vistos:
		return
	TutorialManager.consejos_vistos.append(String(id))
	Tarjeta.mostrar(get_parent(), consejo[0], [consejo[1]], "No más consejos",
		func(): TutorialManager.sin_consejos = true)
