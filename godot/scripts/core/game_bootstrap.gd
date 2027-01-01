extends Node2D
## Boot-time setup for the main game scene: loads .tres catalogs and feeds them
## to the relevant AutoLoad managers, wires the workstation's recipe list, etc.

## Preload de scripts de data para que las clases estén disponibles
## cuando cargamos .tres con TypedArrays (Array[ItemData], Array[ResearchData], etc.).
const _ItemDataScript = preload("res://scripts/data/item_data.gd")
const _RecipeDataScript = preload("res://scripts/data/recipe_data.gd")
const _OrderDataScript = preload("res://scripts/data/order_data.gd")
const _ResearchDataScript = preload("res://scripts/data/research_data.gd")
const _BuildableDataScript = preload("res://scripts/data/buildable_data.gd")

const ITEMS_DIR: String = "res://data/items/"
const RECIPES_DIR: String = "res://data/recipes/"
const RESEARCH_DIR: String = "res://data/research/"
const BUILDABLES_DIR: String = "res://data/buildables/"
const ORDERS_DIR: String = "res://data/orders/"
const CUSTOMER_SCENE_PATH: String = "res://scenes/characters/customer.tscn"
const WORKER_DUENDE_PATH: String = "res://scenes/characters/worker_duende.tscn"
const WORKER_GOLEM_PATH: String = "res://scenes/characters/worker_golem.tscn"
const WORKER_APPRENTICE_PATH: String = "res://scenes/characters/worker_apprentice.tscn"
const WORKER_LENADOR_PATH: String = "res://scenes/characters/worker_lenador.tscn"
const WORKER_ESPIRITU_PATH: String = "res://scenes/characters/worker_espiritu.tscn"

@export var initial_recipes_for_cauldron: Array[RecipeData] = []
@export var generator_panel_path: NodePath
@export var hud_canvas_path: NodePath

var _items_catalog: Array[ItemData] = []
var _recipes_catalog: Array[RecipeData] = []
var _orders_catalog: Array[OrderData] = []
var _research_catalog: Array[ResearchData] = []
var _buildables_catalog: Array[BuildableData] = []


