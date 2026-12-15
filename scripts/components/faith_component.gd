class_name FaithComponent
extends Node
## FAITH: the supernatural energy stored in the Last Vow.
## Earned by parries, kills (and later executions, relics, shrines);
## spent by abilities. Deliberately separate from any future stamina.

signal faith_changed(current: float, maximum: float)
signal faith_gained(amount: float)
signal faith_spent(amount: float)

@export var max_faith: float = 100.0
@export var starting_faith: float = 20.0

var current: float


func _ready() -> void:
	current = clampf(starting_faith, 0.0, max_faith)


func gain(amount: float) -> void:
	var before := current
	current = minf(current + amount, max_faith)
	if current > before:
		faith_gained.emit(current - before)
		faith_changed.emit(current, max_faith)


func can_spend(amount: float) -> bool:
	return current >= amount


## Returns false (and spends nothing) if there isn't enough Faith.
func spend(amount: float) -> bool:
	if not can_spend(amount):
		return false
	current -= amount
	faith_spent.emit(amount)
	faith_changed.emit(current, max_faith)
	return true
