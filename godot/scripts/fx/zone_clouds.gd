extends CanvasLayer
## Telón de nubes para viajar al Patio Natural y volver.
##
## La cámara se aleja un poco, entran dos bancos de nubes que se juntan en el
## centro, y con la pantalla tapada el juego salta de zona. Al abrirse, la cámara
## se acerca otra vez. El objetivo no es disimular el corte: es que el Patio
## Natural se sienta LEJOS, y no a un botón de distancia como el Taller y la
## Recepción, que son dos secciones del mismo edificio.
##
## Va por encima del HUD a propósito: mientras las nubes tapan no se pueden
## pulsar los botones de zona, y así no se encadenan viajes a medias.

## Cada capa: textura, dónde queda su canto MACIZO al cerrar (fracción del ancho
## de pantalla), retardo, duraciones y desfase de la deriva. La de delante cierra
## la última y abre la primera: eso es lo que da sensación de espesor.
const CAPAS: Array = [
	{"tex": "cloud_far", "solape": 0.62, "retardo": 0.00, "cierre": 0.46, "apertura": 0.62, "deriva": 9.0},
	{"tex": "cloud_mid", "solape": 0.59, "retardo": 0.05, "cierre": 0.44, "apertura": 0.56, "deriva": -13.0},
	{"tex": "cloud_near", "solape": 0.56, "retardo": 0.10, "cierre": 0.42, "apertura": 0.50, "deriva": 18.0},
]

## Las nubes se dibujan a un tercio y se ven a ×3, para que su píxel tenga el
## mismo grosor que el del resto del arte.
const ESCALA: float = 3.0
## Margen por el que las nubes salen de pantalla al abrirse. Sin él quedaba una
## tira de nube pegada al borde.
const FUERA: float = 60.0
## Solape entre la textura y su cola de color, para que a resoluciones raras el
## redondeo no deje una rendija de un píxel.
const COSTURA: float = 4.0

signal cubierto  ## la pantalla está tapada: es el momento de saltar

var _bancos: Array = []
var _ocupado: bool = false
var _t: float = 0.0


func _ready() -> void:
	layer = 92
	add_to_group("zone_curtain")
	visible = false
	set_process(false)
	for cfg in CAPAS:
		var tex: Texture2D = load("res://art/sprites/fx/%s.png" % cfg.tex)
		var img: Image = tex.get_image()
		_bancos.append({
			"cfg": cfg,
			"tex": tex,
			# La cola toma el color del borde exterior de la textura, que el
			# generador deja liso justo para esto; así el empalme no se ve.
			"color": img.get_pixel(1, img.get_height() / 2),
			"solido": _borde_solido(img) * ESCALA,
		})
	# Primero TODAS las colas y después todas las nubes: si cada banco creara su
	# cola justo detrás de su textura, la cola de la capa de delante taparía las
	# nubes de las de atrás, que están más a la orilla mientras el telón se mueve.
	for b in _bancos:
		b["cola_izq"] = _cola(b.color)
		b["cola_der"] = _cola(b.color)
	for b in _bancos:
		b["izq"] = _nube(b.tex, false)
		b["der"] = _nube(b.tex, true)
	get_viewport().size_changed.connect(func(): _colocar(false))
	_colocar(false)


## Hasta qué columna es la textura opaca de arriba abajo.
##
## El canto interior de la nube es dentado, así que colocar los bancos por el
## borde del rectángulo dejaba una franja de juego sin tapar en mitad de la
## pantalla: entre el borde de la imagen y el último píxel opaco de verdad hay
## casi medio banco de aire.
func _borde_solido(img: Image) -> float:
	for x in range(img.get_width() - 1, -1, -1):
		var opacos: int = 0
		for y in img.get_height():
			if img.get_pixel(x, y).a > 0.5:
				opacos += 1
		if opacos == img.get_height():
			return float(x + 1)
	push_warning("[ZoneClouds] la textura no tiene ninguna columna maciza")
	return 0.0


## Rectángulo liso que prolonga un banco hacia fuera de la pantalla.
##
## El banco tiene que hacer dos cosas a la vez: pasarse del centro para juntarse
## con el otro, y llegar al borde de la pantalla. En una pantalla ancha no le da
## para las dos y quedaba una tira de juego pegada al borde. La cola resuelve la
## segunda y funciona a cualquier resolución.
func _cola(color: Color) -> ColorRect:
	var cr := ColorRect.new()
	cr.color = color
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(cr)
	return cr