func _ready() -> void:
	_load_all_catalogs()
	_wire_managers()
	_wire_scene_objects()
	_wire_audio_hooks()
	# Partículas ambientales por zona (luciérnagas/polvo/destellos).
	var ambience := ZoneAmbience.new()
	ambience.name = "ZoneAmbience"
	add_child(ambience)
	# Ambiente nocturno: luciérnagas/grillos/ventanas que se encienden de noche.
	var nightfx := NightFX.new()
	nightfx.name = "NightFX"
	add_child(nightfx)
	# Detalles de estación (pétalos/hojas/nieve + tinte del follaje).
	var seasonfx := SeasonFX.new()
	seasonfx.name = "SeasonFX"
	add_child(seasonfx)
	# Fundido suave al cambiar de zona.
	var zfade := preload("res://scripts/fx/zone_fade.gd").new()
	zfade.name = "ZoneFade"
	add_child(zfade)
	# Telón de nubes para ir al Patio Natural y volver. Va después del fundido
	# para quedar por encima de él en el árbol además de en `layer`.
	var nubes := preload("res://scripts/fx/zone_clouds.gd").new()
	nubes.name = "ZoneClouds"
	add_child(nubes)
	# Confeti + corazón al completar pedidos.
	var celeb := preload("res://scripts/fx/celebration_fx.gd").new()
	celeb.name = "CelebrationFX"
	add_child(celeb)
	# Lo que toca pulsar en el tutorial.
	var foco := Foco.new()
	foco.name = "Foco"
	add_child(foco)
	# La calle, la fachada y los micro-eventos cozy.
	var villa_viva := VillaViva.new()
	villa_viva.name = "VillaViva"
	add_child(villa_viva)
	var sala := SalaRecepcion.new()
	sala.name = "SalaRecepcion"
	get_tree().get_first_node_in_group("world_container").add_child(sala)
	var taller := SalaTaller.new()
	taller.name = "SalaTaller"
	sala.add_sibling(taller)
	var puerta := PuertaSalas.new()
	puerta.name = "PuertaSalas"
	sala.add_sibling(puerta)
	var fachada := FachadaEmporio.new()
	fachada.name = "FachadaEmporio"
	add_child(fachada)
	var micro := MicroEvents.new()
	micro.name = "MicroEvents"
	add_child(micro)
	# Panel del árbol de mejoras del local (se auto-registra en UIManager).
	var ui_canvas: Node = get_tree().current_scene.get_node_or_null("UICanvas")
	if ui_canvas != null:
		var up_panel: Control = preload("res://scripts/ui/emporium_upgrade_panel.gd").new()
		up_panel.name = "EmporiumUpgradePanel"
		ui_canvas.add_child(up_panel)
		var villa_panel: Control = preload("res://scripts/ui/villa_panel.gd").new()
		villa_panel.name = "VillaPanel"
		ui_canvas.add_child(villa_panel)
		var mascotas_panel: Control = preload("res://scripts/ui/mascotas_panel.gd").new()
		mascotas_panel.name = "MascotasPanel"
		ui_canvas.add_child(mascotas_panel)
		var vitrina_panel: Control = preload("res://scripts/ui/vitrina_panel.gd").new()
		vitrina_panel.name = "VitrinaPanel"
		ui_canvas.add_child(vitrina_panel)
		var misterio_panel: Control = preload("res://scripts/ui/misterio_panel.gd").new()
		misterio_panel.name = "MisterioPanel"
		ui_canvas.add_child(misterio_panel)
		var mini := MiniMapa.new()
		mini.name = "MiniMapa"
		ui_canvas.add_child(mini)
		ui_canvas.move_child(mini, 0)   # debajo de los paneles
		var isla_panel: Control = preload("res://scripts/ui/isla_panel.gd").new()
		isla_panel.name = "IslaPanel"
		ui_canvas.add_child(isla_panel)
		AlbumManager.encargo_cerrado.connect(func(quien: StringName, cap: int):
			if cap < 3 or not Episodios.hay(quien):
				Tarjeta.mostrar(ui_canvas, AlbumManager.nombre(quien), [Historias.cierre(quien, cap)])
			elif not AlbumManager.episodio_abierto(quien):
				Tarjeta.mostrar(ui_canvas, AlbumManager.nombre(quien), ["Tiene algo que contarte, pero espera a que la tienda sea más conocida: %d de reputación." % Episodios.E[quien].rep])
			AlbumManager.mirar_episodios())
		AlbumManager.episodio_listo.connect(func(quien: StringName, otros: int):
			if not WindowController.is_compact():   # ahí basta con lo que se ve al volver
				Tarjeta.mostrar(ui_canvas, "%s quiere contarte algo" % AlbumManager.nombre(quien),
					["Cuando te venga bien: no se va a ir. Son un par de minutos."] + (["Y %d más esperan en el álbum." % otros if otros > 1 else "Y otro más espera en el álbum."] if otros > 0 else []), "Escuchar", func(): Episodio.abrir(get_tree(), quien)))
		AlbumManager.episodio_visto.connect(func(quien: StringName):
			var r: BuildableData = BuildManager._find_buildable_by_id(Episodios.E[quien].recuerdo)
			Tarjeta.mostrar(ui_canvas, "Un recuerdo: %s" % r.display_name, [r.description, "Está en Construir y no cuesta nada. El episodio se queda en el álbum."]))
		AlbumManager.capitulo_listo.connect(func(i: int):
			if not WindowController.is_compact():
				Tarjeta.mostrar(ui_canvas, "La maga quiere contarte algo",
					["Capítulo %d de su historia: «%s»." % [i + 1, HistoriaMaga.CAPITULOS[i].titulo], "Cuando te venga bien. También está en el álbum."],
					"Escuchar", func(): EpisodioMaga.poner_en(get_tree(), i), Bocadillo.RUBOR))
		AlbumManager.capitulo_visto.connect(func(i: int):
			var r: BuildableData = BuildManager._find_buildable_by_id(HistoriaMaga.CAPITULOS[i].recuerdo)
			Tarjeta.mostrar(ui_canvas, "Un recuerdo: %s" % r.display_name, [r.description, "Está en Construir y no cuesta nada. El capítulo se queda en el álbum."]))
		InventoryManager.reputation_changed.connect(func(_r): AlbumManager.mirar_episodios())
		AlbumManager.mirar_episodios.call_deferred()
		IdleAutomationManager.ayuda_ganada.connect(func(k: StringName):
			var g: Dictionary = IdleAutomationManager.GANAR[k]
			Tarjeta.mostrar(ui_canvas, "Ayuda ganada: %s" % g.nombre, [g.hace, "Se enciende y se apaga con el engranaje de arriba."]))
		var siege_hud: Control = preload("res://scripts/ui/siege_hud.gd").new()
		siege_hud.name = "SiegeHUD"
		ui_canvas.add_child(siege_hud)
		# Tira de pestañas de los paneles agrupados. Va la ÚLTIMA del UICanvas
		# para dibujarse por encima de todos ellos: `upgrades` ocupa el viewport
		# entero y si no, se comería los clics de las pestañas.
		var tabs: Control = preload("res://scripts/ui/panel_tabs.gd").new()
		tabs.name = "PanelTabs"
		ui_canvas.add_child(tabs)
		if not SaveManager.es_diagnostico():
			ui_canvas.add_child(Consejos.new())
	call_deferred("_spawn_cat")
	# Vida del patio natural: scatter de props + maleza que crece sola.
	var nlife := NaturalLife.new()
	nlife.name = "NaturalLife"
	add_child(nlife)
	var blife := BiomeLife.new()
	blife.name = "BiomeLife"
	add_child(blife)
	add_child(Pesca.new())
	add_child(Hallazgos.new())
	add_child(Fauna.new())
	add_child(Lugares.new())
	add_child(Cofres.new())
	add_child(Niebla.new())
	# Directo, no diferido: el save reinstancia lo construido al final de este
	# mismo _ready(), y si las sombras aún no existen esas torretas y estaciones
	# nacen sin sombra hasta reiniciar.
	if not OS.get_cmdline_user_args().has("--sinsombras"):
		_spawn_sun_shadows()
	call_deferred("_spawn_default_lanterns")
	call_deferred("_spawn_zone_doors")
	if OS.get_cmdline_user_args().has("--escaparate"):
		call_deferred("_spawn_escaparate")
	var tn := preload("res://scripts/tools/test_notif.gd").new()
	tn.name = "TestNotif"
	add_child(tn)
	var ta := preload("res://scripts/tools/test_arboles.gd").new()
	ta.name = "TestArboles"
	add_child(ta)
	var tv := preload("res://scripts/tools/test_vida.gd").new()
	tv.name = "TestVida"
	add_child(tv)
	var cap := preload("res://scripts/tools/captura_zona.gd").new()
	cap.name = "CapturaZona"
	add_child(cap)
	# Solo se instala con su bandera: recorre TODOS los pares de ayudantes cada
	# 0,5 s, que es O(n²) y no tiene por qué correr en una partida normal.
	if _tiene_bandera("--diagencuentros"):
		var de := preload("res://scripts/tools/diag_encuentros.gd").new()
		de.name = "DiagEncuentros"
		add_child(de)
	if _tiene_bandera("--diagrina"):
		var dr := preload("res://scripts/tools/diag_rina.gd").new()
		dr.name = "DiagRina"
		add_child(dr)
	var dh := preload("res://scripts/tools/diag_hud.gd").new()
	dh.name = "DiagHUD"
	add_child(dh)
	var cp := preload("res://scripts/tools/captura_paneles.gd").new()
	cp.name = "CapturaPaneles"
	add_child(cp)
	var cv := preload("res://scripts/tools/captura_viaje.gd").new()
	cv.name = "CapturaViaje"
	add_child(cv)
	var cr := preload("res://scripts/tools/captura_recolectable.gd").new()
	cr.name = "CapturaRecolectable"
	add_child(cr)
	if OS.get_cmdline_user_args().has("--spikes"):
		var caza := preload("res://scripts/tools/spike_catcher.gd").new()
		caza.name = "SpikeCatcher"
		add_child(caza)
	if OS.get_cmdline_user_args().has("--perfprobe"):
		var sonda := preload("res://scripts/tools/perf_probe.gd").new()
		sonda.name = "PerfProbe"
		add_child(sonda)
	print("[Bootstrap] Items: %d | Recipes: %d | Orders: %d | Research: %d | Buildables: %d" % [
		_items_catalog.size(),
		_recipes_catalog.size(),
		_orders_catalog.size(),
		_research_catalog.size(),
		_buildables_catalog.size(),
	])
	# Cargar la partida. Hacerlo aquí garantiza que current_scene = main_game y
	# todos los managers están cableados. Si venimos de "Continuar" en el menú se
	# usa ese slot; si no, AUTO-CARGAMOS el save actual si existe (así el juego
	# recupera la partida al arrancar directo, sin depender del menú). Sin save,
	# se arranca limpio y el TutorialManager inicia el tutorial.
	var entera: bool = true
	if SaveManager.pending_load_slot >= 0:
		var slot: int = SaveManager.pending_load_slot
		SaveManager.pending_load_slot = -1
		entera = SaveManager.load_game(slot)
	elif SaveManager.has_save():
		entera = SaveManager.load_game(SaveManager.current_slot)
	elif SaveManager.probar == &"":
		TutorialManager.start.call_deferred()
	# Lo último: si algo de arriba falla, esto no llega a correr y nadie guarda un
	# mundo a medias encima de la partida buena.
	if entera:
		SaveManager.mark_world_ready(true)
	else:
		NotificationManager.post("La partida no se ha cargado entera, así que no se va a guardar nada encima. Cierra y vuelve a abrir, o mira las copias en Ajustes.", NotificationManager.Kind.ALERT)
	if SaveManager.probar != &"":
		get_tree().current_scene.get_node("UICanvas").add_child(ModoPrueba.new())
	_resumen_de_ausencia()


