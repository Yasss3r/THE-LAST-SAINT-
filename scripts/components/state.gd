class_name State
extends Node
## One state of a StateMachine. Override only the functions you need.
## States reach their character through `owner` (the root of the saved scene).

var state_machine: StateMachine


## `msg` lets the previous state pass details, e.g. {"attack": some_attack_data}.
func enter(_previous: StringName, _msg: Dictionary) -> void:
	pass


func exit() -> void:
	pass


func physics_update(_delta: float) -> void:
	pass
