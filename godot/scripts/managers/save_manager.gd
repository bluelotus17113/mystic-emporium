extends Node
## Sistema de guardado con 3 slots. Compatibilidad con saves antiguas
## (un único savegame.json en la raíz de user://).

const SLOT_COUNT: int = 3
const SAVE_VERSION: int = 2
const LEGACY_PATH: String = "user://savegame.json"

signal game_saved(slot: int)
signal game_loaded(slot: int)

var current_slot: int = 0

## Set por main_menu antes de change_scene. game_bootstrap lo consume al final
## de _ready() para garantizar que BuildManager/WorkstationManager.load_save_state
## reinstancien sobre la escena correcta (main_game), no sobre main_menu.
var pending_load_slot: int = -1


const AUTOSAVE_INTERVAL: float = 120.0  ## autosave cada 2 min + al cambiar de día
var _autosave_accum: float = 0.0
var guardado_en: float = 0.0  ## cuándo se guardó la partida que se ha cargado (0 = ninguna)
var _world_ready: bool = false  ## no autosavear en el menú principal
## Modo SOLO LECTURA para los arranques de diagnóstico (--testnotif, --spikes,
## --captura, --escaparate...). Sin esto, un arranque de herramienta escribe en
## la partida del jugador: el 2026-08-01 uno con el bootstrap roto guardó un
## mundo vacío encima de un save de 341 construcciones y 292k monedas. Se pudo
## recuperar del .bak, pero no debe poder repetirse.
var _solo_lectura: bool = false
const BANDERAS_DIAGNOSTICO: Array[String] = [
	"--testnotif", "--testarboles", "--spikes", "--perfprobe", "--escaparate",
	"--sinsombras", "--hora", "--captura", "--mueveprop",
	"--diaghud", "--capturapaneles", "--capturaviaje", "--sintelon",
	"--caprecolectable", "--diagencuentros", "--diagrina", "--ausencia", "--testvida", "--probar",
]


## El modo prueba (ver ModoPrueba): qué abrir al entrar; &"" si se juega de verdad.
var probar: StringName = &""


## Se entra con la partida de siempre, pero nada de lo que pase se guarda. Para salir hay
## que reiniciar(), que es lo que hace el botón del panel.
func modo_prueba(que: StringName = &"panel") -> void:
	probar = que
	_solo_lectura = true


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		for b in BANDERAS_DIAGNOSTICO:
			if a == b or a.begins_with(b + "="):
				_solo_lectura = true
				break
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--probar"):
			modo_prueba(StringName(a.get_slice("=", 1)) if "=" in a else &"panel")
	if _solo_lectura:
		print("[Save] SOLO LECTURA: arranque de diagnóstico, no se guardará nada.")
	get_tree().auto_accept_quit = false
	_migrate_legacy()
	# Autosave al terminar cada día del juego (solo con partida activa).
	CalendarManager.day_changed.connect(func(_d, _s):
		if _world_ready:
			save_game())


func es_diagnostico() -> bool:
	return _solo_lectura


func mark_world_ready(ready: bool = true) -> void:
	_world_ready = ready
	_autosave_accum = 0.0


func _process(delta: float) -> void:
	if not _world_ready:
		return
	_autosave_accum += delta
	if _autosave_accum >= AUTOSAVE_INTERVAL:
		_autosave_accum = 0.0
		save_game()


func _notification(what: int) -> void:
	# Si el mundo no llegó a cargar, save_game() no escribe nada, pero cerrar se cierra.
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		save_game()
		get_tree().quit()


func _slot_path(slot: int) -> String:
	return "user://save_slot_%d.json" % slot


func _slot_tmp_path(slot: int) -> String:
	return "user://save_slot_%d.json.tmp" % slot


func _slot_bak_path(slot: int) -> String:
	return "user://save_slot_%d.json.bak" % slot


## Las «s0_guardada_…» son aparte: salen en la lista y no se borran nunca solas.
## Copias rotativas: una cada media hora de juego como mucho, y las últimas de cada
## partida que se dio por terminada. Van aparte: borrar una partida no las toca.
const COPIAS_DIR: String = "user://copias/"
const COPIA_CADA: float = 1800.0
const COPIAS_MAX: int = 8
const COPIAS_FIN_MAX: int = 3
var _ultima_copia: float = 0.0