func _nube(tex: Texture2D, espejo: bool) -> TextureRect:
	var tr := TextureRect.new()
	tr.texture = tex
	tr.flip_h = espejo
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# NEAREST y tamaño exacto ×3: con filtro suave las nubes serían lo único
	# borroso de la pantalla.
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_SCALE
	tr.size = tex.get_size() * ESCALA
	add_child(tr)
	return tr


func esta_ocupado() -> bool:
	return _ocupado


## Punto de entrada: cierra, llama a `al_cubrir` con la pantalla tapada, y abre.
func viajar(al_cubrir: Callable) -> void:
	if _ocupado:
		return
	_ocupado = true
	visible = true
	set_process(true)
	_colocar(false)
	await _mover(true)
	if al_cubrir.is_valid():
		al_cubrir.call()
	cubierto.emit()
	# Un fotograma de margen: el salto de cámara y el cambio de visibilidad se
	# aplican al dibujar, y sin esta espera la primera imagen que asomaría entre
	# las nubes sería todavía la zona vieja.
	await get_tree().process_frame
	await _mover(false)
	visible = false
	set_process(false)
	_ocupado = false


## Deriva lenta mientras el telón está en pantalla: con las nubes quietas medio
## segundo se nota que son dos recortes y no cielo.
func _process(delta: float) -> void:
	_t += delta
	for b in _bancos:
		var d: float = b.cfg.deriva
		b.izq.position.y = _y_base(b.izq) + sin(_t * 0.9 + d) * 6.0
		b.der.position.y = _y_base(b.der) + sin(_t * 0.9 + d + 1.7) * 6.0
		_pegar_colas(b)


func _y_base(tr: TextureRect) -> float:
	return (get_viewport().get_visible_rect().size.y - tr.size.y) * 0.5


func _colocar(cerrado: bool) -> void:
	for b in _bancos:
		b.izq.position = Vector2(_x(b, false, cerrado), _y_base(b.izq))
		b.der.position = Vector2(_x(b, true, cerrado), _y_base(b.der))
		_pegar_colas(b)


## Las colas persiguen a su banco cada fotograma: quien mueve las X es el tween
## de la nube, y una cola colocada una sola vez se quedaría atrás.
func _pegar_colas(b: Dictionary) -> void:
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var fin_izq: float = b.izq.position.x + COSTURA
	b.cola_izq.position = Vector2(fin_izq - vp.x, 0.0)
	b.cola_izq.size = Vector2(vp.x, vp.y)
	var ini_der: float = b.der.position.x + b.der.size.x - COSTURA
	b.cola_der.position = Vector2(ini_der, 0.0)
	b.cola_der.size = Vector2(vp.x, vp.y)


## X de un banco. Cerrado, los cantos macizos se pasan del centro y solapan;
## abierto, cada uno se va del todo por su lado.
func _x(b: Dictionary, derecha: bool, cerrado: bool) -> float:
	var vw: float = get_viewport().get_visible_rect().size.x
	var ancho: float = b.izq.size.x if b.has("izq") else b.tex.get_size().x * ESCALA
	if derecha:
		# El de la derecha va espejado: su parte maciza es la de su borde derecho.
		return vw * (1.0 - b.cfg.solape) - (ancho - b.solido) if cerrado else vw + FUERA
	return vw * b.cfg.solape - b.solido if cerrado else -ancho - FUERA


func _mover(cerrando: bool) -> Signal:
	var tw := create_tween().set_parallel(true)
	for b in _bancos:
		var cfg: Dictionary = b.cfg
		var dur: float = cfg.cierre if cerrando else cfg.apertura
		# Al cerrar entra primero la capa del fondo; al abrir se va primero la de
		# delante. Con todas a la vez el telón parecía una sola lámina.
		var retardo: float = cfg.retardo if cerrando else (0.15 - cfg.retardo)
		for derecha in [true, false]:
			var tr: TextureRect = b.der if derecha else b.izq
			tw.tween_property(tr, "position:x", _x(b, derecha, cerrando), dur) \
				.set_delay(retardo) \
				.set_trans(Tween.TRANS_CUBIC) \
				.set_ease(Tween.EASE_IN_OUT if cerrando else Tween.EASE_IN)
	return tw.finished
