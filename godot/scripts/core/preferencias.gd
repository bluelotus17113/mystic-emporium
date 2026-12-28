class_name Preferencias
## Preferencias del equipo, no de la partida: pantalla completa y tamaño del
## texto. Van en su propio fichero para no depender de qué partida se cargue.

const RUTA: String = "user://ajustes.cfg"
const ESCALAS: Array[float] = [1.0, 1.12, 1.25]
const NOMBRES: Array[String] = ["Normal", "Grande", "Muy grande"]

static var pantalla_completa: bool = false
static var tamano: int = 0


static func cargar(raiz: Window) -> void:
	var cfg := ConfigFile.new()
	if cfg.load(RUTA) != OK:
		return
	pantalla_completa = bool(cfg.get_value("pantalla", "completa", false))
	tamano = clampi(int(cfg.get_value("pantalla", "texto", 0)), 0, ESCALAS.size() - 1)
	aplicar(raiz)


static func aplicar(raiz: Window) -> void:
	raiz.content_scale_factor = ESCALAS[tamano]
	var quiero := Window.MODE_FULLSCREEN if pantalla_completa else Window.MODE_WINDOWED
	if pantalla_completa != (raiz.mode == Window.MODE_FULLSCREEN):
		raiz.mode = quiero


static func guardar(raiz: Window) -> void:
	aplicar(raiz)
	var cfg := ConfigFile.new()
	cfg.set_value("pantalla", "completa", pantalla_completa)
	cfg.set_value("pantalla", "texto", tamano)
	cfg.save(RUTA)