## Copia el guardado tal y como está en disco. `fin`: la partida se acaba aquí.
func copiar(slot: int = current_slot, fin: bool = false) -> bool:
	if _solo_lectura or _read_and_parse(_slot_path(slot)) == null:
		return false
	DirAccess.make_dir_recursive_absolute(COPIAS_DIR)
	var pre: String = "s%d_%s_" % [slot, "fin" if fin else "auto"]
	var ahora: int = int(Time.get_unix_time_from_system())
	if DirAccess.copy_absolute(_slot_path(slot), "%s%s%d.json" % [COPIAS_DIR, pre, ahora]) != OK:
		return false
	_ultima_copia = ahora
	var mias: Array = Array(DirAccess.get_files_at(COPIAS_DIR)).filter(func(f): return f.begins_with(pre))
	mias.sort()   # la hora va en el nombre, y siempre con las mismas cifras
	for f in mias.slice(0, maxi(0, mias.size() - (COPIAS_FIN_MAX if fin else COPIAS_MAX))):
		DirAccess.remove_absolute(COPIAS_DIR + f)
	return true


## Las copias que se pueden abrir, de la más nueva a la más vieja: [{ruta, hora, dia, monedas, fin}].
func copias(slot: int = current_slot) -> Array:
	var lista: Array = []
	for f in DirAccess.get_files_at(COPIAS_DIR) if DirAccess.dir_exists_absolute(COPIAS_DIR) else PackedStringArray():
		if not f.begins_with("s%d_" % slot):
			continue
		var d = _read_and_parse(COPIAS_DIR + f)
		if d != null:
			lista.append({"ruta": COPIAS_DIR + f, "hora": int(d.get("timestamp", 0)), "fin": "_fin_" in f or "_guardada_" in f,
				"dia": int(d.get("calendar", {}).get("current_day", 1)), "monedas": int(d.get("inventory", {}).get("arcane_coins", 0))})
	lista.sort_custom(func(a, b): return a.hora > b.hora)
	return lista


## Vuelve a una copia. La partida de ahora se guarda antes como otra copia.
func recuperar(ruta: String, slot: int = current_slot) -> bool:
	if _solo_lectura or _read_and_parse(ruta) == null:
		return false
	copiar(slot, true)
	if DirAccess.copy_absolute(ruta, _slot_path(slot)) != OK:
		return false
	_world_ready = false   # que nadie guarde ya lo que hay en memoria encima
	reiniciar()
	return true


## Los gestores viven toda la sesión y se quedarían con lo de la partida anterior:
## cambiar de partida es empezar el programa de nuevo.
func reiniciar(al_menu: bool = false) -> void:
	var args: PackedStringArray = OS.get_cmdline_args()
	# Godot se come `--path`: sin él, lanzado desde otra carpeta no encontraría el juego.
	if not OS.has_feature("template"):
		args = PackedStringArray(["--path", ProjectSettings.globalize_path("res://")]) + args
	if al_menu:
		args.append_array(["--", "--menu"])
	OS.set_restart_on_exit(true, args)
	get_tree().quit()


func _migrate_legacy() -> void:
	if FileAccess.file_exists(LEGACY_PATH) and not FileAccess.file_exists(_slot_path(0)):
		var f := FileAccess.open(LEGACY_PATH, FileAccess.READ)
		if f == null:
			return
		var raw: String = f.get_as_text()
		f.close()
		var out := FileAccess.open(_slot_path(0), FileAccess.WRITE)
		if out == null:
			return
		out.store_string(raw)
		out.close()
		print("[Save] Migrated legacy save to slot 0.")


func select_slot(slot: int) -> void:
	current_slot = clamp(slot, 0, SLOT_COUNT - 1)