## «Mientras no estabas». Espera a que la carga asiente: hasta entonces siguen en
## sus grupos los ayudantes de la escena base que el save acaba de sustituir.
func _resumen_de_ausencia() -> void:
	var ahora: float = Time.get_unix_time_from_system()
	var antes: float = SaveManager.guardado_en
	SaveManager.guardado_en = 0.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ausencia="):
			antes = ahora - a.get_slice("=", 1).to_float() * 3600.0
			SaveManager.guardado_en = -1.0
	if antes <= 0.0 or (SaveManager.es_diagnostico() and SaveManager.guardado_en == 0.0):
		return
	await get_tree().create_timer(1.5).timeout
	var lineas: Array[String] = Ausencia.aplicar(get_tree(), ahora - antes)
	CalendarManager.ponerse_al_dia(Ausencia.dias_entre(antes, ahora))
	Tarjeta.mostrar(get_node_or_null("UICanvas"), "Mientras no estabas", lineas)


## Faroles por defecto (BuildManager.FAROLES): se encienden solos de noche.
func _spawn_default_lanterns() -> void:
	# Solo en partida nueva: si ya hay faroles (cargados del save o movidos/
	# borrados por el jugador), no volver a spawnearlos ni revivir los borrados.
	if not get_tree().get_nodes_in_group("lanterns").is_empty():
		return
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var scene: PackedScene = load("res://scenes/environment/decorations/decoration_lantern.tscn")
	if scene == null:
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var cur: StringName = &""
	if cam != null and cam.has_method("get_current_zone"):
		cur = cam.get_current_zone().name
	for celda in BuildManager.FAROLES.values():
		# El del arco del patio puede caer un paso fuera del jardín más pequeño.
		var en_patio: bool = ZoneExpansionManager.map_rect().has_point(GridManager.grid_to_world(celda))
		var info: Array = _zone_name_group(GameEnums.ZoneType.NATURE if en_patio else GridManager.get_zone_type(celda))
		if info.is_empty():
			continue
		var lan: Node2D = scene.instantiate()
		world.add_child(lan)
		lan.add_to_group(info[1])
		lan.visible = (cur == &"" or cur == info[0])
		# Registrar en el grid → se puede mover/demoler/copiar como cualquier objeto.
		# cost 0: al ser gratis, no da reembolso al demolerlos.
		if not BuildManager.register_prebuilt(lan, GridManager.grid_to_world(celda), &"deco_lantern", 0):
			lan.queue_free()


