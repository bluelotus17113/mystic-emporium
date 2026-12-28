extends SceneTree
## Comprueba si los prerequisites de investigacion sobreviven a la carga.
func _initialize() -> void:
	for f in ["metalurgia_basica", "encantamiento_avanzado", "encantamiento_maestro",
			"encantamiento_legendario", "alquimia_avanzada"]:
		var p := "res://data/research/%s.tres" % f
		if not ResourceLoader.exists(p):
			continue
		var r: Resource = load(p)
		var n: int = -1
		if r != null and "prerequisites" in r:
			n = (r.prerequisites as Array).size()
		print("%-26s prerequisites=%d  tier=%s" % [f, n, r.tier if r != null else "?"])
	quit()
