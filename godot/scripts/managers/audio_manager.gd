extends Node
## Todo lo que suena. La música, los efectos y el ambiente van cada uno por su bus, y el
## volumen que elige el jugador se pone en el bus: así ninguno se escapa del ajuste.

const MUSIC_BUS: StringName = &"Music"
const SFX_BUS: StringName = &"SFX"
const AMBIENT_BUS: StringName = &"Ambiente"
## Los tres de arriba pasan por este: una escena de novela visual lo apaga entero, y lo
## suyo va por otros dos, con los volúmenes que tengan la música y los efectos.
const JUEGO_BUS: StringName = &"Juego"
const ESCENA_BUS: StringName = &"Escena"
const ESCENA_SFX_BUS: StringName = &"EscenaSFX"

var sfx_master_volume_db: float = 0.0
var music_master_volume_db: float = -10.0
var ambient_master_volume_db: float = 0.0


# ── música ──────────────────────────────────────────────────────────────

const MUSIC_TRACKS: Dictionary = {
	&"dawn":  "res://audio/music/ambient_dawn.wav",
	&"day":   "res://audio/music/ambient_cozy.wav",
	&"dusk":  "res://audio/music/ambient_dusk.wav",
	&"night": "res://audio/music/ambient_night.wav",
	# Tracks expandidos (cozy market y rítmicos para taller / festival / lullaby companion)
	&"market":      "res://audio/music/cozy_market.wav",
	&"twilight":    "res://audio/music/twilight_dreams.wav",
	&"lullaby":     "res://audio/music/lullaby_emporium.wav",
	&"working":     "res://audio/music/working_rhythm.wav",
	&"festival":    "res://audio/music/festival.wav",
	&"meditation":  "res://audio/music/night_meditation.wav",
}
## Lo que hay que mover cada pista para que todas suenen igual de fuertes.
const NIVEL: Dictionary = {
	&"dawn": 2.5, &"day": -3.0, &"dusk": -3.5, &"night": -3.5, &"market": 2.0, &"twilight": -2.5,
	&"lullaby": -3.0, &"working": -2.5, &"festival": 0.0, &"meditation": -2.0,
}
## De día manda la zona; al amanecer, al atardecer y de noche, la hora. Se van turnando.
const TURNOS: Dictionary = {
	&"taller": [&"working", &"day"],
	&"recepcion": [&"market", &"day"],
	&"natural": [&"day", &"lullaby"],
	&"dawn": [&"dawn", &"twilight"],
	&"dusk": [&"dusk", &"twilight"],
	&"night": [&"night", &"lullaby"],
	&"night_natural": [&"meditation", &"night"],
}
const MUSIC_CROSSFADE_SECONDS: float = 4.0
const VUELTAS: int = 2                    ## veces que se repite una pista antes de callar
const DESCANSO := Vector2(14.0, 30.0)     ## segundos solo con el ambiente entre pista y pista

var _music_player: AudioStreamPlayer       ## la que suena
var _music_player_b: AudioStreamPlayer     ## la que se va
var _music_tween: Tween = null
var _current_music_key: StringName = &""   ## vacía mientras descansa
var _turno: StringName = &""
var _ultima: StringName = &""          ## para no repetirla al volver del descanso
var _reloj_musica: float = 0.0             ## lo que falta para callar o para la siguiente
var _pedida: StringName = &""              ## la que ha puesto un evento, hasta que la quite
var _current_zone: StringName = &"taller"
var _agachar: AudioEffectAmplify
var _duck_tween: Tween = null


# ── efectos ─────────────────────────────────────────────────────────────

const VOCES: int = 16
const REPETIR: float = 0.045               ## el mismo sonido dos veces antes de esto es uno solo
const SFX_DIR: String = "res://audio/sfx/"
## Los que no se llaman como su fichero.
const SFX_ALIAS: Dictionary = {&"coin": "coin_pickup", &"bubble": "craft_bubble", &"forge": "forge_clang"}
const DUCK_SFX: Array[StringName] = [&"achievement_unlock", &"order_complete", &"level_up",
	&"research_complete", &"mezcla_nueva", &"villa_restaura", &"cofre", &"hallazgo", &"siege_victory", &"siege_defeat"]
const DUCK_DB: float = -8.0

var _sfx_cache: Dictionary = {}            ## nombre -> AudioStream
var _sfx_pool: Array[AudioStreamPlayer] = []
var _ultima_vez: Dictionary = {}           ## stream -> ms en que sonó


# ── ambiente ────────────────────────────────────────────────────────────