## Sombras del patio que siguen al sol. Va dentro del world_container para
## compartir sus coordenadas, y se auto-apunta al grupo natural_visual para
## ocultarse cuando la cámara está en otra zona.
func _spawn_sun_shadows() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var sombras := SunShadows.new()
	world.add_child(sombras)
	sombras.global_position = Vector2.ZERO
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam != null and cam.has_method("get_current_zone"):
		sombras.visible = cam.get_current_zone().name == &"natural"


## Escaparate de revisión (solo con `-- --escaparate`): pone en fila las
## decoraciones rehechas con PixelLab, en la zona donde arranca la cámara, para
## verlas al tamaño real del juego y junto a la maga. No toca el grid de
## construcción ni el save: es una fila de nodos sueltos para mirar.
const ESCAPARATE: Array = [
	"apple_tree", "garden_arch", "scarecrow", "signpost",
	"lantern", "torch_stake", "palm_plant", "flower_vase",
]


func _spawn_escaparate() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var cur: StringName = &""
	if cam != null and cam.has_method("get_current_zone"):
		cur = cam.get_current_zone().name
	var zona: ZoneRegion = null
	for zr in _find_zone_regions(get_tree().current_scene):
		var info: Array = _zone_name_group(zr.zone_type)
		if info.is_empty():
			continue
		if zona == null or info[0] == cur:
			zona = zr
	if zona == null:
		return
	var paso: float = 84.0
	var izq: Vector2 = zona.global_position - Vector2(paso * (ESCAPARATE.size() - 1) * 0.5, 40.0)
	for i in ESCAPARATE.size():
		var nombre: String = ESCAPARATE[i]
		var esc: PackedScene = load("res://scenes/environment/decorations/decoration_%s.tscn" % nombre)
		if esc == null:
			continue
		var nodo: Node2D = esc.instantiate()
		world.add_child(nodo)
		nodo.global_position = izq + Vector2(paso * i, 0.0)
		nodo.z_index = 1
		var etiqueta := Label.new()
		etiqueta.text = nombre.replace("_", " ")
		etiqueta.add_theme_font_size_override("font_size", 11)
		etiqueta.add_theme_color_override("font_color", Color(1, 1, 1))
		etiqueta.add_theme_color_override("font_outline_color", Color(0.17, 0.11, 0.21))
		etiqueta.add_theme_constant_override("outline_size", 4)
		etiqueta.position = Vector2(-paso * 0.5, 14.0)
		etiqueta.size = Vector2(paso, 16.0)
		etiqueta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nodo.add_child(etiqueta)
	print("[Escaparate] %d decoraciones en fila en la zona %s" % [ESCAPARATE.size(), cur])


