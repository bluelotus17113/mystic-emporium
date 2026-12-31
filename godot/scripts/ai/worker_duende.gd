extends WorkerBase
## Duende: especializado en hierbas (resource type HERB).


func _ready() -> void:
	worker_type = GameEnums.WorkerType.DUENDE
	preferred_resource_type = GameEnums.ResourceType.HERB
	super()
	move_speed = 90.0