const AMBIENTE_BIOMA: Dictionary = {
	"meadow": {&"ambient_birds": -8.0, &"ambient_wind": -16.0},
	"forest": {&"ambient_birds": -5.0, &"ambient_leaves": -8.0},
	"autumn": {&"ambient_leaves": -3.0, &"ambient_birds": -16.0},
	"snow": {&"ambient_snow": -3.0},
	"desert": {&"ambient_desert": -3.0},
	"swamp": {&"ambient_frogs": -4.0, &"ambient_wind": -18.0},
	"ash": {&"ambient_ash": -3.0, &"ambient_wind": -14.0},
}
const AMBIENTE_ZONA: Dictionary = {
	&"taller": {&"ambient_fire": -15.0},
	&"recepcion": {&"ambient_birds": -20.0, &"ambient_wind": -20.0},
}
const CON_GRILLOS: Array[String] = ["meadow", "forest", "autumn", "swamp"]
const MIRAR_AMBIENTE: float = 0.4
const AMBIENT_FADE_SECONDS: float = 2.0
const OIR_EL_MAR: float = 700.0            ## a esta distancia de la cámara ya se oye el agua

var _ambient_players: Dictionary = {}      ## nombre -> AudioStreamPlayer
var _ambient_meta: Dictionary = {}         ## nombre -> volumen lineal al que va
var _reloj_ambiente: float = 0.0


func _ready() -> void:
	_ensure_buses()
	_music_player = _reproductor(MUSIC_BUS)
	_music_player_b = _reproductor(MUSIC_BUS)
	_de_escena = _reproductor(ESCENA_BUS)
	for i in VOCES:
		_sfx_pool.append(_reproductor(SFX_BUS))
	_load_sfx_cache()
	_cambiar_turno()
	CalendarManager.phase_changed.connect(func(_f): _cambiar_turno())


func _reproductor(bus: StringName) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p


func _ensure_buses() -> void:
	for bus_name in [JUEGO_BUS, MUSIC_BUS, SFX_BUS, AMBIENT_BUS, ESCENA_BUS, ESCENA_SFX_BUS]:
		if AudioServer.get_bus_index(bus_name) == -1:
			AudioServer.add_bus()
			var idx: int = AudioServer.bus_count - 1
			AudioServer.set_bus_name(idx, bus_name)
			AudioServer.set_bus_send(idx, JUEGO_BUS if bus_name in [MUSIC_BUS, SFX_BUS, AMBIENT_BUS] else &"Master")
	_agachar = AudioEffectAmplify.new()
	AudioServer.add_bus_effect(AudioServer.get_bus_index(MUSIC_BUS), _agachar)
	AudioServer.add_bus_effect(AudioServer.get_bus_index(ESCENA_BUS), _agachar)
	# Si coinciden muchas cosas, que se aprieten en vez de romper.
	var tope := AudioEffectHardLimiter.new()
	tope.ceiling_db = -1.0
	AudioServer.add_bus_effect(0, tope)
	set_music_volume_db(music_master_volume_db)


## Todo lo que hay en audio/sfx menos los ambientes, que se cargan al hacer falta.
func _load_sfx_cache() -> void:
	for f in ResourceLoader.list_directory(SFX_DIR):
		if f.get_extension() == "wav":
			_sfx_cache[StringName(f.get_basename())] = load(SFX_DIR + f)
	for alias in SFX_ALIAS:
		_sfx_cache[alias] = _sfx_cache.get(StringName(SFX_ALIAS[alias]))


func _process(delta: float) -> void:
	_reloj_musica -= delta
	if _reloj_musica <= 0.0 and _pedida == &"":
		if _current_music_key != &"":
			_callar()
		else:
			_poner_turno()
	_reloj_ambiente -= delta
	if _reloj_ambiente <= 0.0:
		_reloj_ambiente = MIRAR_AMBIENTE
		_mirar_ambiente()
	for key in _ambient_players:
		var p: AudioStreamPlayer = _ambient_players[key]
		var meta: float = _ambient_meta.get(key, 0.0)
		if p.volume_linear != meta:
			p.volume_linear = move_toward(p.volume_linear, meta, delta / AMBIENT_FADE_SECONDS)
		p.stream_paused = p.volume_linear <= 0.0


# ── música ──────────────────────────────────────────────────────────────

func _resolve_turno() -> StringName:
	match CalendarManager.current_phase:
		CalendarManager.Phase.NIGHT: return &"night_natural" if _current_zone == &"natural" else &"night"
		CalendarManager.Phase.DAWN: return &"dawn"
		CalendarManager.Phase.DUSK: return &"dusk"
	return _current_zone if TURNOS.has(_current_zone) else &"natural"