## El portal entre el taller y el patio: un arco en cada lado. La maga lo cruza con un
## clic. Entre el taller y la recepción hay una puerta (PuertaSalas).
func _spawn_zone_doors() -> void:
	if not get_tree().get_nodes_in_group("zone_doors").is_empty():
		return
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	# Mapear nombre de zona -> su ZoneRegion (centro y tamaño).
	var regions: Dictionary = {}
	for zr in _find_zone_regions(get_tree().current_scene):
		var info: Array = _zone_name_group(zr.zone_type)
		if not info.is_empty():
			regions[info[0]] = zr
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var cur: StringName = &""
	if cam != null and cam.has_method("get_current_zone"):
		cur = cam.get_current_zone().name
	# Adyacencias: [zona, destino]. Cada par tiene su puerta de vuelta.
	var links: Array = [
		[&"taller", &"natural"],
		[&"natural", &"taller"],
	]
	for link in links:
		var mine: StringName = link[0]
		var target: StringName = link[1]
		var zr: ZoneRegion = regions.get(mine)
		var tzr: ZoneRegion = regions.get(target)
		if zr == null or tzr == null:
			continue
		var door := ZoneDoor.new()
		door.arco = &"patio" if mine == &"natural" else &"taller"
		door.live = true  # portal real (no fantasma)
		door.setup(mine, target)
		world.add_child(door)
		door.global_position = ZoneDoor.EN_TALLER if mine == &"taller" else ZoneDoor.EN_PATIO
		var info: Array = _zone_name_group(zr.zone_type)
		door.add_to_group(info[1])  # *_visual → se oculta/enseña con la zona
		door.visible = (cur == &"" or cur == mine)


func _find_zone_regions(root: Node) -> Array:
	var out: Array = []
	if root is ZoneRegion:
		out.append(root)
	for c in root.get_children():
		out.append_array(_find_zone_regions(c))
	return out


func _zone_name_group(zt: int) -> Array:
	match zt:
		GameEnums.ZoneType.NATURE: return [&"natural", "natural_visual"]
		GameEnums.ZoneType.WORKSHOP: return [&"taller", "taller_visual"]
		GameEnums.ZoneType.RECEPTION: return [&"recepcion", "recepcion_visual"]
		_: return []


## Mascota de la tienda: duerme junto a la primera workstation del taller.
func _spawn_cat() -> void:
	var cat: Node2D = load("res://scenes/characters/cat.tscn").instantiate()
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		world = self
	world.add_child(cat)
	var anchor: Node2D = null
	for ws in get_tree().get_nodes_in_group("workstations"):
		anchor = ws as Node2D
		break
	cat.global_position = (anchor.global_position + Vector2(52, 26)) if anchor != null else Vector2(-1000, 120)
	cat.home_position = cat.global_position
	cat.add_to_group("taller_visual")
	MascotaManager.cambiado.connect(_reunir_mascotas)
	_reunir_mascotas()


## Las adoptadas que viven aquí salen junto al gato; las que se mudan al refugio se van.
func _reunir_mascotas() -> void:
	var gato: Node2D = MascotaManager.nodo(&"gato")
	if gato == null:
		return
	for id in Mascotas.M:
		var n: Node2D = MascotaManager.nodo(id)
		if n != null and not MascotaManager.en_casa(id):
			n.queue_free()
		elif n == null and MascotaManager.en_casa(id):
			n = load("res://scenes/characters/cat.tscn").instantiate()
			n.especie = id
			gato.get_parent().add_child(n)
			n.global_position = gato.global_position + Vector2(randf_range(-60, 60), randf_range(10, 34))
			n.home_position = n.global_position
			n._set_zone_visual(n._zone_name_at(gato.global_position))
			n.visible = gato.visible
			n._next_activity(true)


