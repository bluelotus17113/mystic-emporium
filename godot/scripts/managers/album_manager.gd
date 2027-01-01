extends Node
## Álbum de clientes: qué vecinos han venido (pedido completado) y cuántas veces.
## La skin ES la persona: tiene nombre propio y, cuando ha venido bastante, su
## carácter y su pedido de siempre se quedan fijos y vuelve a por él.

signal album_updated(skin: StringName)
signal encargo_cerrado(skin: StringName, capitulo: int)
signal episodio_listo(skin: StringName, otros: int)   ## y cuántos más a la vez
signal episodio_visto(skin: StringName)   ## solo la primera vez
signal capitulo_listo(i: int)             ## de la historia de la maga
signal capitulo_visto(i: int)             ## solo la primera vez

const NOMBRES: Dictionary = {
	&"npc_aldeano": "Tomás", &"npc_aventurero_novato": "Iker", &"npc_aventurero_veterano": "Brunilda",
	&"npc_comerciante": "Zoraida", &"npc_anciano_sabio": "Don Anselmo", &"npc_nino_curioso": "Lucio",
	&"npc_cocinero": "Paprika", &"npc_doctor": "Galeno", &"npc_caballero": "Sir Alarico",
	&"npc_mago_iniciado": "Merlín Jr.", &"npc_druida": "Salvia", &"npc_bardo": "Laúdez",
	&"npc_sacerdote": "Prudencio", &"npc_ladron": "Dedos", &"npc_pirata": "Malamar",
	&"npc_elfo_bosque": "Faelar", &"npc_elfo_oscuro": "Nyx", &"npc_enano_forjador": "Yunque",
	&"npc_orco_mercenario": "Grumo", &"npc_halfling": "Bizcocho", &"npc_hada_visitante": "Pizca",
	&"npc_vampiro": "Vladimiro", &"npc_hombre_lobo": "Aullón", &"npc_fantasma": "Bú",
	&"npc_angel": "Serafina", &"npc_esqueleto": "Huesitos", &"npc_genio": "Frasquito",
	&"npc_bandido": "Pañuelo", &"npc_periodista": "Tinta", &"npc_misterioso": "Quién Sabe",
	&"npc_paladin": "Aurelia", &"npc_archimago": "Cósimo", &"npc_caballero_negro": "Azabache",
	&"npc_brujo_oscuro": "Malaquías", &"npc_demonio_menor": "Chispas", &"npc_princesa": "Violeta",
	&"npc_principe": "Florián", &"npc_rey": "Rey Baldo", &"npc_reina": "Reina Isaura",
	&"npc_emperador": "Emperador Máximo", &"npc_inspector": "Lupa", &"npc_inspector_calidad": "Sello",
	&"npc_critico_gastronomico": "Paladar", &"npc_celebrities": "Estrella",
	&"ogro_migas": "Migas",
}
## Visitas para que te conozca, para ser habitual y para ser amigo.
const TRATO: Array[int] = [3, 8, 15]
const NOMBRE_TRATO: Array[String] = ["De paso", "Te conoce", "Habitual", "Amigo de la casa"]
const VISITAS_POR_REGALO: int = 10

## skin base_name ("npc_aldeano") -> nº de pedidos completados a ese cliente
var served: Dictionary = {}
## skin -> {favorito: id del item, caracter: id de personalidad, regalos: int, ultima: unix}
var fichas: Dictionary = {}
var peces: Dictionary = {}     ## pez -> {n: veces, cm: el mayor} (ver Peces)
## misterio -> {id del item: si era eso}: lo que ya se ha probado (ver Misterios).
var misterios: Dictionary = {}
var capitulos: Array = []      ## de la maga, los leídos: lo que se contestó en cada uno
var _maga_avisada: int = -1    ## el último del que se ha dicho algo
var charlas: Dictionary = {}   ## "npc_a|npc_b", por orden -> veces que han hablado en la cola