func save_game(slot: int = -1) -> void:
	if _solo_lectura or not _world_ready:   # a medio cargar no se guarda
		return
	if slot < 0:
		slot = current_slot
	var data := {
		"version": SAVE_VERSION,
		"timestamp": Time.get_unix_time_from_system(),
		"inventory": InventoryManager.get_save_state(),
		"upgrades": EmporiumUpgradeManager.get_save_state(),
		"siege": SiegeManager.get_save_state(),
		"stats": StatsManager.get_save_state(),
		"calendar": CalendarManager.get_save_state(),
		"recipes": RecipeManager.get_save_state(),
		"research": ResearchManager.get_save_state(),
		"build": BuildManager.get_save_state(),
		"idle": IdleAutomationManager.get_save_state(),
		"prestige": PrestigeManager.get_save_state(),
		"daily_quest": DailyQuestManager.get_save_state(),
		"album": AlbumManager.get_save_state(),
		"villa": VillaManager.get_save_state(),
		"mascotas": MascotaManager.get_save_state(),
		"isla": IslaManager.get_save_state(),
		"recepcion": RecepcionManager.get_save_state(),
		"wardrobe": WardrobeManager.get_save_state(),
		"zones": ZoneExpansionManager.get_save_state(),
		"tutorial": TutorialManager.get_save_state(),
		"audio": AudioManager.get_save_state(),
		"ending": EndingManager.get_save_state(),
		"workstations": WorkstationManager.get_save_state(),
		"orders": OrderManager.get_save_state(),
		"event": EventManager.get_save_state(),
		"shop": ShopManager.get_save_state(),
		"contratos": Contratos.get_save_state(),
	}
	var path: String = _slot_path(slot)
	var tmp_path: String = _slot_tmp_path(slot)
	var bak_path: String = _slot_bak_path(slot)
	# 1) Escribir a .tmp. Si esto falla, el slot real queda intacto.
	var file := FileAccess.open(tmp_path, FileAccess.WRITE)
	if file == null:
		push_error("[Save] Could not open tmp: %s" % tmp_path)
		return
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	# Con el disco lleno sale un fichero a medias: se deja la partida buena como está.
	if _read_and_parse(tmp_path) == null:
		push_error("[Save] Escritura incompleta: %s" % tmp_path)
		NotificationManager.post("No se ha podido guardar. ¿Queda sitio en el disco?", NotificationManager.Kind.ALERT)
		return
	# 2) Rotar el slot anterior a .bak (descarta .bak previo si existe).
	var dir := DirAccess.open("user://")
	if dir == null:
		push_error("[Save] Could not open user:// dir")
		return
	if dir.file_exists(path.get_file()):
		if dir.file_exists(bak_path.get_file()):
			dir.remove(bak_path.get_file())
		dir.rename(path.get_file(), bak_path.get_file())
	# 3) Promover .tmp → slot real.
	dir.rename(tmp_path.get_file(), path.get_file())
	current_slot = slot
	if data.timestamp - _ultima_copia >= COPIA_CADA:
		copiar(slot)
	print("[Save] Saved slot %d → %s" % [slot, path])
	game_saved.emit(slot)


func _read_and_parse(path: String):
	if not FileAccess.file_exists(path):
		return null
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	var raw: String = file.get_as_text()
	file.close()
	var parsed = JSON.parse_string(raw)
	if typeof(parsed) != TYPE_DICTIONARY:
		return null
	return parsed


