extends WorkerBase
## Espíritu: recoge materiales raros (agua arcana, polvo lunar, amatista,
## esencia espiritual, lingote de hierro). Pensado para mid/end-game.


func _ready() -> void:
	worker_type = GameEnums.WorkerType.ESPIRITU
	preferred_resource_types = [
		GameEnums.ResourceType.ARCANE_WATER,
		GameEnums.ResourceType.MOON_DUST,
		GameEnums.ResourceType.AMETHYST_FRAGMENT,
		GameEnums.ResourceType.SPIRIT_ESSENCE,
		GameEnums.ResourceType.IRON_INGOT,
		GameEnums.ResourceType.STAR_ASH,
		GameEnums.ResourceType.SPECTRE_DUST,
		GameEnums.ResourceType.CELESTIAL_SHARD,
		GameEnums.ResourceType.ETERNAL_FROST,
	]
	super()
	move_speed = 95.0