## Apunta una visita. Devuelve true si toca que traiga un regalo.
func record(skin: StringName, item: ItemData = null, caracter: StringName = &"") -> bool:
	if skin == &"":
		return false
	served[skin] = get_count(skin) + 1
	var regala: bool = false
	if es_conocido(skin):
		if not fichas.has(skin):
			fichas[skin] = {
				"favorito": String(item.id) if item != null else "",
				"caracter": String(caracter),
				# Quien ya venía de antes trae un regalo, no todos los atrasados.
				"regalos": maxi(0, get_count(skin) / VISITAS_POR_REGALO - 1),
			}
		var f: Dictionary = fichas[skin]
		f["ultima"] = Time.get_unix_time_from_system()
		if get_count(skin) / VISITAS_POR_REGALO > int(f.regalos):
			f["regalos"] = int(f.regalos) + 1
			regala = true
	album_updated.emit(skin)
	return regala


func nombre(skin: StringName) -> String:
	return NOMBRES.get(skin, String(skin).trim_prefix("npc_").replace("_", " ").capitalize())


func es_conocido(skin: StringName) -> bool:
	return get_count(skin) >= TRATO[0]


## 0 (de paso) a 3 (amigo): cuántos corazones tiene.
func trato(skin: StringName) -> int:
	return TRATO.filter(func(n: int) -> bool: return get_count(skin) >= n).size()


## Capítulo cuyo encargo está pendiente (1 a 3), o 0. Cada corazón abre el suyo.
func encargo(skin: StringName) -> int:
	if not fichas.has(skin):
		return 0
	var hechos: int = encargos_hechos(skin)
	return hechos + 1 if hechos < mini(trato(skin), Historias.capitulos(skin)) else 0


func encargos_hechos(skin: StringName) -> int:
	return int(fichas.get(skin, {}).get("encargos", 0))


func con_encargo() -> Array:
	return fichas.keys().filter(func(s): return encargo(s) > 0)


func cerrar_encargo(skin: StringName) -> void:
	var cap: int = encargo(skin)
	if cap == 0:
		return
	fichas[skin]["encargos"] = cap
	album_updated.emit(skin)
	encargo_cerrado.emit(skin, cap)


## ── Episodios ──────────────────────────────────────────────────────────
## En la ficha: "episodio" (lo que se contestó), "hoja" (el orden) y "avisado".

func episodio_abierto(skin: StringName) -> bool:
	return Episodios.hay(skin) and encargos_hechos(skin) >= 3 \
			and (visto(skin) or InventoryManager.reputation >= int(Episodios.E[skin].rep))


func visto(skin: StringName) -> bool:
	return fichas.get(skin, {}).has("episodio")


func pendientes() -> Array:
	return Episodios.E.keys().filter(func(s): return episodio_abierto(s) and not visto(s))


## Qué número hace su hoja: la que ya tiene, o la siguiente.
func hoja_de(skin: StringName) -> int:
	return int(fichas.get(skin, {}).get("hoja", 1 + HistoriaMaga.hojas()))


func ver_episodio(skin: StringName, decision: int) -> void:
	var nuevo: bool = not visto(skin)
	var f: Dictionary = fichas.get_or_add(skin, {})
	if Episodios.CON_HOJA.has(skin):
		f["hoja"] = hoja_de(skin)
	f["episodio"] = decision
	album_updated.emit(skin)
	if nuevo:
		BuildManager.unlock_buildable(BuildManager._find_buildable_by_id(Episodios.E[skin].recuerdo), true)
		episodio_visto.emit(skin)


## Avisa una sola vez de cada episodio que ya se puede leer, y de una vez si son varios.
func mirar_episodios() -> void:
	var nuevos: Array = pendientes().filter(func(s): return not fichas[s].has("avisado"))
	for s in nuevos:
		fichas[s]["avisado"] = true
	if not nuevos.is_empty():
		episodio_listo.emit(nuevos[0], nuevos.size() - 1)


## ── La historia de la maga: seis capítulos, siempre por orden ──────────

## El que se puede leer ya, o -1.
func capitulo_pendiente() -> int:
	var i: int = capitulos.size()
	return i if i < HistoriaMaga.CAPITULOS.size() and HistoriaMaga.ya_toca(i) else -1


