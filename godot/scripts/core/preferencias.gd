class_name Preferencias
## Preferencias del equipo, no de la partida: pantalla completa, tamaño del
## texto y cómo se quiere el modo compañero. Van en su propio fichero para no depender de qué partida se cargue.

const RUTA: String = "user://ajustes.cfg"
const ESCALAS: Array[float] = [1.0, 1.12, 1.25]
const NOMBRES: Array[String] = ["Normal", "Grande", "Muy grande"]

static var pantalla_completa: bool = false
static var tamano: int = 0
# Modo compañero
static var compania: int = 0          ## cuál de WindowController.TAMANOS
static var volumen: float = 0.6
static var mezcla: Dictionary = {}    ## sonido de ambiente -> volumen
static var ritmo: int = 0             ## cuál de Cajon.RITMOS
static var campanita: bool = true


static func cargar(raiz: Window) -> void:
	var cfg := ConfigFile.new()
	if cfg.load(RUTA) != OK:
		return
	pantalla_completa = bool(cfg.get_value("pantalla", "completa", false))
	tamano = clampi(int(cfg.get_value("pantalla", "texto", 0)), 0, ESCALAS.size() - 1)
	compania = clampi(int(cfg.get_value("compania", "tamano", 0)), 0, WindowController.TAMANOS.size() - 1)
	volumen = clampf(float(cfg.get_value("compania", "volumen", 0.6)), 0.0, 1.0)
	mezcla = cfg.get_value("compania", "mezcla", {})
	ritmo = clampi(int(cfg.get_value("compania", "ritmo", 0)), 0, Cajon.RITMOS.size() - 1)
	campanita = bool(cfg.get_value("compania", "campanita", true))
	aplicar(raiz)


static func aplicar(raiz: Window) -> void:
	raiz.content_scale_factor = ESCALAS[tamano]
	var quiero := Window.MODE_FULLSCREEN if pantalla_completa else Window.MODE_WINDOWED
	if pantalla_completa != (raiz.mode == Window.MODE_FULLSCREEN):
		raiz.mode = quiero


static func guardar(raiz: Window) -> void:
	aplicar(raiz)
	escribir()


static func escribir() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("pantalla", "completa", pantalla_completa)
	cfg.set_value("pantalla", "texto", tamano)
	cfg.set_value("compania", "tamano", compania)
	cfg.set_value("compania", "volumen", volumen)
	cfg.set_value("compania", "mezcla", mezcla)
	cfg.set_value("compania", "ritmo", ritmo)
	cfg.set_value("compania", "campanita", campanita)
	cfg.save(RUTA)