## Conecta SFX a eventos de gameplay (progresion, construcción, UI).
## Centralizado aquí para mantener los managers desacoplados del audio.
func _wire_audio_hooks() -> void:
	# Progresion. Usamos call_deferred para que cascadas (varios logros + misión + pedido
	# en el mismo frame) no spawneen todo el audio + VFX simultáneamente y congelen.
	StatsManager.achievement_unlocked.connect(func(_id, _label):
		AudioManager.call_deferred(&"play_named", &"achievement_unlock")
		var proto: Node2D = get_tree().get_first_node_in_group("protagonist")
		if proto != null:
			VFXManager.call_deferred(&"play", VFXManager.FX.ACHIEVEMENT, proto.global_position + Vector2(0, -32)))
	ResearchManager.research_completed.connect(func(_research):
		AudioManager.call_deferred(&"play_named", &"research_complete"))
	ResearchManager.research_started.connect(func(_research): AudioManager.play_named(&"estudio_empieza", 0.0))
	OrderManager.order_completed.connect(func(_order):
		var counter: Node2D = get_tree().get_first_node_in_group("customer_counter")
		if counter != null:
			VFXManager.call_deferred(&"play", VFXManager.FX.ORDER_COMPLETE, counter.global_position + Vector2(0, -16)))
	# Construcción
	BuildManager.placement_completed.connect(func(_buildable, _pos):
		AudioManager.play_named(&"build_place"))
	# Notificaciones (toast). Las notif genéricas ahora viven en el log del panel
	# Diario y no disparan audio. Los logros ya tocan su propio achievement_unlock.
	# Solo dejamos un ding discreto para ALERTs críticos (que sí salen como toast).
	if NotificationManager.has_signal(&"notification_posted"):
		NotificationManager.notification_posted.connect(func(_text, kind):
			if kind == NotificationManager.Kind.ALERT:
				AudioManager.call_deferred(&"play_named", &"notification"))
	# Workstation upgraded → level_up (cada workstation se autocablea cuando se registra)
	WorkstationManager.workstation_registered.connect(_hook_workstation_audio)
	for ws in WorkstationManager._stations:
		_hook_workstation_audio(ws)
	# Panel abre/cierra → ui_open / ui_close
	UIManager.panel_opened.connect(func(_panel):
		AudioManager.play_named(&"ui_open"))
	UIManager.panel_closed.connect(func(_panel):
		AudioManager.play_named(&"ui_close"))
	call_deferred("_hook_ui_buttons")


func _hook_workstation_audio(station: Node) -> void:
	if station == null or not station.has_signal(&"upgraded"):
		return
	if not station.upgraded.is_connected(_on_workstation_upgraded):
		station.upgraded.connect(_on_workstation_upgraded)


func _on_workstation_upgraded(_new_level: int) -> void:
	AudioManager.play_named(&"mejora")


## Todos los botones, también los que nacen después.
func _hook_ui_buttons() -> void:
	for b in get_tree().root.find_children("*", "BaseButton", true, false):
		_hook_boton(b)
	get_tree().node_added.connect(func(n: Node):
		if n is BaseButton:
			_hook_boton(n))


func _hook_boton(b: BaseButton) -> void:
	if not b.pressed.is_connected(_play_ui_click):
		b.pressed.connect(_play_ui_click)
		b.mouse_entered.connect(_play_ui_hover)


func _play_ui_click() -> void:
	AudioManager.play_named(&"ui_click")


func _play_ui_hover() -> void:
	AudioManager.play_named(&"ui_hover")


func _load_all_catalogs() -> void:
	_load_typed(_items_catalog, ITEMS_DIR, "ItemData")
	# Sin esto, lo que viene de la partida guardada no tenía nombre, icono ni precio.
	for item in _items_catalog:
		InventoryManager.item_lookup[item.id] = item
	_load_typed(_recipes_catalog, RECIPES_DIR, "RecipeData")
	_load_typed(_orders_catalog, ORDERS_DIR, "OrderData")
	_load_typed(_research_catalog, RESEARCH_DIR, "ResearchData")
	_load_typed(_buildables_catalog, BUILDABLES_DIR, "BuildableData")


func _load_typed(target: Array, path: String, expected_class: String) -> void:
	for res in _load_resources_from_dir(path):
		if res == null:
			continue
		var script = res.get_script()
		if script == null or script.get_global_name() != expected_class:
			push_warning("[Bootstrap] %s: skipping resource with mismatched class (expected %s)" % [path, expected_class])
			continue
		target.append(res)