func ver_capitulo(i: int, decision: int) -> void:
	if i < capitulos.size():
		capitulos[i] = decision
	elif i == capitulos.size():
		capitulos.append(decision)
		BuildManager.unlock_buildable(BuildManager._find_buildable_by_id(HistoriaMaga.CAPITULOS[i].recuerdo), true)
		capitulo_visto.emit(i)
	album_updated.emit(&"")


## Avisa una sola vez de cada capítulo.
func mirar_maga() -> void:
	var i: int = capitulo_pendiente()
	if i > _maga_avisada:
		_maga_avisada = i
		capitulo_listo.emit(i)


func favorito(skin: StringName) -> StringName:
	return StringName(fichas.get(skin, {}).get("favorito", ""))


## Días reales desde su última visita (0 si no se sabe).
func dias_sin_venir(skin: StringName) -> int:
	var ultima: float = float(fichas.get(skin, {}).get("ultima", 0.0))
	return 0 if ultima <= 0.0 else maxi(0, int((Time.get_unix_time_from_system() - ultima) / 86400.0))


func is_discovered(skin: StringName) -> bool:
	return served.has(skin)


func get_count(skin: StringName) -> int:
	return int(served.get(skin, 0))


func discovered_total() -> int:
	return served.size()


func get_save_state() -> Dictionary:
	var out: Dictionary = {}
	for k in served:
		out[String(k)] = served[k]
	var fs: Dictionary = {}
	for k in fichas:
		fs[String(k)] = fichas[k].duplicate()
	return {"served": out, "fichas": fs, "charlas": charlas.duplicate(), "misterios": misterios.duplicate(true),
		"peces": peces.duplicate(true), "maga": capitulos.duplicate(), "maga_avisada": _maga_avisada}


## True si es el mayor de los suyos hasta hoy. A las ocho especies, la pecera.
func apuntar_pez(id: StringName, cm: int) -> bool:
	var f: Dictionary = peces.get_or_add(String(id), {"n": 0, "cm": 0})
	f.n = int(f.n) + 1
	var mayor: bool = cm > int(f.cm)
	f.cm = maxi(cm, int(f.cm))
	if f.n == 1:
		NotificationManager.post("Al álbum: %s (%d de %d peces)" % [Peces.P[id].nombre, peces.size(), Peces.P.size()], NotificationManager.Kind.REWARD)
		if peces.size() == Peces.PARA_RECOMPENSA:
			BuildManager.unlock_buildable(BuildManager._find_buildable_by_id(Peces.RECOMPENSA), true)
		elif peces.size() == Peces.P.size():
			InventoryManager.add_reputation(50)
			NotificationManager.post("Conoces a todo el estanque. +50 de reputación", NotificationManager.Kind.REWARD)
	return mayor


func apuntar_misterio(m: StringName, item: StringName, era: bool) -> void:
	misterios.get_or_add(String(m), {})[String(item)] = era


static func _par(a: StringName, b: StringName) -> String:
	return "%s|%s" % ([a, b] if String(a) < String(b) else [b, a])


func charlas_de(a: StringName, b: StringName) -> int:
	return int(charlas.get(_par(a, b), 0))


func apuntar_charla(a: StringName, b: StringName) -> void:
	charlas[_par(a, b)] = charlas_de(a, b) + 1


func load_save_state(state: Dictionary) -> void:
	served.clear()
	var s: Dictionary = state.get("served", {})
	for k in s:
		served[StringName(k)] = int(s[k])
	fichas.clear()
	var fs: Dictionary = state.get("fichas", {})
	for k in fs:
		fichas[StringName(k)] = fs[k].duplicate()
	charlas = state.get("charlas", {}).duplicate()
	misterios = state.get("misterios", {}).duplicate(true)
	peces = state.get("peces", {}).duplicate(true)
	capitulos = state.get("maga", []).map(func(d): return int(d))
	_maga_avisada = int(state.get("maga_avisada", -1))