func _cambiar_turno() -> void:
	var t: StringName = _resolve_turno()
	if t == _turno:
		return
	_turno = t
	if _pedida != &"":
		return
	# Si lo que suena también vale para el sitio nuevo, no se corta.
	if not _current_music_key in TURNOS[t]:
		_poner_turno()


func _poner_turno() -> void:
	var lista: Array = TURNOS[_turno]
	_crossfade_to_track(lista[(lista.find(_ultima) + 1) % lista.size()])


func _crossfade_to_track(key: StringName) -> void:
	if key == _current_music_key:
		return
	var stream: AudioStream = en_bucle(load(MUSIC_TRACKS[key]))
	_callar()
	_current_music_key = key
	_ultima = key
	_reloj_musica = stream.get_length() * VUELTAS
	_music_player.stream = stream
	_music_player.volume_linear = 0.0
	_music_player.play()
	_music_tween.tween_property(_music_player, "volume_linear", db_to_linear(NIVEL[key]), MUSIC_CROSSFADE_SECONDS)


## Se va apagando lo que suena, y queda libre el otro reproductor.
func _callar() -> void:
	if _music_tween != null:
		_music_tween.kill()
	_music_player_b.stop()
	var se_va: AudioStreamPlayer = _music_player
	_music_player = _music_player_b
	_music_player_b = se_va
	_current_music_key = &""
	_reloj_musica = randf_range(DESCANSO.x, DESCANSO.y)
	_music_tween = create_tween().set_parallel()
	_music_tween.tween_property(se_va, "volume_linear", 0.0, MUSIC_CROSSFADE_SECONDS)
	_music_tween.tween_callback(se_va.stop).set_delay(MUSIC_CROSSFADE_SECONDS)


## Pone una música y no la suelta hasta que se llame a quitar_musica.
func poner_musica(key: StringName) -> void:
	_pedida = key
	_crossfade_to_track(key)


func quitar_musica() -> void:
	_pedida = &""
	_poner_turno()


# ── escenas ─────────────────────────────────────────────────────────────

const ESCENAS_DIR: String = "res://audio/escenas/"   ## los temas, de tools/musica_escenas.py
const CALLAR_JUEGO: float = 0.8
const VOLVER_JUEGO: float = 2.0

var _de_escena: AudioStreamPlayer
var _escena: Object = null                 ## la que está puesta, o null
var _escena_tween: Tween = null


## El juego se calla del todo y suena el tema de la escena, hasta que ella misma lo suelte.
func entra_escena(quien: Object, tema: StringName) -> void:
	_escena = quien
	_de_escena.stream = en_bucle(load(ESCENAS_DIR + tema + ".ogg"))
	_de_escena.volume_linear = 0.0
	_de_escena.play()
	_fundir_escena(1.0, CALLAR_JUEGO)


func sale_escena(quien: Object) -> void:
	if _escena != quien:
		return
	_escena = null
	_fundir_escena(0.0, VOLVER_JUEGO)
	_escena_tween.chain().tween_callback(_de_escena.stop)


func _fundir_escena(cuanta: float, tarda: float) -> void:
	if _escena_tween != null:
		_escena_tween.kill()
	_escena_tween = create_tween().set_parallel()
	_escena_tween.tween_property(_de_escena, "volume_linear", cuanta, tarda)
	_escena_tween.tween_method(_volumen_juego, AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(JUEGO_BUS)), 1.0 - cuanta, tarda)


func _volumen_juego(v: float) -> void:
	var i: int = AudioServer.get_bus_index(JUEGO_BUS)
	AudioServer.set_bus_volume_linear(i, v)
	AudioServer.set_bus_mute(i, v <= 0.001)


func _duck_music() -> void:
	if _duck_tween != null:
		_duck_tween.kill()
	_duck_tween = create_tween()
	_duck_tween.tween_property(_agachar, "volume_db", DUCK_DB, 0.12)
	_duck_tween.tween_interval(0.9)
	_duck_tween.tween_property(_agachar, "volume_db", 0.0, 1.4)


# ── efectos ─────────────────────────────────────────────────────────────

## Reproduce un efecto por su nombre: el del fichero en audio/sfx, o su alias.
func play_named(sfx_name: StringName, pitch_variation: float = 0.06, extra_db: float = 0.0) -> void:
	_sonar(_sfx_cache.get(sfx_name), 1.0 + randf_range(-pitch_variation, pitch_variation), extra_db, _bus_de(sfx_name))
	if sfx_name in DUCK_SFX and _escena == null:
		_duck_music()