func _load_resources_from_dir(path: String) -> Array:
	var result: Array = []
	var dir := DirAccess.open(path)
	if dir == null:
		return result
	dir.list_dir_begin()
	var file_name: String = dir.get_next()
	while file_name != "":
		if not dir.current_is_dir():
			# En builds exportados los .tres se renombran a .tres.remap. Limpiar el sufijo.
			var clean: String = file_name
			if clean.ends_with(".remap"):
				clean = clean.trim_suffix(".remap")
			if clean.ends_with(".tres") or clean.ends_with(".res"):
				var res: Resource = load(path + clean)
				if res != null:
					result.append(res)
		file_name = dir.get_next()
	dir.list_dir_end()
	return result


func _wire_managers() -> void:
	OrderManager.set_catalog(_orders_catalog)
	ResearchManager.set_catalog(_research_catalog)
	ResearchManager.set_item_catalog(_items_catalog)
	RecipeManager.set_catalog(_recipes_catalog)
	BuildManager.set_catalog(_buildables_catalog)
	BuildManager.unlock_default_buildables(_buildables_catalog)
	# Objetos creados por el jugador (Abracadabra): registrarlos en el catálogo.
	CustomObjectManager.register_all()
	# Cuando el Patio Natural sube de nivel, desbloqueamos los buildables gated.
	ZoneExpansionManager.natural_level_changed.connect(BuildManager.apply_natural_level_unlocks)

	# Wire customer pipeline
	var customer_scene = load(CUSTOMER_SCENE_PATH)
	OrderManager.customer_scene = customer_scene
	OrderManager.spawn_point = get_tree().get_first_node_in_group("customer_spawn")
	OrderManager.counter_point = get_tree().get_first_node_in_group("customer_counter")
	OrderManager.exit_point = get_tree().get_first_node_in_group("customer_exit")

	# Wire shop pipeline
	ShopManager.register_worker_scene(GameEnums.WorkerType.DUENDE, load(WORKER_DUENDE_PATH))
	ShopManager.register_worker_scene(GameEnums.WorkerType.GOLEM, load(WORKER_GOLEM_PATH))
	ShopManager.register_worker_scene(GameEnums.WorkerType.APPRENTICE, load(WORKER_APPRENTICE_PATH))
	ShopManager.register_worker_scene(GameEnums.WorkerType.LENADOR, load(WORKER_LENADOR_PATH))
	ShopManager.register_worker_scene(GameEnums.WorkerType.ESPIRITU, load(WORKER_ESPIRITU_PATH))
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		world = get_node_or_null("World")
	ShopManager.spawn_container = world
	ShopManager.spawn_position_provider = Callable(self, "_spawn_position_for_worker")
	# Los ayudantes comprados se invocan en el Patio Natural (ahí recolectan).
	if not ShopManager.worker_purchased.is_connected(_on_worker_purchased):
		ShopManager.worker_purchased.connect(_on_worker_purchased)

	# Capas que se apartan en modo compacto
	if hud_canvas_path != NodePath(""):
		var hud: Node = get_node_or_null(hud_canvas_path)
		if hud != null:
			WindowController.register_main_ui(hud)
	# Las demás capas de UI (paneles de clientes, atajos, viñeta) viven en
	# CanvasLayers aparte; también deben ocultarse en compact mode para que no
	# se vean por detrás del companion.
	for canvas_name in ["UICanvas", "HotkeyLegend", "VignetteLayer", "ToastOverlay", "TutorialOverlay"]:
		var canvas: Node = get_node_or_null(canvas_name)
		if canvas != null:
			WindowController.register_main_ui(canvas)
	WindowController.register_main_ui.call_deferred(get_node_or_null("Foco"))


