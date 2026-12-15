class_name HealthComponent
extends Node
## Health for anything that can be hurt. Emits signals; never decides what
## dying *means* (the owner listens to `died` and reacts).

signal health_changed(current: float, maximum: float)
signal damaged(amount: float)
signal healed(amount: float)
signal died

@export var max_health: float = 100.0

var current: float


func _ready() -> void:
	current = max_health


func is_dead() -> bool:
	return current <= 0.0


func take_damage(amount: float) -> void:
	if is_dead() or amount <= 0.0:
		return
	current = maxf(current - amount, 0.0)
	damaged.emit(amount)
	health_changed.emit(current, max_health)
	if current <= 0.0:
		died.emit()


func heal(amount: float) -> void:
	if is_dead() or amount <= 0.0:
		return
	var before := current
	current = minf(current + amount, max_health)
	healed.emit(current - before)
	health_changed.emit(current, max_health)


func ratio() -> float:
	return current / max_health