## Uno de la propia escena, que se oye aunque el juego esté callado.
func play_escena(sfx_name: StringName) -> void:
	_sonar(_sfx_cache.get(sfx_name), 1.0, 0.0, ESCENA_SFX_BUS)
	if sfx_name in DUCK_SFX:
		_duck_music()


## Con una escena delante no hay más botones que los suyos.
func _bus_de(sfx_name: StringName) -> StringName:
	return ESCENA_SFX_BUS if _escena != null and sfx_name.begins_with("ui_") else SFX_BUS


## Lo mismo en un tono exacto: para notas que van en escala.
func play_tono(sfx_name: StringName, tono: float = 1.0, extra_db: float = 0.0) -> void:
	_sonar(_sfx_cache.get(sfx_name), tono, extra_db, _bus_de(sfx_name))


func play_sfx(stream: AudioStream, pitch_variation: float = 0.0, extra_db: float = 0.0) -> void:
	_sonar(stream, 1.0 + randf_range(-pitch_variation, pitch_variation), extra_db)


func _sonar(stream: AudioStream, tono: float, extra_db: float, bus: StringName = SFX_BUS) -> void:
	if stream == null:
		return
	var ahora: int = Time.get_ticks_msec()
	if ahora - int(_ultima_vez.get(stream, -1000)) < REPETIR * 1000.0:
		return
	_ultima_vez[stream] = ahora
	# Una voz libre; si no queda, la que lleve más rato sonando.
	var voz: AudioStreamPlayer = _sfx_pool[0]
	for p in _sfx_pool:
		if not p.playing:
			voz = p
			break
		if p.get_playback_position() > voz.get_playback_position():
			voz = p
	voz.stream = stream
	voz.bus = bus
	voz.pitch_scale = tono
	voz.volume_db = extra_db
	voz.play()


## Un paso, según lo que se pisa ahí.
func pisar(pos: Vector2) -> void:
	var suelo: String = "madera"
	if ZoneExpansionManager.map_rect().has_point(pos):
		match Isla.bioma(pos):
			"snow": suelo = "nieve"
			"desert", "ash": suelo = "arena"
			_: suelo = "hierba"
	play_positional(StringName("paso_%s_%d" % [suelo, randi_range(1, 3)]), pos, 0.08)


## Reproduce un SFX atenuado por la cámara: fuerte solo si hay zoom cercano y el
## emisor está cerca del centro de la vista; se apaga con la cámara alejada o el
## emisor fuera de foco. Para sonidos "de proximidad" como los pasos.
const _AUDIBLE_ZOOM_MIN: float = 1.05   ## por debajo de esto, prácticamente en silencio
const _FULL_ZOOM: float = 1.9           ## desde aquí, sin penalización por zoom
const _NEAR_PX: float = 130.0           ## radio (en px de pantalla) de volumen pleno
const _FAR_PX: float = 560.0            ## más allá, silencio
const _MIN_GAIN: float = 0.03           ## por debajo, ni se reproduce
const _MAX_ATTEN_DB: float = -26.0      ## atenuación máxima audible

func play_positional(sfx_name: StringName, world_pos: Vector2, pitch_variation: float = 0.06) -> void:
	var stream: AudioStream = _sfx_cache.get(sfx_name)
	if stream == null:
		return
	var cam: Camera2D = get_viewport().get_camera_2d() if get_viewport() != null else null
	if cam == null:
		play_sfx(stream, pitch_variation)
		return
	var zoom_level: float = cam.zoom.x
	var zoom_factor: float = smoothstep(_AUDIBLE_ZOOM_MIN, _FULL_ZOOM, zoom_level)
	if zoom_factor <= 0.0:
		return
	var screen_dist: float = cam.get_screen_center_position().distance_to(world_pos) * zoom_level
	var proximity: float = 1.0 - smoothstep(_NEAR_PX, _FAR_PX, screen_dist)
	var gain: float = zoom_factor * proximity
	if gain <= _MIN_GAIN:
		return
	play_sfx(stream, pitch_variation, maxf(_MAX_ATTEN_DB, linear_to_db(gain)))


# ── ambiente ────────────────────────────────────────────────────────────