func _wire_scene_objects() -> void:
	# Hand workstations their starting recipes (filtered by station type)
	for ws in get_tree().get_nodes_in_group("workstations"):
		var station := ws as Workstation
		if station == null:
			continue
		var matching: Array[RecipeData] = []
		for r in _recipes_catalog:
			if r != null and r.required_station_type == station.station_type:
				matching.append(r)
		for r in matching:
			if r not in station.available_recipes:
				station.available_recipes.append(r)

	# Wire generators -> their ItemData (best guess by resource_type)
	var item_by_type: Dictionary = {
		GameEnums.ResourceType.HERB: _find_item_by_id(&"hierba_lunar"),
		GameEnums.ResourceType.CRYSTAL: _find_item_by_id(&"cristal_cuarzo"),
		GameEnums.ResourceType.IRON_ORE: _find_item_by_id(&"mena_hierro"),
		GameEnums.ResourceType.ARCANE_WOOD: _find_item_by_id(&"madera_arcana"),
		GameEnums.ResourceType.SPIRIT_ESSENCE: _find_item_by_id(&"esencia_espiritual"),
		GameEnums.ResourceType.ARCANE_WATER: _find_item_by_id(&"agua_arcana"),
		GameEnums.ResourceType.MOON_DUST: _find_item_by_id(&"polvo_lunar"),
		GameEnums.ResourceType.AMETHYST_FRAGMENT: _find_item_by_id(&"fragmento_amatista"),
		GameEnums.ResourceType.IRON_INGOT: _find_item_by_id(&"lingote_hierro"),
		GameEnums.ResourceType.ABYSSAL_SALT: _find_item_by_id(&"sal_abisal"),
		GameEnums.ResourceType.UMBRAL_ROOT: _find_item_by_id(&"raiz_umbria"),
		GameEnums.ResourceType.STAR_ASH: _find_item_by_id(&"ceniza_estelar"),
		GameEnums.ResourceType.OBSIDIAN_CORE: _find_item_by_id(&"nucleo_obsidiana"),
		GameEnums.ResourceType.SPECTRE_DUST: _find_item_by_id(&"polvo_espectro"),
		GameEnums.ResourceType.ANCIENT_SAP: _find_item_by_id(&"savia_ancestral"),
		GameEnums.ResourceType.CELESTIAL_SHARD: _find_item_by_id(&"fragmento_celestial"),
		GameEnums.ResourceType.MAGMA_HEART: _find_item_by_id(&"corazon_magmatico"),
		GameEnums.ResourceType.ETERNAL_FROST: _find_item_by_id(&"escarcha_eterna"),
		GameEnums.ResourceType.CRYSTAL_BOLT: _find_item_by_id(&"rayo_cristalizado"),
	}
	# Registrar el mapeo en ResourceManager para que generadores construidos
	# en runtime puedan auto-asignar su item_data via assign_item_to_generator.
	for t in item_by_type:
		ResourceManager.register_type_item(t, item_by_type[t])
	for g in get_tree().get_nodes_in_group("generators"):
		var gen := g as ResourceGenerator
		if gen == null:
			continue
		if gen.item_data == null:
			gen.item_data = item_by_type.get(gen.resource_type)
		# Connect click to GeneratorPanel if available
		if generator_panel_path != NodePath(""):
			var panel: Node = get_node_or_null(generator_panel_path)
			if panel != null and panel.has_method("on_generator_clicked"):
				if not gen.clicked.is_connected(panel.on_generator_clicked):
					gen.clicked.connect(panel.on_generator_clicked)


func _spawn_position_for_worker() -> Vector2:
	# Invocar dentro del Patio Natural (ahí recolectan recursos). Punto al azar
	# dentro del rect de la zona, con margen para no pegarse a los bordes.
	var rect: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.NATURE)
	if rect.size != Vector2.ZERO:
		var p := Vector2.ZERO
		for i in 8:
			p = Vector2(
				randf_range(rect.position.x + 60.0, rect.end.x - 60.0),
				randf_range(rect.position.y + 80.0, rect.end.y - 60.0))
			if Isla.firme(p):
				break
		return p
	# Fallback: cerca del protagonista o el centro del mundo.
	var proto: Node2D = get_tree().get_first_node_in_group("protagonist")
	if proto != null:
		return proto.global_position + Vector2(randf_range(-30, 30), randf_range(-30, 30))
	return Vector2.ZERO


## Ayudante recién comprado: se ubica en su zona de trabajo (grupo visual + visible
## solo si la cámara está en esa zona). El Aprendiz investiga en estaciones del
## Taller, así que se invoca AHÍ; el resto recolecta en el Patio Natural. Su
## home_position (deferido en _ready) queda en la zona correcta porque lo
## reposicionamos antes de que corra el _capture_home diferido.
func _on_worker_purchased(worker_type: int, instance: Node2D) -> void:
	if instance == null or not is_instance_valid(instance):
		return
	var visual_group: StringName = &"natural_visual"
	var cam_zone: StringName = &"natural"
	if worker_type == GameEnums.WorkerType.APPRENTICE:
		visual_group = &"taller_visual"
		cam_zone = &"taller"
		var rect: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.WORKSHOP)
		if rect.size != Vector2.ZERO:
			instance.global_position = Vector2(
				randf_range(rect.position.x + 60.0, rect.end.x - 60.0),
				randf_range(rect.position.y + 80.0, rect.end.y - 60.0))
	instance.add_to_group(visual_group)
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam != null and cam.has_method("get_current_zone"):
		instance.visible = cam.get_current_zone().name == cam_zone


func _find_item_by_id(id: StringName) -> ItemData:
	for i in _items_catalog:
		if i.id == id:
			return i
	return null












## ¿Está esta bandera en la línea de órdenes, con o sin "=valor"?
func _tiene_bandera(nombre: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if a == nombre or a.begins_with(nombre + "="):
			return true
	return false