func load_game(slot: int = -1) -> bool:
	if slot < 0:
		slot = current_slot
	var path: String = _slot_path(slot)
	var parsed = _read_and_parse(path)
	if parsed == null:
		# Slot ausente o corrupto. Probar .bak (escritura anterior).
		var bak: String = _slot_bak_path(slot)
		parsed = _read_and_parse(bak)
		if parsed == null:
			for c in copias(slot):
				if not c.fin:
					parsed = _read_and_parse(c.ruta)
					push_warning("[Save] Slot %d: recuperado de %s" % [slot, c.ruta])
					break
		if parsed == null:
			if FileAccess.file_exists(path):
				push_error("[Save] Corrupt slot %d and no usable .bak" % slot)
			else:
				print("[Save] No save in slot %d" % slot)
			return false
		push_warning("[Save] Slot %d corrupt — recovered from .bak" % slot)
	if parsed.has("inventory"):
		InventoryManager.load_save_state(parsed.inventory)
	if parsed.has("upgrades"):
		EmporiumUpgradeManager.load_save_state(parsed.upgrades)
	if parsed.has("siege"):
		SiegeManager.load_save_state(parsed.siege)
	if parsed.has("stats"):
		StatsManager.load_save_state(parsed.stats)
	if parsed.has("calendar"):
		CalendarManager.load_save_state(parsed.calendar)
	if parsed.has("recipes"):
		RecipeManager.load_save_state(parsed.recipes)
	# ponytail: research va antes que build para que los unlocks reapliquen primero
	# por si algún building se desbloqueó vía investigación completada.
	if parsed.has("research"):
		ResearchManager.load_save_state(parsed.research)
	if parsed.has("build"):
		BuildManager.load_save_state(parsed.build)
	RecepcionManager.load_save_state(parsed.get("recepcion", {}))
	if parsed.has("prestige"):
		PrestigeManager.load_save_state(parsed.prestige)
	if parsed.has("daily_quest"):
		DailyQuestManager.load_save_state(parsed.daily_quest)
	if parsed.has("album"):
		AlbumManager.load_save_state(parsed.album)
	if parsed.has("villa"):
		VillaManager.load_save_state(parsed.villa)
	MascotaManager.load_save_state(parsed.get("mascotas", {}))
	if parsed.has("isla"):
		IslaManager.load_save_state(parsed.isla)
	if parsed.has("wardrobe"):
		WardrobeManager.load_save_state(parsed.wardrobe)
	if parsed.has("zones"):
		ZoneExpansionManager.load_save_state(parsed.zones)
	if parsed.has("idle"):
		IdleAutomationManager.load_save_state(parsed.idle)
	if parsed.has("tutorial"):
		TutorialManager.load_save_state(parsed.tutorial)
	if parsed.has("audio"):
		AudioManager.load_save_state(parsed.audio)
	if parsed.has("ending"):
		EndingManager.load_save_state(parsed.ending)
	# WorkstationManager debe ir DESPUÉS de BuildManager: éste reinstancia las
	# stations en su grid_pos original y aquí les reaplicamos level + craft activo.
	if parsed.has("workstations"):
		WorkstationManager.load_save_state(parsed.workstations)
	# Orders va al final: requiere que OrderManager.customer_scene/spawn_point ya
	# estén cableados (los setea game_bootstrap antes de invocar load_game).
	if parsed.has("orders"):
		OrderManager.load_save_state(parsed.orders)
	if parsed.has("event"):
		EventManager.load_save_state(parsed.event)
	# Shop al final: requiere ShopManager.spawn_container/worker_scenes ya cableados.
	if parsed.has("shop"):
		ShopManager.load_save_state(parsed.shop)
	# Contratos DESPUÉS del shop: su tope de 10 por tipo cuenta los ayudantes del
	# grupo "workers", y esos los acaba de reinstanciar ShopManager. Antes contaría 0
	# y diría que hay plazas libres cuando no las hay.
	if parsed.has("contratos"):
		Contratos.load_save_state(parsed.contratos)
	current_slot = slot
	guardado_en = float(parsed.get("timestamp", 0.0))
	print("[Save] Loaded slot %d" % slot)
	game_loaded.emit(slot)
	return true


func has_save(slot: int = -1) -> bool:
	if slot < 0:
		slot = current_slot
	return FileAccess.file_exists(_slot_path(slot)) or FileAccess.file_exists(_slot_bak_path(slot))


func has_any_save() -> bool:
	for i in SLOT_COUNT:
		if FileAccess.file_exists(_slot_path(i)):
			return true
	return false


func get_slot_metadata(slot: int) -> Dictionary:
	if not has_save(slot):
		return {"exists": false}
	var parsed = _read_and_parse(_slot_path(slot))
	if parsed == null:
		parsed = _read_and_parse(_slot_bak_path(slot))
	if parsed == null:
		return {"exists": false, "corrupt": true}
	var inv: Dictionary = parsed.get("inventory", {})
	var cal: Dictionary = parsed.get("calendar", {})
	var stats: Dictionary = parsed.get("stats", {}).get("stats", {})
	var ts: int = int(parsed.get("timestamp", 0))
	return {
		"exists": true,
		"day": cal.get("current_day", 1),
		"coins": inv.get("arcane_coins", 0),
		"reputation": inv.get("reputation", 0),
		"playtime": stats.get("playtime_seconds", 0),
		"timestamp": ts,
	}


func delete_save(slot: int = -1) -> void:
	if slot < 0:
		slot = current_slot
	if _solo_lectura:
		return
	copiar(slot, true)
	# Borrar slot + .bak para que un load posterior no auto-recupere desde backup.
	for p in [_slot_path(slot), _slot_bak_path(slot)]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(p))
	print("[Save] Slot %d deleted." % slot)