## El mismo sonido, dando la vuelta entero.
static func en_bucle(stream: AudioStream) -> AudioStream:
	if stream is AudioStreamWAV:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = roundi(stream.get_length() * stream.mix_rate)   # con 0 no llega a sonar
	elif stream is AudioStreamOggVorbis:
		stream.loop = true
	return stream


## Un ambiente ya en bucle, para quien lo quiera poner en un sitio concreto.
func get_loop_stream(sfx_name: StringName) -> AudioStream:
	return en_bucle(load(SFX_DIR + sfx_name + ".ogg"))


func on_zone_changed(zone_name: StringName) -> void:
	_current_zone = zone_name
	_cambiar_turno()
	_reloj_ambiente = 0.0


## Qué se oye donde está mirando la cámara: el bioma, la hora y si hay agua cerca.
func _mirar_ambiente() -> void:
	var quiere: Dictionary = {}
	var noche: float = CalendarManager.get_darkness()
	var cam: Camera2D = get_viewport().get_camera_2d()
	if _current_zone == &"natural" and cam != null:
		var ojo: Vector2 = cam.get_screen_center_position()
		var bioma: String = Isla.bioma(ojo)
		var tierra: float = 1.0 - _agua_cerca(ojo)
		for key in AMBIENTE_BIOMA[bioma]:
			quiere[key] = db_to_linear(AMBIENTE_BIOMA[bioma][key]) * maxf(tierra, 0.25)
		quiere[&"ambient_water"] = db_to_linear(-3.0) * (1.0 - tierra)
		if bioma in CON_GRILLOS:
			quiere[&"ambient_crickets"] = db_to_linear(-4.0) * noche * tierra
	else:
		for key in AMBIENTE_ZONA.get(_current_zone, {}):
			quiere[key] = db_to_linear(AMBIENTE_ZONA[_current_zone][key])
	if quiere.has(&"ambient_birds"):
		quiere[&"ambient_birds"] *= 1.0 - noche       # de noche duermen
	for key in quiere:
		if quiere[key] > 0.004 and not _ambient_players.has(key):
			var p: AudioStreamPlayer = _reproductor(AMBIENT_BUS)
			p.stream = get_loop_stream(key)
			p.volume_linear = 0.0
			p.play(randf() * p.stream.get_length())
			_ambient_players[key] = p
	_ambient_meta = quiere


## Cuánto del alrededor es agua, de 0 a 1.
func _agua_cerca(ojo: Vector2) -> float:
	var agua: int = 0
	for i in 16:
		var l: int = Isla.letra(ojo + Vector2.from_angle(TAU * i / 8.0) * OIR_EL_MAR * (0.5 if i < 8 else 1.0))
		agua += int(l == Isla.MAR or l == Isla.AGUA)
	return agua / 16.0


# ── volúmenes ───────────────────────────────────────────────────────────

var _compania: float = -1.0   ## volumen en el modo compañero; -1 = el juego entero


## Solo música y ambiente, a este volumen, sin efectos sueltos. Con -1, todo como siempre.
## No toca lo que el jugador tiene elegido para el juego entero.
func en_compania(volumen: float) -> void:
	_compania = volumen
	set_music_volume_db(music_master_volume_db)
	set_sfx_volume_db(sfx_master_volume_db)
	set_ambient_volume_db(ambient_master_volume_db)


func _bus_db(bus: StringName, db: float) -> void:
	if _compania >= 0.0:
		db = -80.0 if bus == SFX_BUS else db + linear_to_db(maxf(_compania, 0.0001))
	var i: int = AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_db(i, db)
	AudioServer.set_bus_mute(i, db <= -59.0)


func set_music_volume_db(db: float) -> void:
	music_master_volume_db = db
	_bus_db(MUSIC_BUS, db)
	_bus_db(ESCENA_BUS, db)


func set_sfx_volume_db(db: float) -> void:
	sfx_master_volume_db = db
	_bus_db(SFX_BUS, db)
	_bus_db(ESCENA_SFX_BUS, db)


func set_ambient_volume_db(db: float) -> void:
	ambient_master_volume_db = db
	_bus_db(AMBIENT_BUS, db)


func get_save_state() -> Dictionary:
	return {
		"music_db": music_master_volume_db,
		"sfx_db": sfx_master_volume_db,
		"ambiente_db": ambient_master_volume_db,
	}


func load_save_state(data: Dictionary) -> void:
	set_music_volume_db(float(data.get("music_db", music_master_volume_db)))
	set_sfx_volume_db(float(data.get("sfx_db", sfx_master_volume_db)))
	set_ambient_volume_db(float(data.get("ambiente_db", ambient_master_volume_db)))
