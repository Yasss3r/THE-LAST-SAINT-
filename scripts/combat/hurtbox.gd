class_name Hurtbox
extends Area2D
## "I can be hurt here." Passes every incoming hit to its owner's
## resolve_hit(hit) and returns the result (HIT / BLOCKED / PARRIED / IGNORED).

func _ready() -> void:
	monitoring = false   # a hurtbox never looks for anything...
	monitorable = true   # ...it is only found by hitboxes.


func receive_hit(hit: HitData) -> HitData.Result:
	if owner and owner.has_method("resolve_hit"):
		return owner.resolve_hit(hit)
	return HitData.Result.IGNORED
